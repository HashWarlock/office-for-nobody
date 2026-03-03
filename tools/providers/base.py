"""
base.py — Abstract base class for sprite generation providers.

All providers implement a single generate() method that accepts a prompt and
target dimensions and returns a PIL Image object.
"""

from abc import ABC, abstractmethod


class SpriteProvider(ABC):
    """Abstract base class for image generation backends."""

    @abstractmethod
    def generate(self, prompt: str, width: int, height: int):
        """
        Generate a sprite image from a text prompt.

        Args:
            prompt: Detailed pixel art generation prompt.
            width:  Target image width in pixels.
            height: Target image height in pixels.

        Returns:
            PIL.Image object containing the generated image.
        """
        ...
