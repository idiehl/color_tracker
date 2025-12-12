#!/usr/bin/env python3
"""
SnapPalette – extract dominant colors from an image and generate a palette image.

Usage:
    python snap_palette.py path/to/image.jpg --colors 6
"""

import argparse
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from sklearn.cluster import KMeans


def extract_colors(image_path: Path, n_colors: int = 5, sample_size: int = 5000):
    """Return a list of dominant colors (RGB tuples) from the image."""
    if not image_path.exists():
        raise FileNotFoundError(f"Image not found: {image_path}")

    img = Image.open(image_path).convert("RGB")

    # Downscale for speed but keep aspect ratio
    max_size = 400
    img.thumbnail((max_size, max_size))

    pixels = np.array(img).reshape(-1, 3)

    # Randomly sample pixels for clustering to keep it fast
    if len(pixels) > sample_size:
        indices = np.random.choice(len(pixels), size=sample_size, replace=False)
        sample = pixels[indices]
    else:
        sample = pixels

    # K-Means clustering to find dominant colors
    kmeans = KMeans(n_clusters=n_colors, random_state=42, n_init=10)
    kmeans.fit(sample)

    centers = kmeans.cluster_centers_.astype(int)

    # Sort colors by how common they are in the sample
    labels = kmeans.predict(sample)
    counts = np.bincount(labels, minlength=n_colors)
    order = np.argsort(-counts)  # descending by frequency

    # convert numpy ints to plain Python ints
    ordered_colors = [tuple(int(c) for c in centers[i]) for i in order]
    return ordered_colors


def rgb_to_hex(rgb):
    """Convert (R, G, B) tuple to #rrggbb."""
    r, g, b = rgb
    return "#{:02x}{:02x}{:02x}".format(r, g, b)


def pick_text_color(rgb):
    """Return black or white based on background luminance for readability."""
    r, g, b = rgb
    luminance = 0.299 * r + 0.587 * g + 0.114 * b
    return (0, 0, 0) if luminance > 160 else (255, 255, 255)


def create_palette_image(colors, output_path: Path, width: int = 800, height: int = 160):
    """Create and save a palette image showing each color with its hex code."""
    n = len(colors)
    if n == 0:
        raise ValueError("No colors provided to create palette.")

    block_width = width // n

    palette = Image.new("RGB", (width, height), (255, 255, 255))
    draw = ImageDraw.Draw(palette)

    try:
        # Try a slightly nicer default font, fall back if it fails
        font = ImageFont.truetype("arial.ttf", 16)
    except Exception:
        font = ImageFont.load_default()

    for idx, color in enumerate(colors):
        # make sure it's plain ints, not numpy types
        color = tuple(int(c) for c in color)

        x0 = idx * block_width
        x1 = (idx + 1) * block_width if idx < n - 1 else width

        # Draw color block
        draw.rectangle([x0, 0, x1, height], fill=color)

        # Draw hex text in the center
        hex_code = rgb_to_hex(color)
        text_color = pick_text_color(color)

        # Measure text size – works across Pillow versions
        if hasattr(draw, "textbbox"):
            bbox = draw.textbbox((0, 0), hex_code, font=font)
            text_w = bbox[2] - bbox[0]
            text_h = bbox[3] - bbox[1]
        else:
            # Older Pillow fallback
            text_w, text_h = draw.textsize(hex_code, font=font)

        text_x = x0 + (block_width - text_w) / 2
        text_y = height / 2 - text_h / 2

        draw.text((text_x, text_y), hex_code, fill=text_color, font=font)

    palette.save(output_path)
    return output_path


def build_parser():
    parser = argparse.ArgumentParser(
        description="SnapPalette – extract dominant colors from an image."
    )
    parser.add_argument("image", type=str, help="Path to input image file")
    parser.add_argument(
        "-c",
        "--colors",
        type=int,
        default=5,
        help="Number of colors to extract (default: 5)",
    )
    parser.add_argument(
        "-o",
        "--output",
        type=str,
        default=None,
        help=(
            "Optional output path for palette image (PNG). "
            "Defaults to <image_stem>_palette.png in the same directory."
        ),
    )
    return parser


def main():
    parser = build_parser()
    args = parser.parse_args()

    image_path = Path(args.image)
    n_colors = args.colors

    if n_colors <= 0:
        print("Number of colors must be a positive integer.")
        return

    try:
        colors = extract_colors(image_path, n_colors=n_colors)
    except FileNotFoundError as e:
        print(e)
        return
    except Exception as e:
        print(f"Failed to process image: {e}")
        return

    hex_codes = [rgb_to_hex(c) for c in colors]

    print("Dominant colors (most common → least common):")
    for idx, (rgb, hex_code) in enumerate(zip(colors, hex_codes), start=1):
        print(f"{idx}. {hex_code}  RGB{rgb}")

    # Decide output file path
    if args.output:
        output_path = Path(args.output)
    else:
        output_path = image_path.with_name(image_path.stem + "_palette.png")

    try:
        saved_path = create_palette_image(colors, output_path)
    except Exception as e:
        print(f"Failed to create palette image: {e}")
        return

    print(f"\nPalette image saved to: {saved_path}")


if __name__ == "__main__":
    main()
