import json
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError

from backend.app.core.config import settings
from backend.app.llm.base import BaseLLMProvider, LLMResponse


class OllamaProvider(BaseLLMProvider):

    def generate(
        self,
        system_prompt: str,
        user_prompt: str,
        model: str | None = None,
        temperature: float = 0.3,
        max_tokens: int = 1000,
    ) -> LLMResponse:

        selected_model = model or settings.OLLAMA_MODEL

        url = settings.OLLAMA_BASE_URL.rstrip("/") + "/api/chat"

        payload = {
            "model": selected_model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            "stream": False,
            "options": {
                "temperature": temperature,
                "num_predict": max_tokens,
            },
        }

        request = Request(
            url,
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )

        try:
            with urlopen(request, timeout=180) as response:
                result = json.loads(response.read().decode("utf-8"))

            content = result.get("message", {}).get("content", "")

            if not content:
                raise RuntimeError("Ollama returned an empty response.")

            return LLMResponse(
                content=content,
                provider="ollama",
                model=selected_model,
            )

        except HTTPError as exc:
            detail = exc.read().decode("utf-8", errors="replace")
            raise RuntimeError(
                f"Ollama HTTP error {exc.code}: {detail}"
            ) from exc

        except URLError as exc:
            raise RuntimeError(
                f"Cannot connect to Ollama: {exc}"
            ) from exc
