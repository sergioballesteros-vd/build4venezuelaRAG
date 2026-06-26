from datetime import datetime
from decimal import Decimal
from typing import List, Dict, Any
from prisma import Json
from db.client import db
from modules.embeddings import EmbeddingService

class IngestController:
    # Instancia única del servicio de embeddings para evitar sobrecarga de carga de pesos en memoria
    embedding_service = EmbeddingService()

    @classmethod
    async def ingresar_informacion_completa(cls, payload: Any) -> Dict[str, Any]:
        """
        Inserta la jerarquía relacional completa de un documento y calcula
        los embeddings locales en una sola transacción segura.
        """
        # Ejecutar todas las operaciones de base de datos en una transacción atómica de Prisma
        async with db.tx() as tx:
            # 1. Crear o asociar la Organización
            org = await tx.organizacion.upsert(
                where={"nombre": payload.organizacion.nombre},
                data={
                    "create": {
                        "nombre": payload.organizacion.nombre,
                        "nombre_corto": payload.organizacion.nombre_corto,
                        "tipo": payload.organizacion.tipo,
                        "email_contacto": payload.organizacion.email_contacto,
                        "telefono_contacto": payload.organizacion.telefono_contacto
                    },
                    "update": {
                        "nombre_corto": payload.organizacion.nombre_corto,
                        "tipo": payload.organizacion.tipo,
                        "email_contacto": payload.organizacion.email_contacto,
                        "telefono_contacto": payload.organizacion.telefono_contacto
                    }
                }
            )

            # 2. Crear o asociar la Fuente
            fuente = await tx.fuente.find_first(
                where={
                    "nombre": payload.fuente.nombre,
                    "organizacion_id": org.id
                }
            )
            if not fuente:
                fuente = await tx.fuente.create(
                    data={
                        "organizacion_id": org.id,
                        "nombre": payload.fuente.nombre,
                        "tipo": payload.fuente.tipo,
                        "url_endpoint": payload.fuente.url_endpoint,
                        "referencia_auth": payload.fuente.referencia_auth,
                        "frecuencia_ingesta_minutos": payload.fuente.frecuencia_ingesta_minutos
                    }
                )

            # 3. Validar y crear el Documento (Regla de inmutabilidad y hash único)
            existing_doc = await tx.documento.find_unique(
                where={"hash_archivo": payload.documento.hash_archivo}
            )
            if existing_doc:
                raise ValueError(
                    f"El documento con hash {payload.documento.hash_archivo} ya existe en el sistema. "
                    "Las actualizaciones de documentos deben usar un número de versión superior y un hash único."
                )

            reemplaza_id = payload.documento.reemplaza_a_documento_id
            version_number = payload.documento.numero_version or 1
            root_id = payload.documento.documento_raiz_id

            if reemplaza_id:
                # Cambiar estado del documento reemplazado a inactivo
                await tx.documento.update(
                    where={"id": reemplaza_id},
                    data={"es_version_activa": False}
                )
                # Marcar sus periodos de validez activos como reemplazados/obsoletos
                await tx.periodovalidez.update_many(
                    where={"documento_id": reemplaza_id, "esta_reemplazado": False},
                    data={
                        "esta_reemplazado": True,
                        "reemplazado_at": datetime.now(),
                        "motivo_invalidacion": "Reemplazado por nueva versión de documento de ingesta."
                    }
                )

            # Crear el documento principal
            doc = await tx.documento.create(
                data={
                    "fuente_id": fuente.id,
                    "titulo": payload.documento.titulo,
                    "hash_archivo": payload.documento.hash_archivo,
                    "formato_original": payload.documento.formato_original,
                    "uri_almacenamiento": payload.documento.uri_almacenamiento,
                    "numero_version": version_number,
                    "documento_raiz_id": root_id,
                    "reemplaza_a_documento_id": reemplaza_id,
                    "fecha_publicacion": payload.documento.fecha_publicacion,
                    "firma_verificacion": payload.documento.firma_verificacion,
                    "es_version_activa": True
                }
            )

            # 4. Crear Periodo de Validez asociado al documento si se provee
            if payload.periodo_validez:
                await tx.periodovalidez.create(
                    data={
                        "valido_desde": payload.periodo_validez.valido_desde,
                        "valido_hasta": payload.periodo_validez.valido_hasta,
                        "motivo_invalidacion": payload.periodo_validez.motivo_invalidacion,
                        "documento_id": doc.id
                    }
                )

            # 5. Procesar los Fragmentos de Conocimiento, generar embeddings e indexar
            fragmentos_creados = 0
            for frag_input in payload.fragmentos:
                # Crear fragmento en PostgreSQL
                frag = await tx.fragmentoconocimiento.create(
                    data={
                        "documento_id": doc.id,
                        "orden_secuencia": frag_input.orden_secuencia,
                        "hash_contenido": f"hash_{doc.id[:8]}_{frag_input.orden_secuencia}",
                        "texto_original": frag_input.texto_original,
                        "ruta_seccion": frag_input.ruta_seccion,
                        "pagina_inicio": frag_input.pagina_inicio,
                        "pagina_fin": frag_input.pagina_fin
                    }
                )

                # Asociar Categorías al fragmento
                if frag_input.categorias:
                    for cat_input in frag_input.categorias:
                        cat = await tx.categoria.upsert(
                            where={"codigo_jerarquico": cat_input.codigo_jerarquico},
                            data={
                                "create": {
                                    "nombre": cat_input.nombre,
                                    "codigo_jerarquico": cat_input.codigo_jerarquico,
                                    "descripcion": cat_input.descripcion
                                },
                                "update": {
                                    "nombre": cat_input.nombre,
                                    "descripcion": cat_input.descripcion
                                }
                            }
                        )
                        # Conectar el fragmento con la categoría
                        await tx.fragmentoconocimiento.update(
                            where={"id": frag.id},
                            data={
                                "categorias": {
                                    "connect": [{"id": cat.id}]
                                }
                            }
                        )

                # Asociar Regiones Geográficas al fragmento
                if frag_input.regiones_geograficas:
                    for reg_input in frag_input.regiones_geograficas:
                        reg = await tx.regiongeografica.find_first(
                            where={
                                "nombre": reg_input.nombre,
                                "nivel_administrativo": reg_input.nivel_administrativo
                            }
                        )
                        if not reg:
                            # Construir diccionario de datos dinámicamente y omitir valores None
                            reg_data = {
                                "nombre": reg_input.nombre,
                                "nivel_administrativo": reg_input.nivel_administrativo,
                            }
                            if reg_input.codigo_iso is not None:
                                reg_data["codigo_iso"] = reg_input.codigo_iso
                            if reg_input.latitud_centroide is not None:
                                reg_data["latitud_centroide"] = Decimal(str(reg_input.latitud_centroide))
                            if reg_input.longitud_centroide is not None:
                                reg_data["longitud_centroide"] = Decimal(str(reg_input.longitud_centroide))
                            if reg_input.geometria_limite is not None:
                                reg_data["geometria_limite"] = Json(reg_input.geometria_limite)
                            
                            reg = await tx.regiongeografica.create(data=reg_data)
                        # Conectar el fragmento con la región
                        await tx.fragmentoconocimiento.update(
                            where={"id": frag.id},
                            data={
                                "regiones_geograficas": {
                                    "connect": [{"id": reg.id}]
                                }
                            }
                        )

                # Generar embedding del fragmento localmente
                vector = cls.embedding_service.obtener_embedding(frag.texto_original)

                # Guardar el vector del fragmento en pgvector usando execute_raw
                # Se ejecuta dentro de la misma transacción (tx) para conservar atomicidad
                await cls.embedding_service.guardar_vector_fragmento(tx, frag.id, vector)
                fragmentos_creados += 1

            return {
                "status": "success",
                "message": "Documento e información relacional ingeridos con éxito.",
                "documento_id": doc.id,
                "organizacion": org.nombre,
                "fuente": fuente.nombre,
                "fragmentos_procesados": fragmentos_creados
            }

    @classmethod
    async def buscar_por_similitud(cls, query: str, limit: int = 5) -> List[Dict[str, Any]]:
        """
        Ejecuta una consulta semántica en pgvector con el cliente de base de datos general.
        """
        return await cls.embedding_service.buscar_fragmentos_similares(db, query, limit)
