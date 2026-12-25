from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import List
import os

class Settings(BaseSettings):
    # App Settings
    PROJECT_NAME: str = "ForgeMemory"
    API_V1_STR: str = "/api/v1"
    
    # AI service: an OpenAI-compatible API if AI_BASE_URL is set, otherwise watsonx.ai
    AI_BASE_URL: str = ""
    WATSONX_API_KEY: str = ""
    WATSONX_PROJECT_ID: str = ""
    WATSONX_URL: str = "https://us-south.ml.cloud.ibm.com"
    
    # Database Settings
    DATABASE_URL: str
    
    # ChromaDB Settings
    CHROMA_PERSIST_DIR: str = "/data/chromadb"
    CHROMA_HOST: str = "chromadb"
    CHROMA_PORT: int = 8000
    
    # AI Settings
    GRANITE_MODEL_ID: str = os.getenv("GRANITE_MODEL_ID", "ibm/granite-8b-code-instruct")
    GRANITE_EMBEDDING_MODEL: str = "ibm/granite-embedding-278m-multilingual"
    RAG_TOP_K: int = 5
    CHUNK_SIZE: int = 512
    CHUNK_OVERLAP: int = 64
    WHISPER_MODEL_SIZE: str = "base"
    
    # Backend Settings
    CORS_ORIGINS: List[str] = ["http://localhost:3000", "http://localhost:5173"]
    LOG_LEVEL: str = "INFO"
    
    # Demo Mode
    DEMO_MODE: bool = False

    # For servers with about 512 MB of memory and no lasting storage:
    # no speech recognition, and sample records after every start
    LIGHT_SERVER: bool = False

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore"
    )

settings = Settings()
