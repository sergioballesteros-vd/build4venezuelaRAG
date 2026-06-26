import os
from dotenv import load_dotenv

# Cargar las variables de entorno desde el archivo .env si existe
load_dotenv()

class Config:
    """Clase centralizada para gestionar las variables de entorno de la aplicación."""
    
    # Configuración de base de datos
    DB_NAME: str = os.getenv("POSTGRES_DB", "build4venezuela")
    DB_USER: str = os.getenv("POSTGRES_USER", "postgres")
    DB_PASSWORD: str = os.getenv("POSTGRES_PASSWORD", "postgres")
    DB_HOST: str = os.getenv("POSTGRES_HOST", "localhost")
    DB_PORT: str = os.getenv("POSTGRES_PORT", "5432")

    @classmethod
    def get_database_url(cls) -> str:
        """Construye y devuelve la URL de conexión para la base de datos PostgreSQL."""
        database_url = os.getenv("DATABASE_URL")
        if database_url:
            return database_url
        
        # Formato de conexión estándar para PostgreSQL compatible con psycopg y SQLAlchemy
        return f"postgresql://{cls.DB_USER}:{cls.DB_PASSWORD}@{cls.DB_HOST}:{cls.DB_PORT}/{cls.DB_NAME}"

# Alias en minúscula para alinearse con el borrador inicial
config = Config