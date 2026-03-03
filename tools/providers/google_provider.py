"""
google_provider.py — Google Imagen 3 backend for sprite generation.

Reads GOOGLE_API_KEY from environment.
Uses the google-generativeai SDK with Imagen model.
"""

import io
import os

from .base import SpriteProvider


class GoogleProvider(SpriteProvider):
    """Generates sprites using Google Imagen via generativeai SDK."""

    def __init__(self, model: str = "imagen-3.0-generate-001"):
        self.model = model

    def generate(self, prompt: str, width: int, height: int):
        """Generate sprite using Google Imagen and return PIL Image."""
        try:
            import google.generativeai as genai
        except ImportError:
            raise ImportError(
                "google-generativeai package required: "
                "pip install google-generativeai"
            )
        try:
            from PIL import Image
        except ImportError:
            raise ImportError("Pillow required: pip install Pillow")

        api_key = os.environ.get("GOOGLE_API_KEY")
        if not api_key:
            raise EnvironmentError("GOOGLE_API_KEY environment variable not set")
        genai.configure(api_key=api_key)

        print(f"[google_provider] Generating with model: {self.model}")
        print(f"[google_provider] Prompt: {prompt[:120]}...")

        # Imagen 3 accepts aspect_ratio rather than exact pixel dimensions
        aspect = "1:1"
        if width > height:
            aspect = "16:9"
        elif height > width:
            aspect = "9:16"

        client = genai.ImageGenerationModel(self.model)
        response = client.generate_images(
            prompt=prompt,
            number_of_images=1,
            aspect_ratio=aspect,
        )

        # response.images[0]._pil_image or response.images[0].image.data
        img_data = response.images[0]

        # Try accessing PIL image directly
        if hasattr(img_data, "_pil_image") and img_data._pil_image is not None:
            img = img_data._pil_image.convert("RGBA")
        elif hasattr(img_data, "image") and hasattr(img_data.image, "image_bytes"):
            img = Image.open(io.BytesIO(img_data.image.image_bytes)).convert("RGBA")
        else:
            raise RuntimeError(
                "Unexpected Imagen response format — "
                "check google-generativeai version."
            )

        print(f"[google_provider] Received image: {img.size}")
        if img.size != (width, height):
            img = img.resize((width, height), Image.NEAREST)

        return img
