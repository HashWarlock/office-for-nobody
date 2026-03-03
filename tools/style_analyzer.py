"""
style_analyzer.py — Vision-based style extraction for sprite generation.
Analyzes existing pixel art sprite(s) using a vision LLM (GPT-4o or Claude)
and returns a style fingerprint JSON used by the prompt builder.
"""

import base64
import json
import os
from pathlib import Path


STYLE_PROMPT = """
Analyze this pixel art sprite sheet and return a JSON style fingerprint.
Extract exactly these fields:
- palette: list of 4-6 dominant hex colors (e.g. ["#1a1a2e", "#e94560"])
- pixel_density: short description like "12px pixel art" or "16px pixel art"
- character_height_px: estimated character height in pixels
- shading: shading style like "flat with 1px outline" or "dithered shadows"
- perspective: camera angle like "top-down isometric 2.5D, 45-degree angle"
- style_keywords: list of 3-5 style tags like ["retro arcade", "pixel art", "neon"]

Respond ONLY with valid JSON, no markdown fences, no explanation.
"""

FALLBACK_FINGERPRINT = {
    "palette": ["#1a1a2e", "#e94560", "#ffd700", "#4caf50", "#00ffcc"],
    "pixel_density": "12px pixel art",
    "character_height_px": 32,
    "shading": "flat with 1px outline",
    "perspective": "isometric 2.5D, 45-degree angle",
    "style_keywords": ["retro arcade", "pixel art", "top-down isometric", "neon", "8-bit"]
}


def _encode_image(image_path: str) -> str:
    """Return base64-encoded image string."""
    with open(image_path, "rb") as f:
        return base64.b64encode(f.read()).decode("utf-8")


def _mime_type(image_path: str) -> str:
    ext = Path(image_path).suffix.lower()
    return {"png": "image/png", "jpg": "image/jpeg", "jpeg": "image/jpeg",
            "webp": "image/webp", "gif": "image/gif"}.get(ext.lstrip("."), "image/png")


def analyze_with_openai(image_path: str) -> dict:
    """Use GPT-4o vision to analyze pixel art style."""
    try:
        from openai import OpenAI
        client = OpenAI(api_key=os.environ["OPENAI_API_KEY"])
        b64 = _encode_image(image_path)
        mime = _mime_type(image_path)
        response = client.chat.completions.create(
            model="gpt-4o",
            messages=[{
                "role": "user",
                "content": [
                    {"type": "image_url",
                     "image_url": {"url": f"data:{mime};base64,{b64}"}},
                    {"type": "text", "text": STYLE_PROMPT}
                ]
            }],
            max_tokens=512
        )
        raw = response.choices[0].message.content.strip()
        return json.loads(raw)
    except Exception as e:
        print(f"[style_analyzer] OpenAI vision failed: {e}, using fallback fingerprint")
        return FALLBACK_FINGERPRINT.copy()


def analyze_with_google(image_path: str) -> dict:
    """Use Gemini Pro Vision to analyze pixel art style."""
    try:
        import google.generativeai as genai
        from PIL import Image as PILImage
        genai.configure(api_key=os.environ["GOOGLE_API_KEY"])
        model = genai.GenerativeModel("gemini-pro-vision")
        img = PILImage.open(image_path)
        response = model.generate_content([STYLE_PROMPT, img])
        raw = response.text.strip()
        return json.loads(raw)
    except Exception as e:
        print(f"[style_analyzer] Google vision failed: {e}, using fallback fingerprint")
        return FALLBACK_FINGERPRINT.copy()


def analyze_style(image_path: str, provider: str = "openai") -> dict:
    """
    Analyze the pixel art style of a reference sprite sheet.

    Args:
        image_path: Path to the reference sprite PNG/WebP.
        provider:   "openai" | "google" (Replicate has no vision endpoint)

    Returns:
        Style fingerprint dict with keys: palette, pixel_density,
        character_height_px, shading, perspective, style_keywords.
    """
    if not Path(image_path).exists():
        print(f"[style_analyzer] Reference image not found: {image_path}")
        return FALLBACK_FINGERPRINT.copy()

    if provider == "google":
        fingerprint = analyze_with_google(image_path)
    else:
        fingerprint = analyze_with_openai(image_path)

    # Ensure all required keys are present
    for key, default in FALLBACK_FINGERPRINT.items():
        if key not in fingerprint:
            fingerprint[key] = default

    return fingerprint
