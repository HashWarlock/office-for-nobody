"""
prompt_builder.py — Builds isometric pixel art generation prompts from a style fingerprint.

The fingerprint comes from style_analyzer.py and ensures generated sprites match
the existing Clawdi's Pixel Office color palette and visual style.
"""

from typing import Optional


# ── Prompt templates per sprite type ────────────────────────────────────────

GUEST_CHARACTER_TEMPLATE = (
    "Isometric pixel art character sprite sheet, {frames} frames horizontal, "
    "{frame_size}x{frame_size}px each, transparent background. "
    "Style: {style_keywords}. Color palette: {palette}. "
    "{character_height_px}px tall character, {shading}. "
    "Arcade theme, neon lighting. No text. Clean sprite, white border of 1px. "
    "Animation: idle loop. "
    "Reference style: Clawdi's Pixel Office (retro arcade dashboard)."
)

BACKGROUND_TEMPLATE = (
    "Pseudo-isometric pixel art arcade background, 1280x720px, no characters. "
    "Bowling alley meets retro arcade: converging lanes top-left, claw machines center, "
    "arcade cabinet bank top-right, neon marquee signs on back wall. "
    "Style: {style_keywords}. Color palette: {palette}. "
    "{pixel_density}. {shading}. "
    "Neon lighting, scanline overlay, 2.5D isometric perspective, 45-degree angle. "
    "No text overlaid. Clean pixel grid."
)

CHARACTER_TEMPLATE = (
    "Isometric pixel art character sprite sheet, {frames} frames horizontal, "
    "{frame_size}x{frame_size}px each, transparent background. "
    "Main character: small robot/cat hybrid with pixel headset. "
    "Style: {style_keywords}. Color palette: {palette}. "
    "{character_height_px}px tall character, {shading}. "
    "Arcade theme, idle animation. No text."
)

PROP_TEMPLATE = (
    "Isometric pixel art prop, {frame_size}x{frame_size}px, transparent background. "
    "Arcade / bowling alley prop. "
    "Style: {style_keywords}. Color palette: {palette}. "
    "{pixel_density}. {shading}. "
    "No text. Clean sprite edges."
)


def _fmt_palette(palette: list) -> str:
    """Convert palette list to readable string."""
    if not palette:
        return "#1a1a2e, #e94560, #ffd700"
    return ", ".join(palette[:6])


def _fmt_keywords(keywords: list) -> str:
    """Convert style keywords list to readable string."""
    if not keywords:
        return "retro arcade, pixel art, isometric"
    return ", ".join(keywords[:5])


def build_prompt(
    fingerprint: dict,
    sprite_type: str = "guest_character",
    frames: int = 8,
    frame_size: int = 32,
    extra_context: Optional[str] = None
) -> str:
    """
    Build an image generation prompt from a style fingerprint.

    Args:
        fingerprint:  Style fingerprint dict from style_analyzer.analyze_style().
        sprite_type:  One of: guest_character | background | character | prop
        frames:       Number of animation frames.
        frame_size:   Width/height of each frame in pixels.
        extra_context: Optional extra instruction appended to the prompt.

    Returns:
        Complete prompt string ready for image generation API.
    """
    palette_str = _fmt_palette(fingerprint.get("palette", []))
    keywords_str = _fmt_keywords(fingerprint.get("style_keywords", []))
    pixel_density = fingerprint.get("pixel_density", "12px pixel art")
    character_height_px = fingerprint.get("character_height_px", 32)
    shading = fingerprint.get("shading", "flat with 1px outline")

    template_vars = {
        "frames": frames,
        "frame_size": frame_size,
        "palette": palette_str,
        "style_keywords": keywords_str,
        "pixel_density": pixel_density,
        "character_height_px": character_height_px,
        "shading": shading,
    }

    templates = {
        "guest_character": GUEST_CHARACTER_TEMPLATE,
        "background": BACKGROUND_TEMPLATE,
        "character": CHARACTER_TEMPLATE,
        "prop": PROP_TEMPLATE,
    }

    template = templates.get(sprite_type, GUEST_CHARACTER_TEMPLATE)
    prompt = template.format(**template_vars)

    if extra_context:
        prompt = prompt + " " + extra_context.strip()

    return prompt
