# WhatsApp Handoff

## Qué ya está listo

- `GET /api/whatsapp/webhook`
  - verifica el webhook de WhatsApp Cloud API
- `POST /api/whatsapp/webhook`
  - recibe mensajes entrantes
  - busca coincidencias en `reporte_normalizado`
  - devuelve `reply` en texto plano dentro de JSON

## Variables de entorno

- `WHATSAPP_VERIFY_TOKEN`
  - token que el proveedor usará para verificar el webhook
- `DATABASE_URL`
  - conexión a Postgres

## URL del webhook

- `https://<tu-dominio>/api/whatsapp/webhook`

## Verificación

WhatsApp Cloud API llama al `GET /webhook` con:

- `hub.mode=subscribe`
- `hub.verify_token=<token>`
- `hub.challenge=<challenge>`

Si el token coincide, devolvemos el `challenge`.

## Mensaje entrante

El endpoint acepta:

- JSON simple como:

```json
{ "text": "agua en la guaira" }
```

- o el payload anidado típico de WhatsApp Cloud API

El handler extrae el texto y responde con:

```json
{
  "status": "ok",
  "query": "agua en la guaira",
  "reply": "Encontré ...",
  "count": 3,
  "results": [...]
}
```

## Qué debe hacer el equipo

1. Exponer este servicio en una URL pública.
2. Configurar el webhook en Meta o Twilio con esa URL.
3. Poner `WHATSAPP_VERIFY_TOKEN` en el entorno.
4. Si quieren auto-respuesta real, tomar `reply` y enviarlo por el proveedor.

## Payload mínimo de prueba

```bash
curl -X POST https://<tu-dominio>/api/whatsapp/webhook \
  -H 'Content-Type: application/json' \
  -d '{"text":"agua en la guaira"}'
```
