from google import genai
from google.genai import _interactions_errors

from app.config import settings
from curb.llm.base import LLMProvider
from fastapi import HTTPException


class GeminiProvider(LLMProvider):

    def __init__(self):
        if not settings.gemini_api_key:
            raise ValueError("GEMINI_API_KEY is missing from .env")

        self.client = genai.Client(
            api_key=settings.gemini_api_key
        )

    def generate(self, message: str) -> str:
        try:
            interaction = self.client.interactions.create(
                model=settings.gemini_model,
                input=message,
            )

            return interaction.output_text

        except _interactions_errors.InternalServerError as e:
            raise HTTPException(
                status_code=503,
                detail="Gemini is temporarily unavailable. Please try again later."
            ) from e