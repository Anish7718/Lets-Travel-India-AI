from collections.abc import Sequence
from concurrent.futures import ThreadPoolExecutor, as_completed

from backend.app.llm.base import BaseLLMProvider, LLMResponse
from backend.app.llm.providers.ollama import OllamaProvider
from backend.app.llm.providers.azure_foundry import AzureFoundryProvider
from backend.app.llm.providers.groq import GroqProvider


class LLMRouter:

    def __init__(self):
        self.providers: dict[str, BaseLLMProvider] = {
            "ollama": OllamaProvider(),
            "azure": AzureFoundryProvider(),
            "groq": GroqProvider(),
        }

    def get_provider(self, provider_name: str) -> BaseLLMProvider:

        provider_name = provider_name.lower().strip()

        if provider_name not in self.providers:
            available = ", ".join(self.providers.keys())
            raise ValueError(
                f"Unsupported provider '{provider_name}'. "
                f"Available providers: {available}"
            )

        return self.providers[provider_name]

    def generate_with_fallback(
        self,
        provider_name: str,
        system_prompt: str,
        user_prompt: str,
        model: str | None = None,
        fallback_providers: Sequence[str] | None = None,
        temperature: float = 0.3,
        max_tokens: int = 1000,
    ) -> LLMResponse:

        provider_name = provider_name.lower().strip()

        fallback_providers = fallback_providers or [
            "groq",
            "ollama",
        ]

        provider_sequence = [provider_name] + [
            name.lower().strip()
            for name in fallback_providers
            if name.lower().strip() != provider_name
        ]

        errors = []

        for index, name in enumerate(provider_sequence):

            try:
                provider = self.get_provider(name)

                print(f"Trying LLM provider: {name}")

                selected_model = model if index == 0 else None

                response = provider.generate(
                    system_prompt=system_prompt,
                    user_prompt=user_prompt,
                    model=selected_model,
                    temperature=temperature,
                    max_tokens=max_tokens,
                )

                print(f"LLM provider successful: {name}")
                return response

            except Exception as exc:
                errors.append(f"{name}: {exc}")
                print(f"LLM provider failed: {name} - {exc}")

        raise RuntimeError(
            "All LLM providers failed. Details: "
            + " | ".join(errors)
        )

    def generate_ensemble(
        self,
        user_prompt: str,
        system_prompt: str,
        providers: list[str] | None = None,
        synthesis_provider: str = "azure",
        synthesis_model: str | None = None,
        temperature: float = 0.3,
        max_tokens: int = 1000,
    ) -> LLMResponse:

        selected_providers = providers or [
            "ollama",
            "azure",
            "groq",
        ]

        selected_providers = list(dict.fromkeys(
            name.lower().strip() for name in selected_providers
        ))

        if len(selected_providers) < 2:
            raise ValueError(
                "Ensemble mode requires at least two providers."
            )

        for name in selected_providers:
            self.get_provider(name)

        responses = []
        errors = []

        def generate_one(name: str):
            provider = self.get_provider(name)
            return provider.generate(
                system_prompt=system_prompt,
                user_prompt=user_prompt,
                temperature=temperature,
                max_tokens=max_tokens,
            )

        print("Starting parallel ensemble generation...")

        with ThreadPoolExecutor(
            max_workers=len(selected_providers)
        ) as executor:

            futures = {
                executor.submit(generate_one, name): name
                for name in selected_providers
            }

            for future in as_completed(futures):
                name = futures[future]

                try:
                    response = future.result()
                    responses.append(response)
                    print(f"Ensemble provider successful: {name}")

                except Exception as exc:
                    errors.append(f"{name}: {exc}")
                    print(f"Ensemble provider failed: {name} - {exc}")

        if len(responses) < 2:
            raise RuntimeError(
                "Ensemble requires at least two successful responses. "
                + " | ".join(errors)
            )

        synthesis_input = (
            f"Original user question:\n{user_prompt}\n\n"
            "Independent model responses:\n"
        )

        for index, response in enumerate(responses, start=1):
            synthesis_input += (
                f"\nResponse {index} ({response.provider}):\n"
                f"{response.content}\n"
            )

        synthesis_prompt = (
            "You are an expert response synthesizer. "
            "Compare the independent responses, identify agreement "
            "and contradictions, remove repetition, and produce one "
            "clear, accurate and coherent final answer. "
            "Do not invent facts. If responses disagree, explain "
            "the uncertainty."
        )

        synthesis = self.get_provider(synthesis_provider)

        final_response = synthesis.generate(
            system_prompt=synthesis_prompt,
            user_prompt=synthesis_input,
            model=synthesis_model,
            temperature=0.2,
            max_tokens=max_tokens,
        )

        return LLMResponse(
            content=final_response.content,
            provider=f"ensemble:{synthesis_provider}",
            model=final_response.model,
        )


llm_router = LLMRouter()
