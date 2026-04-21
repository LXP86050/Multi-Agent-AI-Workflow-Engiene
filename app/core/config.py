import os
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    PROJECT_NAME: str = "Multi-Agent Workflow Engine"
    API_V1_STR: str = "/api/v1"
    
    # Azure OpenAI configs
    AZURE_OPENAI_API_KEY: str = os.getenv("AZURE_OPENAI_API_KEY", "mock_key")
    AZURE_OPENAI_ENDPOINT: str = os.getenv("AZURE_OPENAI_ENDPOINT", "mock_endpoint")
    AZURE_OPENAI_API_VERSION: str = os.getenv("AZURE_OPENAI_API_VERSION", "2024-02-15-preview")
    AZURE_OPENAI_CHAT_DEPLOYMENT_NAME: str = os.getenv("AZURE_OPENAI_CHAT_DEPLOYMENT_NAME", "gpt-4")

    # Flag for testing without real LLM calls
    MOCK_LLM: bool = os.getenv("MOCK_LLM", "true").lower() == "true"

    class Config:
        env_file = ".env"

settings = Settings()
