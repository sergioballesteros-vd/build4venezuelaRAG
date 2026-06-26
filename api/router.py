from fastapi import APIRouter
from api.embeddings.router import router as embeddings_router

api_router = APIRouter()

# Agrupar todos los enrutadores de los distintos módulos
api_router.include_router(embeddings_router, prefix="/embeddings", tags=["Embeddings"])
