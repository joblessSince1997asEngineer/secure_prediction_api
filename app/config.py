import os
from pydantic import BaseModel

class Settings(BaseModel):
    PROJECT_NAME: str = "Secure Prediction API"
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./predictions.db")

settings = Settings()