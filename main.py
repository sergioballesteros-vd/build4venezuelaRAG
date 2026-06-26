import uvicorn
from contextlib import asynccontextmanager
from fastapi import FastAPI
from db.client import connect_db, disconnect_db
from api.router import api_router

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Conectar a la base de datos al arrancar
    await connect_db()
    yield
    # Desconectar al apagar
    await disconnect_db()

app = FastAPI(
    title="Emergency Knowledge Base API",
    version="1.0.0",
    description="API centralizada para la ingesta y gestión de información de la Base de Conocimiento de Emergencias.",
    lifespan=lifespan
)

# Registrar el enrutador global
app.include_router(api_router, prefix="/api")

@app.get("/")
def read_root():
    """Ruta base para verificar el estado de la API."""
    return {
        "status": "online",
        "service": "Emergency Knowledge Base API",
        "version": "1.0.0"
    }

if __name__ == "__main__":
    # Permite iniciar la aplicación directamente corriendo `python main.py` o `uv run main.py`
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
