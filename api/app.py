from contextlib import asynccontextmanager
from fastapi import FastAPI
from db.client import connect_db, disconnect_db
from api.embeddings.router import router as embeddings_router

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Iniciar la conexión de la base de datos
    await connect_db()
    yield
    # Finalizar la conexión de la base de datos
    await disconnect_db()

app = FastAPI(
    title="Emergency Knowledge Base API",
    version="1.0.0",
    description="API centralizada para la ingesta y gestión de información de la Base de Conocimiento de Emergencias.",
    lifespan=lifespan
)

# Montar las rutas del módulo de embeddings
app.include_router(embeddings_router, prefix="/api/embeddings", tags=["Embeddings"])

@app.get("/")
def read_root():
    """Ruta base para verificar la salud del servicio API."""
    return {
        "status": "online", 
        "service": "Emergency Knowledge Base API", 
        "version": "1.0.0"
    }
