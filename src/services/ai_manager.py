"""AI Provider manager — auto-fallback between providers."""
from src.services.pollinations import PollinationsProvider
from src.services.huggingface import HuggingFaceProvider
import os

class AIManager:
    """Manages multiple AI providers with automatic fallback."""

    def __init__(self):
        self.pollinations = PollinationsProvider()
        self.huggingface = HuggingFaceProvider()
        self.default = os.getenv("DEFAULT_PROVIDER", "pollinations")

    async def generate_image(
        self,
        prompt: str,
        width: int = 1024,
        height: int = 1024,
        provider: str | None = None,
        model: str = "flux",
    ) -> bytes:
        """Generate image with selected or default provider."""
        selected = provider or self.default

        if selected == "pollinations":
            return await self.pollinations.generate(prompt, width, height, model=model)
        elif selected == "huggingface":
            return await self.huggingface.generate(prompt, model, width, height)
        else:
            raise ValueError(f"Unknown provider: {selected}")

    def get_all_status(self) -> dict:
        return {
            "default": self.default,
            "pollinations": self.pollinations.get_status(),
            "huggingface": self.huggingface.get_status(),
        }
