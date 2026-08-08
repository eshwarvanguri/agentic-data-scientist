import os
from pathlib import Path
try:
    from pydantic_settings import BaseSettings
except ImportError:
    from pydantic import BaseModel as BaseSettings

class Settings(BaseSettings):
    PROJECT_NAME: str = "Agentic Data Scientist"
    API_V1_STR: str = "/api"
    
    BASE_DIR: str = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    SAMPLE_DB_PATH: str = os.path.join(BASE_DIR, "sample_datasets", "agentic_ds.db")
    ARTIFACTS_DIR: str = os.path.join(BASE_DIR, "artifacts")
    
    # SQLite backend for MLflow tracking
    MLFLOW_TRACKING_URI: str = f"sqlite:///{os.path.join(BASE_DIR, 'mlflow.db')}"
    
    CODE_TIMEOUT_SECONDS: int = 30
    MAX_MEMORY_MB: int = 1024
    ALLOW_ARBITRARY_SQL: bool = False

settings = Settings()
os.makedirs(settings.ARTIFACTS_DIR, exist_ok=True)
