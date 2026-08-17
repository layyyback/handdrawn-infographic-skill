---
name: restyle-handdrawn-infographic
description: Restyle an existing infographic, slide-like image, framework diagram, comparison chart, or article cover into a warm ivory, black-and-orange hand-drawn editorial style with expressive small human characters actively explaining the ideas, while preserving exact text, hierarchy, relationships, and meaning. Use when the user asks to change visual style, avoid dry text-only layouts, keep Chinese or other source wording legible, make a text-free emotional cover, create matching AI-agent role scenes and icons, or keep a series of graphics visually consistent.
---

# Hand-drawn Infographic Restyler

Turn source graphics into a coherent editorial illustration system without losing their information. Treat legibility and information fidelity as hard constraints, not aesthetic preferences.

## Required inputs

Locate or request:

- the source image to restyle for `content_preserving`; it is optional for the other modes;
- the article thesis or complete content contract when no source image exists;
- the user's intended use: content graphic, presentation-like page, or text-free cover;
- any wording that must be preserved exactly;
- the desired output path or format when specified.

Use both canonical visual references on every rendering task:

- `assets/style-board.png` for palette, stroke, paper texture, frames, and icon language;
- `assets/character-vignettes.png` for people, poses, gestures, props, and narrative scenes.

Read `references/style-tokens.json` and `references/character-direction.md` before composing the prompt. For text-heavy images, also read `references/qa-checklist.md`.

## Choose the mode

Use exactly one mode:

1. `content_preserving`: Retain every visible word, hierarchy level, reading order, grouping, arrow, sequence, and emphasis. Change only the rendering style.
2. `cover_no_text`: Remove all text and express the article's emotional thesis through a central human figure plus orbiting AI-agent icons.
3. `new_series_page`: Create a new page that belongs to the same series. The user supplies the content contract and information structure.

In `cover_no_text`, `text_blocks`, `nodes`, and `edges` may all be empty when the article thesis alone defines the scene. In `new_series_page`, empty arrays are also valid when that relationship type does not apply.

If the user says an image is “like a PPT” but asks for an image, use `content_preserving`; do not create a slide deck.

All three modes require visual storytelling. A result that only changes fonts, borders, colors, or background texture is a failed restyle.

## Workflow

### 1. Build a content contract

Inspect the source image. Write down:

- canvas orientation and aspect ratio;
- diagram type, such as comparison, hierarchy, pipeline, cards, or radial organization;
- every text string verbatim, including punctuation, Latin letters, numbers, and capitalization;
- nodes, arrows, containers, grouping, reading order, and emphasis;
- an illustration plan mapping abstract ideas to character actions and props;
- decorative elements that may change without changing meaning.

For dense graphics, copy `references/content-manifest.example.json`, fill it in, and run:

```bash
python3 scripts/build_prompt.py \
  --manifest path/to/content-manifest.json \
  --output path/to/image-prompt.txt
```

Never silently rewrite, shorten, translate, or “improve” source text in `content_preserving` mode.

### 2. Lock the visual system

Apply these non-negotiable choices:

- warm ivory paper background;
- imperfect black marker lines with rounded ends;
- vivid orange only for emphasis, key connectors, or selected fills;
- flat 2D forms, generous whitespace, no gradients, no shadows, no glossy 3D;
- simple human figures and invented role icons drawn from familiar objects;
- character-led mini-scenes that explain the content rather than merely decorate it;
- visible hand-made variation without sacrificing alignment or readability.

Do not copy the people, objects, or composition of a reference image. Transfer only its visual language.

### 3. Build the character storyboard

Before designing icons, translate the page's meaning into visible actions. Read `references/character-direction.md` and write an `illustration_plan` with a scene, characters, action verb, prop, meaning, and region.

Apply these minimums unless the user explicitly asks for no people:

- `content_preserving`: include 2-4 small character vignettes; for an extremely dense page, include at least 1 meaningful vignette;
- `cover_no_text`: include 1 dominant human figure plus 4-8 smaller agent characters or agent-role scenes;
- `new_series_page`: include at least 2 meaningful character vignettes.

Every character must do something that expresses an idea: point, hand off, review, guide, test, build, connect, carry, choose, or coordinate. Do not add generic standing mascots.

Reserve roughly 20-35% of the page's visual weight for people, props, or narrative illustration. Integrate people into the diagram: let them hold cards, push work through a pipeline, inspect outputs, connect nodes, or stand at decision points.

### 4. Design agent icons semantically

Invent icons from the role's work rather than using vendor logos:

- product agent: clipboard, checklist, target, or speech card;
- technical lead: architecture blocks, compass, or connected nodes;
- development agent: code brackets, terminal, wrench, or gear;
- design agent: pen nib, ruler, color swatch, or frame handles;
- test agent: magnifier, check mark, bug, or shield;
- operations agent: server rack, pulse line, or deployment arrow;
- research agent: telescope, document stack, or magnifier;
- documentation agent: notebook, page, or bookmark;
- growth agent: megaphone, upward spark, or sprout.

Keep each icon recognizable at small size. Use one main metaphor per icon.

### 5. Generate or edit the image

Prefer the host's native image-generation or image-editing tool.

- In Codex, use the available image generation/edit tool and attach the source, `assets/style-board.png`, and `assets/character-vignettes.png` as separate references.
- In Claude Code, use the configured image-generation MCP, plugin, or API tool. If none is available, still produce the completed prompt and content manifest; explain that image rendering requires an image-capable tool.

Label the references explicitly in the prompt:

- `SOURCE`: supplies exact content, composition, and relationships.
- `STYLE BOARD`: supplies only palette, line character, icon language, frames, and texture.
- `CHARACTER BOARD`: supplies only people proportions, poses, gestures, props, and narrative energy.

For content pages, instruct the image model to preserve the source layout before asking for decoration. For covers, prioritize emotional clarity and a strong central silhouette.

### 6. Verify and repair

Open the generated image at full size and compare it with the content contract. Check every item in `references/qa-checklist.md`.

Run the automated visual guard when Pillow is available:

```bash
python3 scripts/style_guard.py \
  --image path/to/output.png \
  --expected-aspect 1.5
```

The guard checks broad palette and density properties; it cannot verify wording or meaning. Always perform a visual comparison.

If anything fails, make a targeted edit instead of regenerating blindly. State the exact defect, such as “restore the missing 测试 node,” “change only the second subtitle,” or “remove blue pixels and keep all geometry fixed.” Repeat until the result passes.

### 7. Deliver safely

- Save to a new file unless the user explicitly asks to overwrite.
- Preserve the requested dimensions and aspect ratio.
- Return the final image directly and mention any known text-rendering limitation.
- For a series, reuse the same style board and tokens; do not infer a new palette from each source image.

## Failure conditions

Reject or repair a result when any of these occur:

- missing, altered, garbled, or invented text;
- changed arrows, sequence, grouping, or hierarchy;
- source and style-board content blended together;
- typography, borders, and colors changed but no meaningful character scene was added;
- generic standing mascots that do not explain an idea;
- people reduced to tiny decorative stickers with no action or interaction;
- gradients, shadows, glossy 3D, photorealism, or corporate vector polish;
- orange used as a dominant background rather than an accent;
- dense decoration competing with the information;
- recognizable third-party product logos used as agent icons;
- a text-free cover that accidentally contains labels or pseudo-text.
