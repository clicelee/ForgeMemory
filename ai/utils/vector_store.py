import chromadb
import logging
import os
import numpy as np
from typing import List, Dict, Any
from ai.utils.granite_client import granite_client

logger = logging.getLogger(__name__)

# Text vectors from watsonx.ai and demo mode. Other embedding models add their name to it.
TEXT_COLLECTION = "forgememory_collection"
# Fingerprints from different versions are not comparable, so each version has its own collection.
# Rename it together with changes to AudioProcessor. Reindexing finds earlier ones by the prefix.
AUDIO_COLLECTION_PREFIX = "forgememory_audio"
AUDIO_COLLECTION = f"{AUDIO_COLLECTION_PREFIX}_fingerprint"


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

        try:
            self.refresh_collections()
            for kind, pending in (("audio", self.pending_audio()), ("text", self.pending_text())):
                if pending:
                    logger.warning("%d earlier %s records are missing from search. Run: python -m ai.reindex_%s",
                                   len(pending), kind, kind)
        except Exception as e:
            logger.error(f"Failed to initialize ChromaDB collections: {e}")
            raise

    def refresh_collections(self):
        space = granite_client.embedding_space
        self.collection = self._cosine_collection(f"{TEXT_COLLECTION}_{space}" if space else TEXT_COLLECTION)
        self.audio_collection = self._cosine_collection(AUDIO_COLLECTION)

    def _cosine_collection(self, name: str):
        return self.client.get_or_create_collection(name=name, metadata={"hnsw:space": "cosine"})

    def pending_audio(self) -> Dict[str, Dict[str, Any]]:
        """Metadata by ID of recordings indexed only with an earlier fingerprint."""
        return {i: metadata for i, (metadata, _) in self._pending(AUDIO_COLLECTION_PREFIX, self.audio_collection).items()}

    def pending_text(self) -> Dict[str, tuple]:
        """Metadata and text by ID of excerpts indexed only with another embedding model."""
        return self._pending(TEXT_COLLECTION, self.collection)

    def _pending(self, prefix: str, current) -> Dict[str, tuple]:
        earlier = {}
        for name in sorted(getattr(c, "name", c) for c in self.client.list_collections()):
            if name.startswith(prefix) and name != current.name:
                records = self.client.get_collection(name).get(include=["metadatas", "documents"])
                earlier.update(zip(records["ids"], zip(records["metadatas"], records["documents"])))
        if earlier:
            for record_id in current.get(include=[])["ids"]:
                earlier.pop(record_id, None)
        return earlier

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
