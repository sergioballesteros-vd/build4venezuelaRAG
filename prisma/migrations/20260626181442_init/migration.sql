-- CreateEnum
CREATE TYPE "TipoOrganizacion" AS ENUM ('GOBIERNO', 'PROTECCION_CIVIL', 'MINISTERIO', 'HOSPITAL', 'ONG', 'NACIONES_UNIDAS', 'CRUZ_ROJA', 'MEDIO_COMUNICACION', 'OTRO');

-- CreateEnum
CREATE TYPE "EstadoVerificacion" AS ENUM ('NO_VERIFICADO', 'PENDIENTE', 'VERIFICADO');

-- CreateEnum
CREATE TYPE "TipoFuente" AS ENUM ('RASPADO_WEB', 'FEED_RSS', 'BOLETIN_PDF', 'API_REST', 'COMUNICADO_PRENSA', 'RED_SOCIAL');

-- CreateEnum
CREATE TYPE "NivelAdministrativo" AS ENUM ('PAIS', 'ESTADO', 'MUNICIPIO', 'CIUDAD', 'ZONA_ESPECIAL');

-- CreateEnum
CREATE TYPE "EstadoProcesamiento" AS ENUM ('PENDIENTE', 'PROCESANDO', 'COMPLETADO', 'FALLIDO');

-- CreateTable
CREATE TABLE "organizacion" (
    "id" UUID NOT NULL,
    "nombre" TEXT NOT NULL,
    "nombre_corto" TEXT,
    "tipo" "TipoOrganizacion" NOT NULL,
    "score_confianza" DECIMAL(3,2) NOT NULL DEFAULT 1.00,
    "estado_verificacion" "EstadoVerificacion" NOT NULL DEFAULT 'NO_VERIFICADO',
    "email_contacto" TEXT NOT NULL,
    "telefono_contacto" TEXT NOT NULL,
    "registrado_at" TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP,
    "activo" BOOLEAN NOT NULL DEFAULT true,

    CONSTRAINT "organizacion_pkey" PRIMARY KEY ("id")
);

-- CreateTable
CREATE TABLE "fuente" (
    "id" UUID NOT NULL,
    "organizacion_id" UUID NOT NULL,
    "nombre" TEXT NOT NULL,
    "tipo" "TipoFuente" NOT NULL,
    "url_endpoint" TEXT,
    "referencia_auth" TEXT,
    "frecuencia_ingesta_minutos" INTEGER NOT NULL DEFAULT 60,
    "creado_at" TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP,
    "habilitado" BOOLEAN NOT NULL DEFAULT true,

    CONSTRAINT "fuente_pkey" PRIMARY KEY ("id")
);

-- CreateTable
CREATE TABLE "documento" (
    "id" UUID NOT NULL,
    "fuente_id" UUID NOT NULL,
    "titulo" TEXT NOT NULL,
    "hash_archivo" TEXT NOT NULL,
    "formato_original" TEXT NOT NULL,
    "uri_almacenamiento" TEXT NOT NULL,
    "numero_version" INTEGER NOT NULL DEFAULT 1,
    "documento_raiz_id" UUID,
    "reemplaza_a_documento_id" UUID,
    "fecha_publicacion" TIMESTAMP(3) NOT NULL,
    "fecha_ingesta" TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP,
    "firma_verificacion" TEXT,
    "es_version_activa" BOOLEAN NOT NULL DEFAULT true,

    CONSTRAINT "documento_pkey" PRIMARY KEY ("id")
);

-- CreateTable
CREATE TABLE "fragmento_conocimiento" (
    "id" UUID NOT NULL,
    "documento_id" UUID NOT NULL,
    "orden_secuencia" INTEGER NOT NULL,
    "hash_contenido" TEXT NOT NULL,
    "texto_original" TEXT NOT NULL,
    "ruta_seccion" TEXT,
    "pagina_inicio" INTEGER,
    "pagina_fin" INTEGER,

    CONSTRAINT "fragmento_conocimiento_pkey" PRIMARY KEY ("id")
);

-- CreateTable
CREATE TABLE "region_geografica" (
    "id" UUID NOT NULL,
    "region_padre_id" UUID,
    "nombre" TEXT NOT NULL,
    "nivel_administrativo" "NivelAdministrativo" NOT NULL,
    "codigo_iso" TEXT,
    "latitud_centroide" DECIMAL(11,8),
    "longitud_centroide" DECIMAL(11,8),
    "geometria_limite" JSONB,

    CONSTRAINT "region_geografica_pkey" PRIMARY KEY ("id")
);

-- CreateTable
CREATE TABLE "categoria" (
    "id" UUID NOT NULL,
    "categoria_padre_id" UUID,
    "nombre" TEXT NOT NULL,
    "codigo_jerarquico" TEXT NOT NULL,
    "descripcion" TEXT,

    CONSTRAINT "categoria_pkey" PRIMARY KEY ("id")
);

-- CreateTable
CREATE TABLE "periodo_validez" (
    "id" UUID NOT NULL,
    "valido_desde" TIMESTAMP(3) NOT NULL,
    "valido_hasta" TIMESTAMP(3),
    "esta_reemplazado" BOOLEAN NOT NULL DEFAULT false,
    "reemplazado_at" TIMESTAMP(3),
    "motivo_invalidacion" TEXT,
    "documento_id" UUID,
    "fragmento_id" UUID,

    CONSTRAINT "periodo_validez_pkey" PRIMARY KEY ("id")
);

-- CreateTable
CREATE TABLE "metadatos_procesamiento_ia" (
    "id" UUID NOT NULL,
    "fragmento_id" UUID NOT NULL,
    "run_pipeline_id" UUID NOT NULL,
    "version_pipeline" TEXT NOT NULL,
    "estrategia_chunking" TEXT NOT NULL,
    "idioma" TEXT NOT NULL,
    "nombre_modelo" TEXT NOT NULL,
    "uuid_embedding" UUID NOT NULL,
    "estado_procesamiento" "EstadoProcesamiento" NOT NULL DEFAULT 'PENDIENTE',
    "score_confianza" DECIMAL(3,2) NOT NULL,
    "procesado_at" TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT "metadatos_procesamiento_ia_pkey" PRIMARY KEY ("id")
);

-- CreateTable
CREATE TABLE "_FragmentoARegionGeografica" (
    "A" UUID NOT NULL,
    "B" UUID NOT NULL
);

-- CreateTable
CREATE TABLE "_FragmentoACategoria" (
    "A" UUID NOT NULL,
    "B" UUID NOT NULL
);

-- CreateIndex
CREATE UNIQUE INDEX "organizacion_nombre_key" ON "organizacion"("nombre");

-- CreateIndex
CREATE UNIQUE INDEX "documento_hash_archivo_key" ON "documento"("hash_archivo");

-- CreateIndex
CREATE UNIQUE INDEX "documento_reemplaza_a_documento_id_key" ON "documento"("reemplaza_a_documento_id");

-- CreateIndex
CREATE UNIQUE INDEX "categoria_codigo_jerarquico_key" ON "categoria"("codigo_jerarquico");

-- CreateIndex
CREATE UNIQUE INDEX "metadatos_procesamiento_ia_fragmento_id_key" ON "metadatos_procesamiento_ia"("fragmento_id");

-- CreateIndex
CREATE UNIQUE INDEX "metadatos_procesamiento_ia_uuid_embedding_key" ON "metadatos_procesamiento_ia"("uuid_embedding");

-- CreateIndex
CREATE UNIQUE INDEX "_FragmentoARegionGeografica_AB_unique" ON "_FragmentoARegionGeografica"("A", "B");

-- CreateIndex
CREATE INDEX "_FragmentoARegionGeografica_B_index" ON "_FragmentoARegionGeografica"("B");

-- CreateIndex
CREATE UNIQUE INDEX "_FragmentoACategoria_AB_unique" ON "_FragmentoACategoria"("A", "B");

-- CreateIndex
CREATE INDEX "_FragmentoACategoria_B_index" ON "_FragmentoACategoria"("B");

-- AddForeignKey
ALTER TABLE "fuente" ADD CONSTRAINT "fuente_organizacion_id_fkey" FOREIGN KEY ("organizacion_id") REFERENCES "organizacion"("id") ON DELETE RESTRICT ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "documento" ADD CONSTRAINT "documento_fuente_id_fkey" FOREIGN KEY ("fuente_id") REFERENCES "fuente"("id") ON DELETE RESTRICT ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "documento" ADD CONSTRAINT "documento_documento_raiz_id_fkey" FOREIGN KEY ("documento_raiz_id") REFERENCES "documento"("id") ON DELETE SET NULL ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "documento" ADD CONSTRAINT "documento_reemplaza_a_documento_id_fkey" FOREIGN KEY ("reemplaza_a_documento_id") REFERENCES "documento"("id") ON DELETE SET NULL ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "fragmento_conocimiento" ADD CONSTRAINT "fragmento_conocimiento_documento_id_fkey" FOREIGN KEY ("documento_id") REFERENCES "documento"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "region_geografica" ADD CONSTRAINT "region_geografica_region_padre_id_fkey" FOREIGN KEY ("region_padre_id") REFERENCES "region_geografica"("id") ON DELETE SET NULL ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "categoria" ADD CONSTRAINT "categoria_categoria_padre_id_fkey" FOREIGN KEY ("categoria_padre_id") REFERENCES "categoria"("id") ON DELETE SET NULL ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "periodo_validez" ADD CONSTRAINT "periodo_validez_documento_id_fkey" FOREIGN KEY ("documento_id") REFERENCES "documento"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "periodo_validez" ADD CONSTRAINT "periodo_validez_fragmento_id_fkey" FOREIGN KEY ("fragmento_id") REFERENCES "fragmento_conocimiento"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "metadatos_procesamiento_ia" ADD CONSTRAINT "metadatos_procesamiento_ia_fragmento_id_fkey" FOREIGN KEY ("fragmento_id") REFERENCES "fragmento_conocimiento"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "_FragmentoARegionGeografica" ADD CONSTRAINT "_FragmentoARegionGeografica_A_fkey" FOREIGN KEY ("A") REFERENCES "fragmento_conocimiento"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "_FragmentoARegionGeografica" ADD CONSTRAINT "_FragmentoARegionGeografica_B_fkey" FOREIGN KEY ("B") REFERENCES "region_geografica"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "_FragmentoACategoria" ADD CONSTRAINT "_FragmentoACategoria_A_fkey" FOREIGN KEY ("A") REFERENCES "categoria"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "_FragmentoACategoria" ADD CONSTRAINT "_FragmentoACategoria_B_fkey" FOREIGN KEY ("B") REFERENCES "fragmento_conocimiento"("id") ON DELETE CASCADE ON UPDATE CASCADE;
