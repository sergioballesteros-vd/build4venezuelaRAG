import os
from typing import List, Dict, Any, Optional
from sentence_transformers import SentenceTransformer
from prisma import Prisma

class EmbeddingService:
    """Servicio para la generación de embeddings locales y la interacción con pgvector."""
    
    def __init__(self, model_name: str = "all-MiniLM-L6-v2"):
        """Inicializa el modelo de sentence-transformers de forma local y gratuita."""
        print(f"Inicializando modelo de embeddings '{model_name}'...")
        # Carga el modelo localmente. La primera vez lo descargará desde Hugging Face y lo guardará en caché.
        self.model = SentenceTransformer(model_name)
        self.model_name = model_name
        self.dimension = 384  # all-MiniLM-L6-v2 tiene 384 dimensiones

    def obtener_embedding(self, texto: str) -> List[float]:
        """Genera el vector de embeddings (dimension 384) para un texto dado."""
        embedding = self.model.encode(texto)
        return embedding.tolist()

    async def guardar_vector_fragmento(self, db: Prisma, fragmento_id: str, embedding: List[float]) -> None:
        """Guarda el vector de embeddings en la columna vector_embedding de un fragmento de conocimiento."""
        # Validar la dimensión del vector
        if len(embedding) != self.dimension:
            raise ValueError(f"La dimensión del vector ({len(embedding)}) no coincide con la del modelo ({self.dimension})")
        
        # pgvector acepta una representación de cadena en formato '[0.1, 0.2, ...]'
        vector_str = str(embedding)
        
        # Prisma no expone campos Unsupported directamente en sus métodos CREATE/UPDATE tipados, 
        # por lo que hacemos uso de execute_raw para insertar/actualizar el vector.
        await db.execute_raw(
            'UPDATE "fragmento_conocimiento" SET "vector_embedding" = CAST($1 AS vector) WHERE "id" = CAST($2 AS uuid);',
            vector_str,
            fragmento_id
        )

    async def buscar_fragmentos_similares(
        self, db: Prisma, query_texto: str, limite: int = 5
    ) -> List[Dict[str, Any]]:
        """Busca fragmentos semánticamente similares usando distancia de coseno (<=>)."""
        # 1. Generar embedding para la consulta
        query_embedding = self.obtener_embedding(query_texto)
        vector_str = str(query_embedding)
        
        # 2. Ejecutar la búsqueda de similitud coseno (<=>) utilizando query_raw
        # Distancia menor es más similar.
        resultados = await db.query_raw(
            '''
            SELECT 
                id, 
                "texto_original", 
                "ruta_seccion", 
                "pagina_inicio", 
                "pagina_fin",
                "documento_id",
                "vector_embedding" <=> CAST($1 AS vector) AS "distancia"
            FROM "fragmento_conocimiento"
            WHERE "vector_embedding" IS NOT NULL
            ORDER BY "distancia" ASC
            LIMIT $2;
            ''',
            vector_str,
            limite
        )
        
        return resultados
