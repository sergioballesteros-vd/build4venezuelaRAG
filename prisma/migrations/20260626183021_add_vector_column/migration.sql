-- Enable pgvector extension
CREATE EXTENSION IF NOT EXISTS vector;

-- AlterTable
ALTER TABLE "fragmento_conocimiento" ADD COLUMN     "vector_embedding" vector(384);
