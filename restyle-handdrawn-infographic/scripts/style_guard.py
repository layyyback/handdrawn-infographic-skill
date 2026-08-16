#!/usr/bin/env python3
"""Check broad palette and density properties of a rendered style image."""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
import sys

try:
    from PIL import Image
except ImportError:
    print("error: Pillow is required. Install it with: python3 -m pip install Pillow", file=sys.stderr)
    raise SystemExit(3)


def hex_rgb(value: str) -> tuple[int, int, int]:
    value = value.lstrip("#")
    return tuple(int(value[index:index + 2], 16) for index in (0, 2, 4))


def distance(a: tuple[int, int, int], b: tuple[int, int, int]) -> float:
    return math.sqrt(sum((left - right) ** 2 for left, right in zip(a, b)))


def ratio(count: int, total: int) -> float:
    return round(count / total, 5) if total else 0.0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--image", required=True, type=Path)
    parser.add_argument("--tokens", type=Path)
    parser.add_argument("--expected-aspect", type=float)
    parser.add_argument("--aspect-tolerance", type=float, default=0.025)
    args = parser.parse_args()

    skill_root = Path(__file__).resolve().parent.parent
    tokens_path = args.tokens or skill_root / "references" / "style-tokens.json"
    tokens = json.loads(tokens_path.read_text(encoding="utf-8"))
    rules = tokens["palette_rules"]
    palette = tokens["palette"]

    image = Image.open(args.image).convert("RGB")
    width, height = image.size
    sample = image.copy()
    sample.thumbnail((512, 512))
    if hasattr(sample, "get_flattened_data"):
        pixels = list(sample.get_flattened_data())
    else:
        pixels = list(sample.getdata())
    total = len(pixels)

    paper = hex_rgb(palette["paper"])
    orange = hex_rgb(palette["accent_orange"])
    ink = hex_rgb(palette["ink"])

    paper_count = sum(distance(pixel, paper) <= 38 for pixel in pixels)
    orange_count = sum(distance(pixel, orange) <= 72 for pixel in pixels)
    ink_count = sum(distance(pixel, ink) <= 60 for pixel in pixels)
    blue_purple_count = sum(
        pixel[2] > 70
        and pixel[2] > pixel[0] * 1.18
        and pixel[2] > pixel[1] * 1.08
        for pixel in pixels
    )

    metrics = {
        "image": str(args.image),
        "dimensions": [width, height],
        "aspect": round(width / height, 5),
        "paper_ratio": ratio(paper_count, total),
        "accent_orange_ratio": ratio(orange_count, total),
        "ink_ratio": ratio(ink_count, total),
        "forbidden_blue_purple_ratio": ratio(blue_purple_count, total),
    }

    failures: list[str] = []
    if metrics["paper_ratio"] < rules["paper_ratio_min"]:
        failures.append("paper_ratio below minimum")
    if not rules["accent_ratio_min"] <= metrics["accent_orange_ratio"] <= rules["accent_ratio_max"]:
        failures.append("accent_orange_ratio outside allowed range")
    if metrics["ink_ratio"] < rules["ink_ratio_min"]:
        failures.append("ink_ratio below minimum")
    if metrics["forbidden_blue_purple_ratio"] > rules["forbidden_blue_purple_ratio_max"]:
        failures.append("forbidden_blue_purple_ratio above maximum")
    if args.expected_aspect is not None:
        relative_error = abs(metrics["aspect"] - args.expected_aspect) / args.expected_aspect
        metrics["aspect_relative_error"] = round(relative_error, 5)
        if relative_error > args.aspect_tolerance:
            failures.append("aspect ratio outside tolerance")

    result = {"passed": not failures, "failures": failures, "metrics": metrics}
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if not failures else 1


if __name__ == "__main__":
    raise SystemExit(main())
