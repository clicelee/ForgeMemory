from functools import cached_property
from ibm_watsonx_ai import Credentials
from ibm_watsonx_ai.foundation_models import Model, Embeddings
from ibm_watsonx_ai.metanames import GenTextParamsMetaNames as GenParams
import logging
import os
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)

class GraniteClient:
    def __init__(self):
        self.api_key = os.getenv("WATSONX_API_KEY")
        self.project_id = os.getenv("WATSONX_PROJECT_ID")
        self.url = os.getenv("WATSONX_URL", "https://us-south.ml.cloud.ibm.com")
        self.model_id = os.getenv("GRANITE_MODEL_ID", "ibm/granite-8b-code-instruct")
        self.embedding_model_id = os.getenv("GRANITE_EMBEDDING_MODEL", "ibm/granite-embedding-278m-multilingual")

        if not self.api_key or not self.project_id:
            logger.warning("WATSONX_API_KEY or WATSONX_PROJECT_ID is missing. AI features will fail unless DEMO_MODE is true.")

        self.credentials = Credentials(
            url=self.url,
            api_key=self.api_key or "missing"
        )

    @cached_property
    def model(self):
        return Model(
            model_id=self.model_id,
            params={GenParams.MAX_NEW_TOKENS: 1024, GenParams.DECODING_METHOD: "greedy"},
            credentials=self.credentials,
            project_id=self.project_id,
        )

    @cached_property
    def embeddings(self):
        return Embeddings(
            model_id=self.embedding_model_id,
            credentials=self.credentials,
            project_id=self.project_id,
        )

    @property
    def demo_mode(self) -> bool:
        # Read per call so DEMO_MODE can be flipped at runtime (e.g. in tests)
        return os.getenv("DEMO_MODE") == "true"

    def generate(self, prompt: str) -> str:
        if self.demo_mode:
            return "This is a mock response in DEMO_MODE."

        return self.model.generate_text(prompt=prompt)

    def embed(self, texts: list[str]) -> list[list[float]]:
        if self.demo_mode:
            return [[0.0] * 384 for _ in texts]  # Mock embedding

        return self.embeddings.embed_documents(texts)

granite_client = GraniteClient()
