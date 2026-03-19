from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    database_url: str = "postgresql+asyncpg://safeguard:safeguard@localhost:5432/safeguard"
    openai_api_key: str = ""
    openai_model: str = "gpt-5.4-mini"
    openai_embedding_model: str = "text-embedding-3-large"
    data_dir: str = "./data_files"
    model_path: str = "./app/ml/model.joblib"
    kosha_api_key: str = ""
    weather_api_key: str = ""

    model_config = {"env_file": ".env", "env_prefix": "SAFEGUARD_"}


settings = Settings()
