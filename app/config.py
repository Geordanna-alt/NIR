from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "NIR"
    debug: bool = False
    log_level: str = "INFO"

    qdrant_host: str = "localhost"
    qdrant_port: int = 6333
    collection_name: str = "education_docs"

    llm_provider: str = "ollama"
    ollama_base_url: str = "http://localhost:11434"
    llm_model: str = "qwen2.5"
    llm_fallback_model: str = "llama3"
    llm_temperature: float = 0.7
    llm_top_p: float = 0.9
    llm_max_tokens: int = 1024
    llm_context_window: int = 8192

    openai_api_key: str = ""
    openai_base_url: str = ""

    yandex_folder_id: str = ""

    embedding_model: str = "intfloat/multilingual-e5-small"
    embedding_dimension: int = 384

    chunk_size: int = 400
    chunk_overlap: int = 50
    max_chunk_chars: int = 200_000

    hf_token: str = ""

    data_dir: Path = Path("data")


settings = Settings()
