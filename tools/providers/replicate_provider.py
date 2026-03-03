"""
replicate_provider.py — Replicate (Flux / Stable Diffusion) backend.

Reads REPLICATE_API_TOKEN from environment.
Default model: black-forest-labs/flux-schnell (fast, good for pixel art)
Alternative: stability-ai/sdxl for more controlled outputs.
"""

import io
import os
import urllib.request

from .base import SpriteProvider


# Well-known pixel art models on Replicate
PIXEL_ART_MODELS = {
    "flux-schnell": "black-forest-labs/flux-schnell",
    "flux-dev": "black-forest-labs/flux-dev",
    "sdxl": "stability-ai/sdxl:39ed52f2319f9b3d5b4386bd73b4f70cf81c7c0f1cf94b8ef20fc9f0ba7d12ec",
    "pixel-art-xl": "nerijs/pixel-art-xl:f67f2731a08a7bdc840b15dab00b80e9d3ead50b38a38c0b2d65f4b9f62be1e",
}


class ReplicateProvider(SpriteProvider):
    """Generates sprites using Replicate image generation models."""

    def __init__(self, model_alias: str = "flux-schnell"):
        self.model = PIXEL_ART_MODELS.get(model_alias, model_alias)

    def generate(self, prompt: str, width: int, height: int):
        """Generate sprite using Replicate and return PIL Image."""
        try:
            import replicate
        except ImportError:
            raise ImportError("replicate package required: pip install replicate")
        try:
            from PIL import Image
        except ImportError:
            raise ImportError("Pillow required: pip install Pillow")

        token = os.environ.get("REPLICATE_API_TOKEN")
        if not token:
            raise EnvironmentError("REPLICATE_API_TOKEN environment variable not set")
        os.environ["REPLICATE_API_TOKEN"] = token

        print(f"[replicate_provider] Generating with model: {self.model}")
        print(f"[replicate_provider] Prompt: {prompt[:120]}...")

        # Snap dimensions to multiples of 8 (model requirement)
        w = max(256, (width // 8) * 8)
        h = max(256, (height // 8) * 8)

        output = replicate.run(
            self.model,
            input={
                "prompt": prompt,
                "width": w,
                "height": h,
                "num_outputs": 1,
                "num_inference_steps": 4,  # flux-schnell is fast at 4 steps
            }
        )

        # Replicate returns a list of FileOutput objects or URLs
        image_url = str(output[0]) if isinstance(output, list) else str(output)
        print(f"[replicate_provider] Image URL: {image_url[:80]}...")

        with urllib.request.urlopen(image_url) as resp:
            image_bytes = resp.read()

        img = Image.open(io.BytesIO(image_bytes)).convert("RGBA")
        if img.size != (width, height):
            img = img.resize((width, height), Image.NEAREST)

        return img
