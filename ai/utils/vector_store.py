import chromadb
import logging
import os
import numpy as np
from typing import List, Dict, Any
from ai.utils.granite_client import granite_client

logger = logging.getLogger(__name__)

class VectorStore:
    def __init__(self):
        self.host = os.getenv("CHROMA_HOST")
        self.port = int(os.getenv("CHROMA_PORT", 8000))
        self.persist_dir = os.getenv("CHROMA_PERSIST_DIR", "/data/chromadb")

        if self.host:
            # Use HttpClient when running in Docker/Remote
            logger.info(f"Connecting to ChromaDB at {self.host}:{self.port}")
            self.client = chromadb.HttpClient(host=self.host, port=self.port)
        else:
            # Use PersistentClient for local development
            logger.info(f"Using local PersistentClient at {self.persist_dir}")
            self.client = chromadb.PersistentClient(path=self.persist_dir)

        self.collection_name = "forgememory_collection"
        self.audio_collection_name = "forgememory_audio_collection"

        try:
            self.refresh_collections()
        except Exception as e:
            logger.error(f"Failed to initialize ChromaDB collections: {e}")
            raise

    def refresh_collections(self):
        self.collection = self.client.get_or_create_collection(
            name=self.collection_name,
            metadata={"hnsw:space": "cosine"}
        )
        self.audio_collection = self.client.get_or_create_collection(
            name=self.audio_collection_name,
            metadata={"hnsw:space": "cosine"}
        )

    def add_documents(self, texts: List[str], metadatas: List[Dict[str, Any]], ids: List[str]):
        self.refresh_collections()  # collections may have been dropped by a reset
        embeddings = granite_client.embed(texts)
        self.collection.add(
            embeddings=embeddings,
            documents=texts,
            metadatas=metadatas,
            ids=ids
        )

    def add_audio_features(self, features: List[np.ndarray], metadatas: List[Dict[str, Any]], ids: List[str]):
        self.refresh_collections()
        # ChromaDB expects plain float lists, not numpy arrays
        embeddings = [f.tolist() for f in features]
        self.audio_collection.add(
            embeddings=embeddings,
            metadatas=metadatas,
            ids=ids
        )

    def query(self, query_text: str, n_results: int = 5, where=None) -> Dict[str, Any]:
        query_embedding = granite_client.embed([query_text])[0]
        return self.collection.query(
            query_embeddings=[query_embedding],
            n_results=n_results,
            where=where
        )

    def query_audio(self, query_features: np.ndarray, n_results: int = 5, where=None) -> Dict[str, Any]:
        return self.audio_collection.query(
            query_embeddings=[query_features.tolist()],
            n_results=n_results,
            where=where
        )

vector_store = VectorStore()
