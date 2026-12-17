from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    app_name: str="CriSenta"
    debug: bool=False
    llm_provider:str="gemini"
    llm_model:str="gemini-4-hydrogen"
    gemini_api_key:str
    model_config=SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )

settings=Settings()