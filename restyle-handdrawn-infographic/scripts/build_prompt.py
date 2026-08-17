#!/usr/bin/env python3
"""Build a deterministic image-edit prompt from a content manifest."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys


REQUIRED = (
    "mode",
    "canvas",
    "diagram_type",
    "text_blocks",
    "nodes",
    "edges",
    "illustration_plan",
)
VALID_MODES = {"content_preserving", "cover_no_text", "new_series_page"}


def load_json(path: Path) -> dict:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"Cannot read valid JSON from {path}: {exc}") from exc


def validate(manifest: dict) -> None:
    missing = [key for key in REQUIRED if key not in manifest]
    if missing:
        raise ValueError(f"Manifest is missing required keys: {', '.join(missing)}")
    if manifest["mode"] not in VALID_MODES:
        raise ValueError(f"mode must be one of: {', '.join(sorted(VALID_MODES))}")
    if manifest["mode"] == "cover_no_text" and manifest["text_blocks"]:
        raise ValueError("cover_no_text mode requires an empty text_blocks array")
    for index, block in enumerate(manifest["text_blocks"]):
        if not all(key in block for key in ("id", "role", "region", "text")):
            raise ValueError(f"text_blocks[{index}] must include id, role, region, and text")


def formatted_json(value: object) -> str:
    return json.dumps(value, ensure_ascii=False, indent=2)


def build_prompt(manifest: dict, tokens: dict) -> str:
    canvas = manifest["canvas"]
    text_contract = "NONE. The finished image must contain no text."
    if manifest["text_blocks"]:
        text_contract = formatted_json(manifest["text_blocks"])

    palette = tokens["palette"]
    line = tokens["line"]
    characters = tokens["character_system"]
    priority = (
        "1. Exact wording and legibility.\n"
        "2. Correct nodes, grouping, arrows, hierarchy, and reading order.\n"
        "3. Character scenes clearly explain the abstract ideas.\n"
        "4. Match the hand-drawn style system.\n"
        "5. Decorative polish."
    )

    return f"""TASK
Restyle SOURCE into the visual language of STYLE BOARD. Return one finished raster image.

REFERENCE ROLES
- SOURCE controls exact content, composition, hierarchy, arrows, grouping, and reading order.
- STYLE BOARD controls only palette, line quality, paper texture, frame language, and emotional tone.
- CHARACTER BOARD controls only human proportions, poses, gestures, props, and narrative energy.
- Do not copy labels or exact compositions from either reference board.

MODE AND CANVAS
Mode: {manifest['mode']}
Diagram type: {manifest['diagram_type']}
Canvas contract: {formatted_json(canvas)}
Visual goal: {manifest.get('visual_goal', 'Preserve the information and change only the visual language.')}

EXACT TEXT CONTRACT
{text_contract}

STRUCTURE CONTRACT
Nodes:
{formatted_json(manifest['nodes'])}

Edges:
{formatted_json(manifest['edges'])}

Groups:
{formatted_json(manifest.get('groups', []))}

Must keep:
{formatted_json(manifest.get('must_keep', []))}

May change:
{formatted_json(manifest.get('may_change', []))}

CHARACTER STORYBOARD
{formatted_json(manifest['illustration_plan'])}

CHARACTER-LED STORYTELLING — NON-NEGOTIABLE
- Do not merely redraw typography, borders, and colored boxes.
- Every person must perform a content-related action: guide, choose, hand off, review, build, test, connect, carry, or coordinate.
- Integrate people with cards, arrows, nodes, props, and decision points. No generic standing mascots and no floating character stickers.
- Reserve roughly {int(characters['visual_weight_ratio'][0] * 100)}-{int(characters['visual_weight_ratio'][1] * 100)}% of visual weight for people and narrative props.
- For content_preserving mode use {characters['content_preserving_vignettes'][0]}-{characters['content_preserving_vignettes'][1]} vignettes, or at least {characters['dense_page_minimum_vignettes']} on an extremely dense page.
- For cover_no_text mode use {characters['cover_dominant_humans']} dominant human plus {characters['cover_supporting_agents'][0]}-{characters['cover_supporting_agents'][1]} supporting agent characters or role scenes.
- For new_series_page mode use at least {characters['new_series_page_minimum_vignettes']} vignettes.

VISUAL SYSTEM
- Warm ivory paper {palette['paper']}.
- Main ink {palette['ink']}; muted ink {palette['muted_ink']}.
- Restrained accent orange {palette['accent_orange']}; never use it as the dominant background.
- Primary strokes {line['primary_width_px_at_1536'][0]}-{line['primary_width_px_at_1536'][1]} px at 1536 px canvas width, rounded ends, subtle {line['jitter_px_at_1536'][0]}-{line['jitter_px_at_1536'][1]} px hand jitter.
- Flat 2D, airy, friendly editorial drawing. No gradients, shadows, glossy 3D, photorealism, blue, purple, or vendor logos.
- Agent icons use one concrete work metaphor each and stay recognizable at small size.
- Human proportions, gestures, and poses must visibly match CHARACTER BOARD.

PRIORITY ORDER
{priority}

FINAL SELF-CHECK
Compare every text string and relationship against SOURCE before finalizing. Confirm the illustration still communicates the main idea when the text is mentally hidden. Remove pseudo-text and unintended labels. Keep the requested aspect ratio.
"""


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", required=True, type=Path)
    parser.add_argument("--tokens", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()

    skill_root = Path(__file__).resolve().parent.parent
    tokens_path = args.tokens or skill_root / "references" / "style-tokens.json"

    try:
        manifest = load_json(args.manifest)
        tokens = load_json(tokens_path)
        validate(manifest)
        prompt = build_prompt(manifest, tokens)
    except (KeyError, TypeError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(prompt, encoding="utf-8")
        print(args.output)
    else:
        print(prompt)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
