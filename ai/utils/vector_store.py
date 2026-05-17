import chromadb
from chromadb.config import Settings
import os
import numpy as np
from typing import List, Dict, Any
from ai.utils.granite_client import granite_client

class VectorStore:
    def __init__(self):
        self.host = os.getenv("CHROMA_HOST")
        self.port = int(os.getenv("CHROMA_PORT", 8000))
        self.persist_dir = os.getenv("CHROMA_PERSIST_DIR", "/data/chromadb")
        
        if self.host:
            # Use HttpClient when running in Docker/Remote
            print(f"🔗 Connecting to ChromaDB at {self.host}:{self.port}")
            self.client = chromadb.HttpClient(host=self.host, port=self.port)
        else:
            # Use PersistentClient for local development
            print(f"💾 Using local PersistentClient at {self.persist_dir}")
            self.client = chromadb.PersistentClient(path=self.persist_dir)
        
        self.collection_name = "forgememory_collection"
        self.audio_collection_name = "forgememory_audio_collection"
        
        try:
            self.collection = self.client.get_or_create_collection(
                name=self.collection_name,
                metadata={"hnsw:space": "cosine"}
            )
            self.audio_collection = self.client.get_or_create_collection(
                name=self.audio_collection_name,
                metadata={"hnsw:space": "cosine"}
            )
        except Exception as e:
            print(f"❌ Failed to initialize ChromaDB collections: {e}")
            raise e

    def _get_or_create_collections(self):
        try:
            self.collection = self.client.get_or_create_collection(
                name=self.collection_name,
                metadata={"hnsw:space": "cosine"}
            )
            self.audio_collection = self.client.get_or_create_collection(
                name=self.audio_collection_name,
                metadata={"hnsw:space": "cosine"}
            )
        except Exception as e:
            print(f"❌ Failed to get/create ChromaDB collections: {e}")

    def add_documents(self, texts: List[str], metadatas: List[Dict[str, Any]], ids: List[str]):
        self._get_or_create_collections() # Ensure collections exist
        embeddings = granite_client.embed(texts)
        self.collection.add(
            embeddings=embeddings,
            documents=texts,
            metadatas=metadatas,
            ids=ids
        )

    def add_audio_features(self, features: List[np.ndarray], metadatas: List[Dict[str, Any]], ids: List[str]):
        self._get_or_create_collections() # Ensure collections exist
        # Convert numpy arrays to list of floats for ChromaDB
        embeddings = [f.tolist() for f in features]
        self.audio_collection.add(
            embeddings=embeddings,
            metadatas=metadatas,
            ids=ids
        )

    def query(self, query_text: str, n_results: int = 5) -> Dict[str, Any]:
        query_embeddings = granite_client.embed([query_text])[0]
        results = self.collection.query(
            query_embeddings=[query_embeddings],
            n_results=n_results
        )
        return results

    def query_audio(self, query_features: np.ndarray, n_results: int = 5) -> Dict[str, Any]:
        results = self.audio_collection.query(
            query_embeddings=[query_features.tolist()],
            n_results=n_results
        )
        return results

vector_store = VectorStore()
