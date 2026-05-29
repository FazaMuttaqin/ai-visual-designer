"""Pollinations.ai image generation — 100% FREE, no API key needed."""
import httpx
import urllib.parse
import time
import random


class PollinationsProvider:
    """Free image generation via Pollinations.ai — no API key required."""

    BASE_URL = "https://image.pollinations.ai/prompt"

    async def generate(
        self,
        prompt: str,
        width: int = 1024,
        height: int = 1024,
        seed: int | None = None,
        model: str = "flux",
    ) -> bytes:
        """Generate image from prompt. Returns raw image bytes."""
        if seed is None:
            seed = random.randint(0, 999999)

        encoded_prompt = urllib.parse.quote(prompt)
        url = f"{self.BASE_URL}/{encoded_prompt}"
        params = {
            "width": width,
            "height": height,
            "seed": seed,
            "model": model,
            "nologo": "true",
        }

        async with httpx.AsyncClient(timeout=120) as client:
            response = await client.get(url, params=params)
            response.raise_for_status()
            return response.content

    def get_status(self) -> dict:
        return {"provider": "pollinations.ai", "status": "active", "free": True, "key_required": False}
