from functools import lru_cache
from pathlib import Path
from pydantic import BaseModel
import os
from dotenv import load_dotenv

load_dotenv()

ROOT = Path(__file__).resolve().parent.parent


class Settings(BaseModel):
    # OpenAI
    openai_api_key: str = os.getenv("OPENAI_API_KEY", "")
    openai_model: str = os.getenv("OPENAI_MODEL", "gpt-5-mini")
    embedding_model: str = os.getenv("EMBEDDING_MODEL", "text-embedding-3-large")
    embedding_dimension: int = int(os.getenv("EMBEDDING_DIMENSION", "3072"))

    # Pinecone
    pinecone_api_key: str = os.getenv("PINECONE_API_KEY", "")
    pinecone_index_name: str = os.getenv("PINECONE_INDEX_NAME", "cloudops-sentinel-openai-self-rag")
    pinecone_namespace: str = os.getenv("PINECONE_NAMESPACE", "incident-runbooks")
    pinecone_cloud: str = os.getenv("PINECONE_CLOUD", "aws")
    pinecone_region: str = os.getenv("PINECONE_REGION", "us-east-1")

    # Internet search
    tavily_api_key: str = os.getenv("TAVILY_API_KEY", "")

    # Self-RAG controls
    top_k: int = int(os.getenv("TOP_K", "5"))
    max_support_retries: int = int(os.getenv("MAX_SUPPORT_RETRIES", "2"))
    max_retrieval_rewrites: int = int(os.getenv("MAX_RETRIEVAL_REWRITES", "2"))
    max_web_rewrites: int = int(os.getenv("MAX_WEB_REWRITES", "2"))

    is_vercel: bool = bool(os.getenv("VERCEL") or os.getenv("VERCEL_ENV"))
    database_path: str = os.getenv(
        "DATABASE_PATH",
        "/tmp/audit.db" if os.getenv("VERCEL") or os.getenv("VERCEL_ENV") else "data/audit.db",
    )
    langgraph_database_path: str = os.getenv(
        "LANGGRAPH_DATABASE_PATH",
        "/tmp/langgraph_memory.sqlite" if os.getenv("VERCEL") or os.getenv("VERCEL_ENV") else "data/langgraph_memory.sqlite",
    )

    @property
    def database_file(self) -> Path:
        p = Path(self.database_path)
        if self.is_vercel and not str(p).startswith("/tmp/"):
            return Path("/tmp/audit.db")
        return p if p.is_absolute() else ROOT / p

    @property
    def langgraph_database_file(self) -> Path:
        p = Path(self.langgraph_database_path)
        if self.is_vercel and not str(p).startswith("/tmp/"):
            return Path("/tmp/langgraph_memory.sqlite")
        return p if p.is_absolute() else ROOT / p

    @property
    def uploads_dir(self) -> Path:
        return Path("/tmp/uploads") if self.is_vercel else ROOT / "uploads"



@lru_cache
def get_settings() -> Settings:
    return Settings()
