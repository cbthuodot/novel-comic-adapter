---
name: novel-comic-adapter
description: Use when converting, prototyping, designing, implementing, extending, or debugging a workflow that turns novel, story, chapter, txt, md, or docx source documents into manga/comic production assets or finished color manhua pages. Use for story bibles, character bibles, scene bibles, mandatory character reference sheets, multi-angle character assets, asset plans, storyboard scripts, panel prompts, mock panels, final rendered panels, composed pages, PDFs, and exports.
---

# Novel Comic Adapter

## Overview

Build a local, resumable novel-to-comic adaptation pipeline. Favor traceable artifacts, mockable backends, and chapter-by-chapter expansion over a one-shot black box. Read `references/system-design-v1.md` for the full Chinese design, schemas, commands, layout, and artifact paths.

## Operating Rules

- Keep every step resumable and file-backed.
- Start with mock LLM and mock image rendering only for workflow validation, pacing review, or prompt review.
- Do not present mock output as finished manga, final color manhua, or production art.
- For any request for finished manga, color manga/manhua, polished pages, production pages, or character-consistent rendering, generate and register reference assets before panel rendering.
- Put image backends behind a common renderer interface.
- Structure assets with metadata; never use a loose pile of reference images.
- Expand assets by chapter need, not by generating every possible character/pose/outfit upfront.
- Use small Python modules, Pydantic schemas, Typer commands, and tests.
- Never hardcode secrets.

If the user only asks for the skill, create the skill folder and put the detailed design in `references/system-design-v1.md`; do not implement the full CLI unless requested.

## Quick Mock Preview

Use this only when the user asks to "try it", "see the effect", review pacing, or validate structure before a real renderer exists. It is not the correct path for 成品彩漫 / finished color manga. If the user asks for finished pages, first follow the Finished Color Manga Workflow below.

If the user provides a novel chapter and wants a quick structure preview, use `scripts/mock_chapter_to_manga.py`. It creates the standard project workspace, JSON artifacts, panel prompts, placeholder panels, page PNGs, and a PDF without external APIs:

```bash
python scripts/mock_chapter_to_manga.py --input novel.md --output-dir projects --project demo --chapter 1 --target-pages 4
```

After running it, verify JSON parsing, panel/page counts, image sizes, and the exported PDF. Explain that the output is a storyboard mock for structure and prompt review, not final art.


## Finished Color Manga Workflow

When the user asks for 成品漫画, 成品彩漫, polished color pages, publishable pages, or character-consistent manga, do not skip the asset stage. Run or implement the production pipeline in this order:

1. `ingest` the source and split chapters.
2. `build-bibles` for story, character, scene, style, and timeline.
3. `plan-assets` for the target chapter. The asset plan must include every on-page named character, every recurring outfit, key scenes, and key props.
4. `generate-character-refs` before panel rendering. For each primary on-page character, create at least: front bust, 45-degree bust, side bust, full body, neutral expression, angry/tension expression, surprised expression, and one outfit sheet for the current chapter. For secondary characters, create at least front bust, 45-degree bust, and full body.
5. `generate-scene-refs` for first-use or recurring locations, including establishing shot and medium shot.
6. Register all generated references in `assets/asset_index.json` with character_id, outfit_id, pose, camera_angle, expression, style_id, chapter_range, prompt, backend, and file_path.
7. `chapter-to-script`, then `build-panel-prompts`; every panel prompt must list the character and scene reference assets it relies on.
8. `render-panels` using the real image backend and the reference assets.
9. `compose-pages`, letter text, export page PNGs and PDF, then verify page count, image sizes, text readability, and asset metadata.

If any required reference asset is missing, stop before panel rendering and create the missing reference asset or explicitly tell the user that the result will not be character-consistent.

## MVP Workflow

Use Python 3.11+, Pydantic, Typer, Pillow for mock images, and markdown prompts under `src/novel_comic_adapter/prompts/`.

Implement in this order: project scaffold, models, novel reader, project I/O, mock LLM, prompt loader, bible generation, asset index, asset planning, mock renderer, chapter script conversion, panel prompt generation, panel rendering, page composition, CLI, examples, tests, README, AGENTS.md, then demo verification.

## CLI Contract

Use `novel-comic` as the command name. Support `ingest`, `build-bibles`, `plan-assets`, `generate-assets`, `generate-character-refs`, `generate-scene-refs`, `chapter-to-script`, `build-panel-prompts`, `render-panels`, `compose-pages`, `run-chapter`, and `run-finished-chapter`. `run-chapter` must run the mock/storyboard pipeline in order from asset planning through page composition. `run-finished-chapter` must run the finished color pipeline and must not render panels until required character and scene reference assets exist.

## Prompt Rules

Keep prompts separate from code. Bible prompts must output JSON only, use `null` or empty arrays for unknowns, keep stable lowercase snake-case IDs, and distinguish facts from visual inference. Manga prompts must compress prose, visualize inner monologue, avoid repeated shots, and keep each panel focused on one beat. Panel prompts must include style, scene, characters, outfits, expression, action, camera, composition, mood, reference assets, and negative prompt.

## Renderer Rules

Define a shared renderer interface with `RenderRequest` and `RenderResult`. Mock rendering is mandatory: create a white placeholder PNG, include page/panel IDs and prompt summary, save adjacent metadata JSON, and work without API keys. Real renderers may be stubs initially, but must be optional.

## Page Composition

Default to vertical 1600 x 2400 px pages, mostly 4 to 6 panels, 24 px gutters, and simple white dialogue/narration boxes. Support 1 through 6 panel layouts and preserve panel metadata.

## Acceptance Commands

Verify the MVP with:

```bash
pip install -e ".[dev]"
pytest
novel-comic run-chapter --project demo --chapter 1 --target-pages 4 --backend mock
```

The demo is acceptable only when it runs without paid APIs and produces bibles, an asset plan, manga script, panel prompts, placeholder panels, page PNGs, and export folders. It must be labeled as a storyboard/mock preview. A finished color manga demo is acceptable only when it also produces character reference sheets, scene reference sheets, populated asset metadata, final rendered panels, page PNGs, and a PDF.

## Non-Goals For MVP

Do not train models, generate an entire long novel, build a GUI, require a commercial image API, write the pipeline as one giant function, or skip disk artifacts and schema validation.
