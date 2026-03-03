"""
openai_provider.py — DALL-E 3 / gpt-image-1 backend for sprite generation.

Reads OPENAI_API_KEY from environment.
Supported models: dall-e-3, dall-e-2, gpt-image-1 (if available).
"""

import io
import os
import urllib.request

from .base import SpriteProvider


# DALL-E 3 supports only these sizes:
_DALLE3_SIZES = {
    (1024, 1024): "1024x1024",
    (1792, 1024): "1792x1024",
    (1024, 1792): "1024x1792",
}
_DALLE3_DEFAULT = "1024x1024"


def _nearest_dalle3_size(width: int, height: int) -> str:
    """Return the closest DALL-E 3 supported size for given dimensions."""
    if width > height:
        return "1792x1024"
    elif height > width:
        return "1024x1792"
    return "1024x1024"


class OpenAIProvider(SpriteProvider):
    """Generates sprites using OpenAI DALL-E 3."""

    def __init__(self, model: str = "dall-e-3"):
        self.model = model
        self._client = None

    def _get_client(self):
        if self._client is None:
            try:
                from openai import OpenAI
            except ImportError:
                raise ImportError("openai package required: pip install openai")
            api_key = os.environ.get("OPENAI_API_KEY")
            if not api_key:
                raise EnvironmentError("OPENAI_API_KEY environment variable not set")
            self._client = OpenAI(api_key=api_key)
        return self._client

    def generate(self, prompt: str, width: int, height: int):
        """Generate sprite using DALL-E 3 and return PIL Image."""
        try:
            from PIL import Image
        except ImportError:
            raise ImportError("Pillow required: pip install Pillow")

        client = self._get_client()
        size = _nearest_dalle3_size(width, height)

        print(f"[openai_provider] Generating {size} image with {self.model}...")
        print(f"[openai_provider] Prompt: {prompt[:120]}...")

        response = client.images.generate(
            model=self.model,
            prompt=prompt,
            n=1,
            size=size,
            response_format="url"
        )

        image_url = response.data[0].url
        print(f"[openai_provider] Image URL: {image_url[:80]}...")

        with urllib.request.urlopen(image_url) as resp:
            image_bytes = resp.read()

        img = Image.open(io.BytesIO(image_bytes)).convert("RGBA")
        # Resize to requested dimensions using nearest-neighbor for pixel art
        if img.size != (width, height):
            img = img.resize((width, height), Image.NEAREST)

        return img
