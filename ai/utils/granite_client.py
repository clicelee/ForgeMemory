from ibm_watsonx_ai import APIClient, Credentials
from ibm_watsonx_ai.foundation_models import Model, Embeddings
from ibm_watsonx_ai.metanames import GenTextParamsMetaNames as GenParams
import os
from dotenv import load_dotenv

load_dotenv()

class GraniteClient:
    def __init__(self):
        self.api_key = os.getenv("WATSONX_API_KEY")
        self.project_id = os.getenv("WATSONX_PROJECT_ID")
        self.url = os.getenv("WATSONX_URL", "https://us-south.ml.cloud.ibm.com")
        self.model_id = os.getenv("GRANITE_MODEL_ID", "ibm/granite-8b-code-instruct")
        self.embedding_model_id = os.getenv("GRANITE_EMBEDDING_MODEL", "ibm/granite-embedding-278m-multilingual")
        
        if not self.api_key or not self.project_id:
            import logging
            logging.warning("WATSONX_API_KEY or WATSONX_PROJECT_ID is missing. AI features will fail unless DEMO_MODE is true.")

        self.credentials = Credentials(
            url=self.url,
            api_key=self.api_key or "missing"
        )
        
        self.client = APIClient(self.credentials)
        if os.getenv("DEMO_MODE") != "true":
            self.client.set.default_project(self.project_id)
        
        # Initialize Generation Model (Only if not in DEMO_MODE)
        self.model = None
        self.embeddings = None
        
        if os.getenv("DEMO_MODE") != "true":
            generate_params = {
                GenParams.MAX_NEW_TOKENS: 1024,
                GenParams.TEMPERATURE: 0.7,
                GenParams.DECODING_METHOD: "sample"
            }
            
            self.model = Model(
                model_id=self.model_id,
                params=generate_params,
                credentials=self.credentials,
                project_id=self.project_id
            )
            
            # Initialize Embedding Model
            self.embeddings = Embeddings(
                model_id=self.embedding_model_id,
                credentials=self.credentials,
                project_id=self.project_id
            )

    def generate(self, prompt: str) -> str:
        if os.getenv("DEMO_MODE") == "true":
            return "This is a mock response in DEMO_MODE."
        
        response = self.model.generate_text(prompt=prompt)
        return response

    def embed(self, texts: list[str]) -> list[list[float]]:
        if os.getenv("DEMO_MODE") == "true":
            return [[0.0] * 384 for _ in texts] # Mock embedding
            
        embeddings = self.embeddings.embed_documents(texts)
        return embeddings

granite_client = GraniteClient()
