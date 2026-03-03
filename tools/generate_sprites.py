#!/usr/bin/env python3
"""
generate_sprites.py — AI-powered sprite generator for Clawdi's Pixel Office.

Analyzes an existing reference sprite to extract the visual style fingerprint,
then uses the chosen image generation backend to produce matched sprites for
the isometric arcade scene.

Usage:
    python tools/generate_sprites.py \\
        --provider openai \\
        --reference frontend/star-idle-spritesheet.png \\
        --type guest_character \\
        --slot 1 \\
        --frames 8 \\
        --frame-size 32 \\
        --out frontend/

    python tools/generate_sprites.py \\
        --provider openai \\
        --reference frontend/star-idle-spritesheet.png \\
        --type background \\
        --out frontend/ \\
        --out-name arcade_iso_bg.png

    # Dry run — show prompt without calling API
    python tools/generate_sprites.py --provider openai \\
        --reference frontend/star-idle-spritesheet.png \\
        --type guest_character --slot 1 --frames 8 --frame-size 32 \\
        --dry-run
"""

import argparse
import json
import os
import sys
from pathlib import Path

# Allow importing from tools/ when run from project root
sys.path.insert(0, str(Path(__file__).parent))

from style_analyzer import analyze_style
from prompt_builder import build_prompt
from spritesheet_builder import build_from_raw_image, build_single_frame


# ── Output filename conventions ──────────────────────────────────────────────

def default_output_name(sprite_type: str, slot: int, frames: int) -> str:
    if sprite_type == "guest_character":
        return f"guest_anim_{slot}.png"
    if sprite_type == "guest_role":
        return f"guest_role_{slot}.png"
    if sprite_type == "background":
        return "arcade_iso_bg.png"
    if sprite_type == "character":
        return "clawdi_idle_spritesheet.png"
    return f"sprite_{sprite_type}.png"


# ── Dimension presets per sprite type ────────────────────────────────────────

DIMENSION_PRESETS = {
    "guest_character": lambda frames, frame_size: (frame_size * frames, frame_size),
    "guest_role":      lambda frames, frame_size: (51, 51),
    "background":      lambda frames, frame_size: (1280, 720),
    "character":       lambda frames, frame_size: (frame_size * frames, frame_size),
    "prop":            lambda frames, frame_size: (frame_size * frames, frame_size),
}


# ── Provider factory ─────────────────────────────────────────────────────────

def make_provider(provider_name: str, model: str = None):
    if provider_name == "openai":
        from providers.openai_provider import OpenAIProvider
        return OpenAIProvider(model=model or "dall-e-3")
    elif provider_name == "replicate":
        from providers.replicate_provider import ReplicateProvider
        return ReplicateProvider(model_alias=model or "flux-schnell")
    elif provider_name == "google":
        from providers.google_provider import GoogleProvider
        return GoogleProvider(model=model or "imagen-3.0-generate-001")
    else:
        raise ValueError(
            f"Unknown provider: {provider_name!r}. "
            "Choose from: openai | replicate | google"
        )


# ── Main pipeline ─────────────────────────────────────────────────────────────

def run(args):
    # 1. Resolve paths
    project_root = Path(__file__).parent.parent
    reference_path = str(project_root / args.reference) if not Path(args.reference).is_absolute() else args.reference
    out_dir = project_root / args.out

    # 2. Style analysis
    print(f"\n[generate_sprites] Analyzing reference: {reference_path}")
    fingerprint = analyze_style(reference_path, provider=args.provider)
    print(f"[generate_sprites] Style fingerprint:\n{json.dumps(fingerprint, indent=2)}")

    # 3. Build prompt
    extra = args.extra_context or None
    prompt = build_prompt(
        fingerprint,
        sprite_type=args.type,
        frames=args.frames,
        frame_size=args.frame_size,
        extra_context=extra
    )
    print(f"\n[generate_sprites] Generation prompt:\n{prompt}\n")

    if args.dry_run:
        print("[generate_sprites] --dry-run: stopping before API call.")
        return

    # 4. Determine dimensions
    preset = DIMENSION_PRESETS.get(args.type, DIMENSION_PRESETS["character"])
    total_width, total_height = preset(args.frames, args.frame_size)

    print(f"[generate_sprites] Target dimensions: {total_width}x{total_height}px")

    # 5. Call image generation API
    provider = make_provider(args.provider, model=getattr(args, "model", None))
    img = provider.generate(prompt, total_width, total_height)

    # 6. Serialize PIL image to bytes for spritesheet builder
    import io
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    raw_bytes = buf.getvalue()

    # 7. Determine output filename
    out_name = args.out_name or default_output_name(args.type, args.slot, args.frames)
    out_path = str(out_dir / out_name)

    # 8. Assemble sprite sheet or save single frame
    single_frame_types = {"background", "guest_role"}
    if args.type in single_frame_types:
        saved = build_single_frame(raw_bytes, total_width, total_height, out_path)
    else:
        saved = build_from_raw_image(
            raw_bytes,
            frames=args.frames,
            frame_width=args.frame_size,
            frame_height=args.frame_size,
            output_path=out_path
        )

    print(f"\n[generate_sprites] Saved sprite sheet: {saved}")

    # Also generate guest_role avatar if requested for guest characters
    if args.type == "guest_character" and args.slot:
        role_name = f"guest_role_{args.slot}.png"
        role_path = str(out_dir / role_name)
        # Use first frame as avatar
        from PIL import Image as PILImage
        src = PILImage.open(saved)
        frame = src.crop((0, 0, args.frame_size, args.frame_size))
        frame = frame.resize((51, 51), PILImage.NEAREST)
        frame.save(role_path, "PNG")
        print(f"[generate_sprites] Saved role avatar: {role_path}")


def main():
    parser = argparse.ArgumentParser(
        description="AI sprite generator for Clawdi's Pixel Office arcade scene"
    )
    parser.add_argument(
        "--provider",
        choices=["openai", "replicate", "google"],
        default="openai",
        help="Image generation backend"
    )
    parser.add_argument(
        "--model",
        default=None,
        help="Specific model to use (optional, uses provider default)"
    )
    parser.add_argument(
        "--reference",
        default="frontend/star-idle-spritesheet.png",
        help="Path to reference sprite for style analysis"
    )
    parser.add_argument(
        "--type",
        default="guest_character",
        choices=["guest_character", "guest_role", "background", "character", "prop"],
        help="Type of sprite to generate"
    )
    parser.add_argument(
        "--slot",
        type=int,
        default=1,
        help="Guest slot number (1-6) for guest_character type"
    )
    parser.add_argument(
        "--frames",
        type=int,
        default=8,
        help="Number of animation frames"
    )
    parser.add_argument(
        "--frame-size",
        type=int,
        default=32,
        dest="frame_size",
        help="Pixel size of each frame (width = height)"
    )
    parser.add_argument(
        "--out",
        default="frontend/",
        help="Output directory for generated sprites"
    )
    parser.add_argument(
        "--out-name",
        default=None,
        dest="out_name",
        help="Override output filename"
    )
    parser.add_argument(
        "--extra-context",
        default=None,
        dest="extra_context",
        help="Extra context appended to the generation prompt"
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        dest="dry_run",
        help="Show prompt and fingerprint without calling the API"
    )

    args = parser.parse_args()
    run(args)


if __name__ == "__main__":
    main()
