"""HuggingFace image generation — FREE tier with token."""
import httpx
import os


class HuggingFaceProvider:
    """Image generation via HuggingFace Inference API."""

    API_URL = "https://api-inference.huggingface.co/models"

    # Free models available on HF Inference
    MODELS = {
        "flux": "black-forest-labs/FLUX.1-dev",
        "sdxl": "stabilityai/stable-diffusion-xl-base-1.0",
        "sd3": "stabilityai/stable-diffusion-3-medium-diffusers",
    }

    def __init__(self):
        self.token = os.getenv("HUGGINGFACE_TOKEN", "")
        self.headers = {}
        if self.token:
            self.headers["Authorization"] = f"Bearer {self.token}"

    async def generate(
        self,
        prompt: str,
        model: str = "flux",
        width: int = 1024,
        height: int = 1024,
    ) -> bytes:
        """Generate image from prompt using HuggingFace."""
        model_id = self.MODELS.get(model, model)
        url = f"{self.API_URL}/{model_id}"

        payload = {"inputs": prompt, "parameters": {"width": width, "height": height}}

        async with httpx.AsyncClient(timeout=180) as client:
            response = await client.post(url, headers=self.headers, json=payload)
            if response.status_code == 503:
                return {"error": "Model is loading, retry in a few seconds"}
            response.raise_for_status()
            return response.content

    def get_status(self) -> dict:
        return {
            "provider": "huggingface",
            "status": "configured" if self.token else "needs_token",
            "free": True,
            "key_required": True,
            "models": list(self.MODELS.keys()),
        }
