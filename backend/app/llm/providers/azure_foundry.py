from openai import OpenAI

from backend.app.core.config import settings
from backend.app.llm.base import BaseLLMProvider, LLMResponse


class AzureFoundryProvider(BaseLLMProvider):

    def generate(
        self,
        system_prompt: str,
        user_prompt: str,
        model: str | None = None,
        temperature: float = 0.3,
        max_tokens: int = 1000,
    ) -> LLMResponse:

        if not settings.AZURE_AI_FOUNDRY_API_KEY:
            raise RuntimeError("Azure API key is not configured.")

        if not settings.AZURE_AI_FOUNDRY_BASE_URL:
            raise RuntimeError("Azure endpoint is not configured.")

        selected_model = model or settings.AZURE_AI_FOUNDRY_MODEL

        client = OpenAI(
            base_url=settings.AZURE_AI_FOUNDRY_BASE_URL,
            api_key=settings.AZURE_AI_FOUNDRY_API_KEY,
            timeout=90.0,
            max_retries=1,
        )

        response = client.responses.create(
            model=selected_model,
            instructions=system_prompt,
            input=user_prompt,
            temperature=temperature,
            max_output_tokens=max_tokens,
        )

        content = response.output_text

        if not content:
            raise RuntimeError("Azure returned an empty response.")

        return LLMResponse(
            content=content,
            provider="azure",
            model=selected_model,
        )
