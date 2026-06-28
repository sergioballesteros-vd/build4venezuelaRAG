from fastapi import APIRouter
from api.embeddings.router import router as embeddings_router
from api.reports.router import router as reports_router
from api.whatsapp.router import router as whatsapp_router
from api.sources.router import router as sources_router
from api.normalization.router import router as normalization_router

api_router = APIRouter()

# Agrupar todos los enrutadores de los distintos módulos
api_router.include_router(embeddings_router, prefix="/embeddings", tags=["Embeddings"])
api_router.include_router(normalization_router, prefix="/normalize", tags=["Normalization"])
api_router.include_router(reports_router, prefix="/reports", tags=["Reports"])
api_router.include_router(whatsapp_router, prefix="/whatsapp", tags=["WhatsApp"])
api_router.include_router(sources_router, prefix="/sources", tags=["Sources"])
