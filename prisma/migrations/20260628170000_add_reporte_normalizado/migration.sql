CREATE TABLE "reporte_normalizado" (
    "id" UUID NOT NULL,
    "record_key" TEXT NOT NULL,
    "source_record_id" TEXT,
    "full_name" TEXT,
    "identity_id" TEXT,
    "location" TEXT,
    "status" TEXT,
    "summary" TEXT,
    "category" TEXT,
    "severity" TEXT,
    "estado" TEXT,
    "municipio" TEXT,
    "parroquia" TEXT,
    "lat" DOUBLE PRECISION,
    "lng" DOUBLE PRECISION,
    "source" TEXT,
    "source_url" TEXT,
    "sources" JSONB,
    "raw_payload" JSONB,
    "created_at" TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP,
    "updated_at" TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT "reporte_normalizado_pkey" PRIMARY KEY ("id")
);

CREATE UNIQUE INDEX "reporte_normalizado_record_key_key" ON "reporte_normalizado"("record_key");
