from openai import (
    OpenAI,
    APIStatusError,
    APIConnectionError,
    RateLimitError
)

from fastapi import HTTPException

from app.config import settings
from curb.llm.base import LLMProvider


class Nvidia_NimProvider(LLMProvider):

    def __init__(self):

        if not settings.nvidia_api_key:
            raise ValueError("NVIDIA_API_KEY is missing from .env")

        self.client = OpenAI(
            base_url="https://integrate.api.nvidia.com/v1",
            api_key=settings.nvidia_api_key
        )

    def generate(self, message: str) -> str:

        try:
            completion = self.client.chat.completions.create(
                model=settings.nvidia_model,

                messages=[
                    {
                        "role": "user",
                        "content": message
                    }
                ],

                temperature=1,
                top_p=0.95,
                max_tokens=16384,

                extra_body={
                    "chat_template_kwargs": {
                        "enable_thinking": True
                    },
                    "reasoning_budget": 16384
                },

                stream=True
            )

            response = []

            for chunk in completion:

                if not chunk.choices:
                    continue

                content = chunk.choices[0].delta.content

                if content is not None:
                    response.append(content)

            return "".join(response)

        except RateLimitError as e:
            raise HTTPException(
                status_code=429,
                detail="NVIDIA API rate limit reached. Please try again later."
            ) from e

        except APIConnectionError as e:
            raise HTTPException(
                status_code=503,
                detail="Unable to connect to NVIDIA API."
            ) from e

        except APIStatusError as e:
            raise HTTPException(
                status_code=e.status_code,
                detail="NVIDIA API request failed."
            ) from e