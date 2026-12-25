"""Text generation and embeddings, from watsonx.ai or any OpenAI-compatible service."""
import logging
import os
import re
from functools import cached_property

import httpx
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)

MAX_NEW_TOKENS = 1024
EMBEDDING_BATCH = 50


class WatsonxProvider:
    def __init__(self):
        self.api_key = os.getenv("WATSONX_API_KEY")
        self.project_id = os.getenv("WATSONX_PROJECT_ID")
        self.url = os.getenv("WATSONX_URL", "https://us-south.ml.cloud.ibm.com")
        self.model_id = os.getenv("GRANITE_MODEL_ID", "ibm/granite-8b-code-instruct")
        self.embedding_model_id = os.getenv("GRANITE_EMBEDDING_MODEL", "ibm/granite-embedding-278m-multilingual")

    @cached_property
    def credentials(self):
        from ibm_watsonx_ai import Credentials

        return Credentials(url=self.url, api_key=self.api_key)

    @cached_property
    def model(self):
        from ibm_watsonx_ai.foundation_models import Model
        from ibm_watsonx_ai.metanames import GenTextParamsMetaNames as GenParams

        return Model(
            model_id=self.model_id,
            params={GenParams.MAX_NEW_TOKENS: MAX_NEW_TOKENS, GenParams.DECODING_METHOD: "greedy"},
            credentials=self.credentials,
            project_id=self.project_id,
        )

    @cached_property
    def embeddings(self):
        from ibm_watsonx_ai.foundation_models import Embeddings

        return Embeddings(
            model_id=self.embedding_model_id,
            credentials=self.credentials,
            project_id=self.project_id,
        )

    def generate(self, prompt: str) -> str:
        return self.model.generate_text(prompt=prompt)

    def embed(self, texts: list[str]) -> list[list[float]]:
        return self.embeddings.embed_documents(texts)


class OpenAICompatibleProvider:
    """The defaults are IBM Granite 4.0 Micro and BGE-M3 on Cloudflare Workers AI, which has a free plan."""

    def __init__(self, base_url: str, transport: httpx.BaseTransport | None = None):
        self.model_id = os.getenv("AI_CHAT_MODEL", "@cf/ibm-granite/granite-4.0-h-micro")
        self.embedding_model_id = os.getenv("AI_EMBEDDING_MODEL", "@cf/baai/bge-m3")
        self.client = httpx.Client(
            base_url=base_url.rstrip("/") + "/",
            headers={"Authorization": f"Bearer {os.getenv('AI_API_KEY', '')}"},
            timeout=60,
            transport=transport,
        )

    def _post(self, path: str, payload: dict) -> dict:
        response = self.client.post(path, json=payload)
        if response.is_error:
            # The default httpx message contains the URL, which may include an account ID.
            raise RuntimeError(f"AI service answered {response.status_code} for {payload['model']}")
        return response.json()

    def generate(self, prompt: str) -> str:
        answer = self._post("chat/completions", {
            "model": self.model_id,
            "messages": [{"role": "user", "content": prompt}],
            "max_tokens": MAX_NEW_TOKENS,
            "temperature": 0,
        })
        return answer["choices"][0]["message"]["content"]

    def embed(self, texts: list[str]) -> list[list[float]]:
        vectors = []
        for start in range(0, len(texts), EMBEDDING_BATCH):
            batch = texts[start:start + EMBEDDING_BATCH]
            answer = self._post("embeddings", {"model": self.embedding_model_id, "input": batch})
            rows = sorted(answer["data"], key=lambda row: row["index"])
            if len(rows) != len(batch):
                raise RuntimeError(f"AI service returned {len(rows)} embeddings for {len(batch)} texts")
            vectors.extend(row["embedding"] for row in rows)
        return vectors


class GraniteClient:
    def __init__(self):
        if not self.demo_mode and not os.getenv("AI_BASE_URL") and not os.getenv("WATSONX_API_KEY"):
            logger.warning("No AI service is configured. Set AI_BASE_URL, WATSONX_API_KEY or DEMO_MODE=true.")

    @cached_property
    def provider(self) -> WatsonxProvider | OpenAICompatibleProvider:
        base_url = os.getenv("AI_BASE_URL")
        return OpenAICompatibleProvider(base_url) if base_url else WatsonxProvider()

    @property
    def demo_mode(self) -> bool:
        # Read per call so DEMO_MODE can be flipped at runtime (e.g. in tests)
        return os.getenv("DEMO_MODE") == "true"

    @property
    def embedding_space(self) -> str:
        """Name of the vector space. Vectors from different embedding models cannot be compared."""
        if self.demo_mode or not isinstance(self.provider, OpenAICompatibleProvider):
            return ""
        return re.sub(r"[^a-z0-9]+", "_", self.provider.embedding_model_id.lower()).strip("_")

    def generate(self, prompt: str) -> str:
        if self.demo_mode:
            return "This is a mock response in DEMO_MODE."

        return self.provider.generate(prompt)

    def embed(self, texts: list[str]) -> list[list[float]]:
        if self.demo_mode:
            return [[0.0] * 384 for _ in texts]  # Mock embedding

        return self.provider.embed(texts)


granite_client = GraniteClient()
