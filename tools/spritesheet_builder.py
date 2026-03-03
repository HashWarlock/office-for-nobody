"""
spritesheet_builder.py — Pillow-based frame tiling / cropping for sprite sheet assembly.

Takes one or more raw generated images and arranges them into a horizontal sprite strip
at the correct dimensions for the Clawdi's Pixel Office Phaser game.
"""

from pathlib import Path
from typing import List, Optional
import io


def _load_pil():
    try:
        from PIL import Image
        return Image
    except ImportError:
        raise ImportError(
            "Pillow is required. Install with: pip install Pillow"
        )


def crop_frames_from_sheet(
    source_image,  # PIL.Image
    frames: int,
    frame_width: int,
    frame_height: int,
    strip: str = "horizontal"
) -> List:
    """
    Crop individual frames from a generated sprite sheet.

    The AI generator may return a single wide image with frames side-by-side,
    or a single image that needs tiling. This function handles both.

    Args:
        source_image: PIL Image object of the raw generated image.
        frames:       Expected number of frames.
        frame_width:  Width of each frame in pixels.
        frame_height: Height of each frame in pixels.
        strip:        "horizontal" (default) or "vertical"

    Returns:
        List of PIL Image objects, one per frame.
    """
    Image = _load_pil()
    src_w, src_h = source_image.size

    # If the source is already close to the target sprite sheet size, crop directly
    if strip == "horizontal":
        expected_w = frame_width * frames
        if src_w >= expected_w and src_h >= frame_height:
            # Source is wide enough — crop frames directly
            cropped = source_image.crop((0, 0, expected_w, frame_height))
            frames_list = []
            for i in range(frames):
                box = (i * frame_width, 0, (i + 1) * frame_width, frame_height)
                frames_list.append(cropped.crop(box))
            return frames_list

    # Otherwise tile first frame across all slots
    resized = source_image.resize((frame_width, frame_height), Image.NEAREST)
    return [resized.copy() for _ in range(frames)]


def assemble_spritesheet(
    frames: List,  # List of PIL.Image
    frame_width: int,
    frame_height: int,
    output_path: str
) -> str:
    """
    Assemble a list of PIL frames into a horizontal sprite strip PNG.

    Args:
        frames:       List of PIL Image objects (one per animation frame).
        frame_width:  Width of each frame.
        frame_height: Height of each frame.
        output_path:  Destination file path (will be created/overwritten).

    Returns:
        Absolute path of the saved sprite sheet.
    """
    Image = _load_pil()
    n = len(frames)
    sheet = Image.new("RGBA", (frame_width * n, frame_height), (0, 0, 0, 0))
    for i, frame in enumerate(frames):
        f = frame.convert("RGBA").resize((frame_width, frame_height), Image.NEAREST)
        sheet.paste(f, (i * frame_width, 0))
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    sheet.save(output_path, "PNG")
    return str(Path(output_path).resolve())


def build_from_raw_image(
    raw_image_bytes: bytes,
    frames: int,
    frame_width: int,
    frame_height: int,
    output_path: str
) -> str:
    """
    Full pipeline: raw bytes → crop frames → assemble sprite sheet → save PNG.

    Args:
        raw_image_bytes: Raw PNG/JPEG bytes from image generation API.
        frames:          Number of animation frames.
        frame_width:     Width of each frame in pixels.
        frame_height:    Height of each frame in pixels.
        output_path:     Destination file path.

    Returns:
        Absolute path of the saved sprite sheet.
    """
    Image = _load_pil()
    source = Image.open(io.BytesIO(raw_image_bytes))
    frame_list = crop_frames_from_sheet(source, frames, frame_width, frame_height)
    return assemble_spritesheet(frame_list, frame_width, frame_height, output_path)


def build_single_frame(
    raw_image_bytes: bytes,
    width: int,
    height: int,
    output_path: str
) -> str:
    """
    Save a single-frame image (background, prop, avatar) at the target dimensions.

    Args:
        raw_image_bytes: Raw PNG/JPEG bytes from image generation API.
        width:           Target width in pixels.
        height:          Target height in pixels.
        output_path:     Destination file path.

    Returns:
        Absolute path of the saved image.
    """
    Image = _load_pil()
    source = Image.open(io.BytesIO(raw_image_bytes)).convert("RGBA")
    resized = source.resize((width, height), Image.NEAREST)
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    resized.save(output_path, "PNG")
    return str(Path(output_path).resolve())
