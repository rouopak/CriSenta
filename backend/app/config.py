from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "CriSenta"
    debug: bool = False

    # Provider selection
    llm_provider: str = "gemini"

    # Gemini
    gemini_api_key: str | None = None
    gemini_model: str | None = None

    # NVIDIA NIM
    nvidia_api_key: str | None = None
    nvidia_model: str = "nvidia/nemotron-3.5-lightning-30b-a3b"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )


settings = Settings()