from typing import List, Optional, Dict, Any
from datetime import datetime
from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel, Field

# Importación de enums generados por Prisma
from prisma.enums import TipoOrganizacion, TipoFuente, NivelAdministrativo

router = APIRouter()

# --- Esquemas de Entrada de Pydantic ---

class OrganizacionInput(BaseModel):
    nombre: str
    nombre_corto: Optional[str] = None
    tipo: TipoOrganizacion
    email_contacto: str
    telefono_contacto: str

class FuenteInput(BaseModel):
    nombre: str
    tipo: TipoFuente
    url_endpoint: Optional[str] = None
    referencia_auth: Optional[str] = None
    frecuencia_ingesta_minutos: Optional[int] = 60

class DocumentoInput(BaseModel):
    titulo: str
    hash_archivo: str
    formato_original: str
    uri_almacenamiento: str
    numero_version: Optional[int] = 1
    documento_raiz_id: Optional[str] = None
    reemplaza_a_documento_id: Optional[str] = None
    fecha_publicacion: datetime
    firma_verificacion: Optional[str] = None

class PeriodoValidezInput(BaseModel):
    valido_desde: datetime
    valido_hasta: Optional[datetime] = None
    motivo_invalidacion: Optional[str] = None

class CategoriaInput(BaseModel):
    nombre: str
    codigo_jerarquico: str
    descripcion: Optional[str] = None

class RegionGeograficaInput(BaseModel):
    nombre: str
    nivel_administrativo: NivelAdministrativo
    codigo_iso: Optional[str] = None
    latitud_centroide: Optional[float] = None
    longitud_centroide: Optional[float] = None
    geometria_limite: Optional[Dict[str, Any]] = None  # GeoJSON como dict

class FragmentoInput(BaseModel):
    orden_secuencia: int
    texto_original: str
    ruta_seccion: Optional[str] = None
    pagina_inicio: Optional[int] = None
    pagina_fin: Optional[int] = None
    categorias: Optional[List[CategoriaInput]] = Field(default_factory=list)
    regiones_geograficas: Optional[List[RegionGeograficaInput]] = Field(default_factory=list)

class IngestRequest(BaseModel):
    organizacion: OrganizacionInput
    fuente: FuenteInput
    documento: DocumentoInput
    fragmentos: List[FragmentoInput]
    periodo_validez: Optional[PeriodoValidezInput] = None

# --- Esquemas de Búsqueda ---

class SearchRequest(BaseModel):
    query: str
    limite: Optional[int] = 5

# --- Controladores ---
from api.embeddings.controller import IngestController

@router.post("/ingest", status_code=status.HTTP_201_CREATED)
async def ingest_document_with_embeddings(payload: IngestRequest):
    """
    Endpoint de ingesta que procesa una jerarquía completa de información,
    crea las relaciones, genera embeddings locales para cada fragmento
    y los almacena en pgvector.
    """
    try:
        resultado = await IngestController.ingresar_informacion_completa(payload)
        return resultado
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Error en ingesta: {str(e)}")

@router.post("/search")
async def search_similar_chunks(payload: SearchRequest):
    """
    Realiza una búsqueda semántica de similitud utilizando embeddings locales
    y consultas SQL nativas sobre pgvector.
    """
    try:
        resultados = await IngestController.buscar_por_similitud(payload.query, payload.limite)
        return {"query": payload.query, "resultados": resultados}
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Error en búsqueda: {str(e)}")
