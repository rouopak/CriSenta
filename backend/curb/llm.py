from google import genai
from app.config import settings
from fastapi import HTTPException

client=genai.Client(
    api_key=settings.gemini_api_key
)

def generate_response(message:str)->str:
    try:
        interaction=client.interactions.create(
        model=settings.llm_model,
        input=message,
        )
        return interaction.output_text
    except genai.errors.InternalServerError as e:
        raise HTTPException(
            status_code=503,
            detail="Gemini is facing high, try agin later"
        ) from e

