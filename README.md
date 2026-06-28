# build4venezuelaRAG

## MVP de API para el hackathon

La base actual ya sirve para dos cosas:

- ingesta y búsqueda semántica de conocimiento
- normalización y deduplicación de reportes humanitarios

### Endpoints nuevos

- `POST /api/normalize/record`
  - recibe un registro con claves flexibles
  - devuelve el mismo registro normalizado

- `POST /api/normalize/batch`
  - recibe una lista de registros
  - devuelve los registros deduplicados por cédula o por nombre + ubicación

- `POST /api/reports/ingest`
  - normaliza y guarda reportes en PostgreSQL

- `POST /api/reports/search`
  - busca reportes guardados por texto, ubicación, cédula o fuente

- `GET /api/reports/stats`
  - devuelve totales, breakdown por categoría/estado/severidad y reportes recientes

- `GET /api/whatsapp/webhook`
  - verifica el webhook de WhatsApp Cloud API cuando se configure `WHATSAPP_VERIFY_TOKEN`

- `POST /api/whatsapp/webhook`
  - recibe mensajes entrantes, busca coincidencias y devuelve una respuesta lista para integrar

- `POST /api/sources/json`
  - lee un JSON público por URL
  - extrae registros y los ingesta en la tabla normalizada

- `POST /api/sources/reporte-ve`
  - ingesta el feed público de `ve.crafter.run/api/reports`
  - sirve como conexión real inicial al ecosistema del hackathon

- `WHATSAPP_HANDOFF.md`
  - guía corta para que el equipo conecte el webhook a WhatsApp Cloud API o Twilio

### Qué resuelve esto

- unificar formatos distintos entre plataformas
- preparar una API limpia para bots, dashboards y scraping
- evitar que el mismo caso se duplique varias veces
- tener un flujo end-to-end desde una fuente externa hasta la base de datos

### Siguiente paso lógico

Siguientes pasos naturales:

1. mejorar el ranking de búsqueda para WhatsApp
2. conectar una segunda fuente real
3. montar un dashboard mínimo sobre `GET /api/reports/stats`
