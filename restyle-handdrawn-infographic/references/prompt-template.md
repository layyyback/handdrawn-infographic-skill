# Image-edit prompt contract

Use this structure when a manifest is unnecessary or when adapting the generated prompt manually.

```text
TASK
Restyle SOURCE into the visual language of STYLE BOARD. Return one finished raster image.

REFERENCE ROLES
- SOURCE controls all wording, hierarchy, spatial relationships, arrows, grouping, and reading order.
- STYLE BOARD controls only palette, line quality, paper texture, icon language, and emotional tone.
- Do not import people, objects, labels, or composition from STYLE BOARD into SOURCE unless explicitly requested.

CONTENT CONTRACT
Mode: [content_preserving | cover_no_text | new_series_page]
Canvas: [width × height or aspect]
Diagram type: [comparison | hierarchy | pipeline | cards | radial | cover]
Exact text: [paste every string verbatim, or write NONE]
Nodes and relationships: [list all nodes, arrows, containers, and order]

VISUAL SYSTEM
Warm ivory #F8F3EC paper. Imperfect black #1C1A19 marker strokes with rounded ends. Vivid orange #F45A16 is a restrained accent. Flat 2D, airy, editorial, friendly, and handmade. No gradients, shadows, glossy 3D, photorealism, blue, purple, or vendor logos.

PRIORITY ORDER
1. Exact wording and legibility.
2. Correct information structure and reading order.
3. Match the hand-drawn visual system.
4. Decorative polish.

OUTPUT CHECK
Before finalizing, compare every text string and relationship against SOURCE. Remove pseudo-text and unintended labels. Keep the requested aspect ratio.
```

For targeted repair, name one defect and freeze everything else:

```text
Edit only this defect: [precise defect]. Keep all other pixels, text, spacing, colors, and geometry unchanged.
```
