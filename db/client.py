from prisma import Prisma

# Instancia central del cliente de Prisma
db = Prisma()

async def connect_db() -> None:
    """Abre la conexión con la base de datos si no está activa."""
    if not db.is_connected():
        await db.connect()
        print("Conectado con éxito a la base de datos PostgreSQL (pgvector).")

async def disconnect_db() -> None:
    """Cierra la conexión con la base de datos si está activa."""
    if db.is_connected():
        await db.disconnect()
        print("Desconexión de la base de datos completada.")
