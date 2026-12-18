from groq import Groq

from backend.app.core.config import settings
from backend.app.llm.base import BaseLLMProvider, LLMResponse


class GroqProvider(BaseLLMProvider):

    def generate(
        self,
        system_prompt: str,
        user_prompt: str,
        model: str | None = None,
        temperature: float = 0.3,
        max_tokens: int = 1000,
    ) -> LLMResponse:

        if not settings.GROQ_API_KEY:
            raise RuntimeError("Groq API key is not configured.")

        selected_model = model or settings.GROQ_MODEL

        client = Groq(
            api_key=settings.GROQ_API_KEY,
            timeout=90.0,
            max_retries=1,
        )

        try:
            response = client.chat.completions.create(
                model=selected_model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
                temperature=temperature,
                max_completion_tokens=max_tokens,
            )

            content = response.choices[0].message.content

            if not content:
                raise RuntimeError("Groq returned an empty response.")

            return LLMResponse(
                content=content,
                provider="groq",
                model=selected_model,
            )

        except Exception as exc:
            raise RuntimeError(
                f"Groq generation failed: {exc}"
            ) from exc
