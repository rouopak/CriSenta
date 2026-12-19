from curb.llm.provider.gemini import GeminiProvider
from curb.llm.provider.nvidia_nim import Nvidia_NimProvider

def get_provider(provider_name: str):
    providers = {
        "gemini": GeminiProvider,
        "nvidia_nim": Nvidia_NimProvider,
    }
    provider_class = providers.get(provider_name)

    if provider_class is None:
        raise ValueError(f"Unsupported provider: {provider_name}")

    return provider_class()