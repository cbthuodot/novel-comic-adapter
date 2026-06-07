# Novel Comic Adapter

小说漫画改编技能：把小说章节整理成可追踪、可复查、可继续扩展的漫画制作资产。

中文说明请看 [README.zh-CN.md](README.zh-CN.md)。

This repository contains a ChatGPT/Codex skill for turning novel chapters into structured comic or manga production assets: story bibles, character bibles, scene bibles, asset plans, storyboard scripts, panel prompts, mock panels, composed pages, and export folders.

## What It Does

- Reads `.txt`, `.md`, or `.docx`-style novel source material conceptually through an agent workflow.
- Plans a chapter-by-chapter comic pipeline instead of a one-shot image prompt.
- Requires character and scene reference assets before finished color comic rendering.
- Includes a local mock preview script that creates placeholder panels and pages without paid APIs.
- Keeps prompts, metadata, page plans, panels, pages, and exports as file-backed artifacts for review and reruns.

The mock output is only for storyboard structure, pacing, and prompt review. It is not final production art.

## Repository Layout

```txt
novel-comic-adapter/
├── README.md
├── LICENSE
├── NOTICE
├── requirements.txt
└── novel-comic-adapter/
    ├── SKILL.md
    ├── agents/openai.yaml
    ├── assets/icon.svg
    ├── references/system-design-v1.md
    └── scripts/mock_chapter_to_manga.py
```

Install or import the inner `novel-comic-adapter/` folder as the skill.

## Install

### Recommended: Download The Skill Zip

Open the [latest release](https://github.com/cbthuodot/novel-comic-adapter/releases/latest), download `novel-comic-adapter-skill.zip` from **Assets**, then import that zip into ChatGPT Skills or unzip it into your Codex skills directory.

For Codex:

```bash
unzip novel-comic-adapter-skill.zip
cp -R novel-comic-adapter ~/.codex/skills/
```

### From Source

You can also clone this repository and copy the inner skill folder:

```bash
git clone https://github.com/cbthuodot/novel-comic-adapter.git
cp -R novel-comic-adapter/novel-comic-adapter ~/.codex/skills/
```

For ChatGPT Skills, import or upload the release zip, the inner `novel-comic-adapter/` folder, or a zip made from that folder in the Skills interface available to your account.

## Quick Mock Preview

The preview script does not call external APIs. It creates JSON artifacts, placeholder panel PNGs, page PNGs, and a PDF for structure review.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

python novel-comic-adapter/scripts/mock_chapter_to_manga.py \
  --input path/to/novel.md \
  --output-dir projects \
  --project demo \
  --chapter 1 \
  --target-pages 4
```

Review the generated `projects/demo/` folder before connecting a real image renderer.

## License And Attribution

This project is released under CC BY 4.0.

You may copy, share, modify, remix, and build derivative works from it, including commercial work, as long as you give attribution to the original source.

Suggested attribution:

```txt
Based on Novel Comic Adapter by cbthuodot:
https://github.com/cbthuodot/novel-comic-adapter
Licensed under CC BY 4.0. Modified from the original.
```

If you redistribute a modified version, keep a source link and state that changes were made.
