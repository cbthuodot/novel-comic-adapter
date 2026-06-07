#!/usr/bin/env python3
"""Create a traceable mock manga project from a novel chapter.

This helper is intentionally conservative: it does not call any external API
and does not try to create final art. It creates JSON artifacts, panel prompts,
placeholder panel PNGs, page PNGs, and a PDF so the user can review pacing and
structure before investing in real image generation.
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import textwrap
from datetime import datetime
from pathlib import Path

try:
    from PIL import Image, ImageDraw, ImageFont
except ImportError as exc:  # pragma: no cover - runtime message
    raise SystemExit("Pillow is required: pip install pillow") from exc


PAGE_W, PAGE_H = 1600, 2400
MARGIN, GUTTER = 48, 24
PANEL_W = (PAGE_W - MARGIN * 2 - GUTTER) // 2
PANEL_H = (PAGE_H - MARGIN * 2 - GUTTER) // 2


def load_font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = [
        "/System/Library/Fonts/STHeiti Medium.ttc",
        "/System/Library/Fonts/Supplemental/Songti.ttc",
        "/System/Library/Fonts/STHeiti Light.ttc",
        "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
        "/usr/share/fonts/truetype/noto/NotoSansCJK-Regular.ttc",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ]
    for path in candidates:
        if Path(path).exists():
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


FONT_TITLE = load_font(42)
FONT_SUB = load_font(30)
FONT_BODY = load_font(25)
FONT_SMALL = load_font(22)
FONT_SFX = load_font(58)


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8-sig").replace("\r\n", "\n")


def split_chapters(text: str) -> list[str]:
    marker = r"(?=^\s*(?:#{1,3}\s*)?第[一二三四五六七八九十百0-9]+章[^\n]*$)"
    chapters = [part.strip() for part in re.split(marker, text, flags=re.MULTILINE) if part.strip()]
    return chapters or [text.strip()]


def paragraphs(chapter: str) -> list[str]:
    lines = []
    for line in chapter.splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        lines.append(line)
    return lines


def short_title(text: str, index: int) -> str:
    text = re.sub(r"[“”\"'，。！？：；、\s]+", "", text)
    return (text[:8] or f"Panel {index}")


def wrap_text(text: str, width: int) -> list[str]:
    out: list[str] = []
    for raw in text.split("\n"):
        raw = raw.strip()
        if raw:
            out.extend(textwrap.wrap(raw, width=width, break_long_words=True, replace_whitespace=False))
    return out


def write_json(path: Path, data: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def draw_wrapped(draw: ImageDraw.ImageDraw, xy: tuple[int, int], text: str, font, max_chars: int, fill=(25, 25, 25)) -> None:
    x, y = xy
    for line in wrap_text(text, max_chars):
        draw.text((x, y), line, font=font, fill=fill)
        y += font.size + 8


def bubble(draw: ImageDraw.ImageDraw, box: tuple[int, int, int, int], text: str) -> None:
    draw.rounded_rectangle(box, radius=18, fill=(255, 255, 255), outline=(20, 20, 20), width=3)
    draw_wrapped(draw, (box[0] + 18, box[1] + 14), text, FONT_BODY, 20)


def silhouette(draw: ImageDraw.ImageDraw, cx: int, cy: int, shade=(30, 30, 30), scale=1.0) -> None:
    r = int(36 * scale)
    body_w = int(70 * scale)
    body_h = int(140 * scale)
    draw.ellipse((cx - r, cy - body_h - 2 * r, cx + r, cy - body_h), fill=shade)
    draw.rounded_rectangle((cx - body_w // 2, cy - body_h, cx + body_w // 2, cy), radius=22, fill=shade)
    draw.line((cx - body_w // 2, cy - 88, cx - 110, cy - 50), fill=shade, width=max(8, int(14 * scale)))
    draw.line((cx + body_w // 2, cy - 88, cx + 110, cy - 50), fill=shade, width=max(8, int(14 * scale)))


def scene_color(index: int) -> tuple[int, int, int]:
    palette = [
        (236, 232, 220),
        (230, 235, 229),
        (235, 221, 180),
        (226, 226, 232),
    ]
    return palette[index % len(palette)]


def draw_panel(panel: dict, path: Path) -> None:
    img = Image.new("RGB", (PANEL_W, PANEL_H), scene_color(panel["panel_number"] + panel["page_number"]))
    draw = ImageDraw.Draw(img)
    draw.rectangle((0, 0, PANEL_W - 1, PANEL_H - 1), outline=(15, 15, 15), width=8)
    draw.rectangle((0, 0, PANEL_W, 112), fill=(255, 255, 255))
    draw.text((24, 18), panel["panel_title"], font=FONT_TITLE, fill=(20, 20, 20))
    draw.text((24, 70), panel["camera_shot"], font=FONT_SMALL, fill=(85, 85, 85))

    if panel["scene_id"].endswith("sand") or "沙" in panel["action"]:
        for y in range(400, PANEL_H, 160):
            draw.arc((-120, y - 100, PANEL_W + 120, y + 150), 190, 350, fill=(178, 145, 85), width=5)
    else:
        draw.rectangle((90, 180, PANEL_W - 90, 780), outline=(90, 82, 68), width=6)

    count = len(panel.get("characters", [])) or 1
    xs = [PANEL_W // 2] if count == 1 else [210, PANEL_W - 230, PANEL_W // 2]
    for i, _char in enumerate(panel.get("characters", ["char_unknown"])[:3]):
        silhouette(draw, xs[i], 850, shade=(25 + i * 35, 25 + i * 35, 25 + i * 35))

    if panel.get("dialogue"):
        bubble(draw, (58, 145, PANEL_W - 58, 285), panel["dialogue"])
    if panel.get("sfx"):
        draw.text((PANEL_W - 235, 170), panel["sfx"], font=FONT_SFX, fill=(20, 20, 20))

    cap_top = PANEL_H - 250
    draw.rounded_rectangle((28, cap_top, PANEL_W - 28, PANEL_H - 28), radius=16, fill=(255, 255, 255), outline=(20, 20, 20), width=3)
    draw_wrapped(draw, (52, cap_top + 26), panel["action"], FONT_BODY, 24)
    img.save(path)


def infer_panels(chapter: str, target_pages: int) -> list[dict]:
    paras = paragraphs(chapter)
    needed = target_pages * 4
    if len(paras) < needed:
        chunks = paras + ["故事节奏留白，用于表现人物反应和场景气氛。"] * (needed - len(paras))
    else:
        step = len(paras) / needed
        chunks = [paras[int(i * step)] for i in range(needed)]

    panels = []
    for i, text in enumerate(chunks[:needed], start=1):
        page = (i - 1) // 4 + 1
        panel_no = (i - 1) % 4 + 1
        dialogue_match = re.search(r"“([^”]{1,36})”", text)
        dialogue = dialogue_match.group(1) if dialogue_match else None
        scene_id = "scene_yellow_sand" if any(word in text for word in ["黄沙", "沙丘", "禁地", "石碑"]) else "scene_general"
        panels.append(
            {
                "page_number": page,
                "panel_number": panel_no,
                "panel_title": short_title(text, i),
                "scene_id": scene_id,
                "characters": ["char_protagonist"] if not dialogue else ["char_protagonist", "char_speaker"],
                "camera_shot": ["wide shot", "medium shot", "close-up", "action insert"][panel_no - 1],
                "action": text[:150],
                "dialogue": dialogue,
                "sfx": "砰" if any(word in text for word in ["砰", "炸", "踹", "风刃"]) else None,
                "required_assets": ["asset_protagonist_base", scene_id],
            }
        )
    return panels


def build_project(input_path: Path, output_dir: Path, project_name: str, chapter_number: int, target_pages: int) -> Path:
    text = read_text(input_path)
    chapters = split_chapters(text)
    chapter = chapters[chapter_number - 1] if 0 <= chapter_number - 1 < len(chapters) else chapters[0]
    project = output_dir / project_name
    chapter_dir = project / "chapters" / f"chapter_{chapter_number:03d}"
    if project.exists():
        shutil.rmtree(project)
    for sub in ["source", "bibles", "assets", f"chapters/chapter_{chapter_number:03d}/panels", f"chapters/chapter_{chapter_number:03d}/pages", f"exports/chapter_{chapter_number:03d}_pages"]:
        (project / sub).mkdir(parents=True, exist_ok=True)

    now = datetime.now().isoformat(timespec="seconds")
    (project / "source" / "novel.md").write_text(text, encoding="utf-8")
    write_json(project / "source" / "chapter_index.json", [{"chapter_number": i + 1, "title": c.splitlines()[0].lstrip("# "), "char_count": len(c)} for i, c in enumerate(chapters)])

    write_json(project / "bibles" / "story_bible.json", {"source": str(input_path), "chapter_scope": chapter_number, "summary": "Mock story bible generated for visual pacing review.", "created_at": now})
    write_json(project / "bibles" / "character_bible.json", {"characters": [{"id": "char_protagonist", "name": "主角", "role": "chapter protagonist"}, {"id": "char_speaker", "name": "对话角色", "role": "supporting speaker"}]})
    write_json(project / "bibles" / "scene_bible.json", {"scenes": [{"id": "scene_general", "name": "主要场景"}, {"id": "scene_yellow_sand", "name": "黄沙/禁地场景"}]})
    write_json(project / "bibles" / "style_bible.json", {"style_id": "mock_bw_manga", "look": "black and white storyboard mock, placeholder silhouettes"})
    write_json(project / "bibles" / "timeline.json", paragraphs(chapter)[:12])

    panels = infer_panels(chapter, target_pages)
    pages = []
    for page_no in range(1, target_pages + 1):
        pages.append({"chapter_number": chapter_number, "page_number": page_no, "page_goal": f"Cover chapter beats {page_no}", "pacing": "medium", "layout_type": "2x2", "panels": [p for p in panels if p["page_number"] == page_no]})
    write_json(chapter_dir / "chapter_summary.json", {"chapter_number": chapter_number, "source_excerpt_char_count": len(chapter), "summary": "Mock chapter summary for review."})
    write_json(chapter_dir / "manga_script.json", {"chapter_number": chapter_number, "target_pages": target_pages, "pages": pages})
    write_json(chapter_dir / "asset_plan.json", {"required": [{"id": "asset_protagonist_base", "type": "character"}, {"id": "scene_general", "type": "scene"}, {"id": "scene_yellow_sand", "type": "scene"}]})

    prompts = []
    for panel in panels:
        prompt = f"Black and white manga storyboard panel. Scene: {panel['scene_id']}. Characters: {', '.join(panel['characters'])}. Action: {panel['action']}. Camera: {panel['camera_shot']}."
        prompts.append({"page_number": panel["page_number"], "panel_number": panel["panel_number"], "prompt": prompt, "negative_prompt": "gore, explicit injury, unreadable text, inconsistent character design", "reference_assets": panel["required_assets"]})
    write_json(chapter_dir / "panel_prompts.json", {"chapter_number": chapter_number, "backend": "mock", "panels": prompts})

    assets = []
    for panel in panels:
        name = f"page_{panel['page_number']:03d}_panel_{panel['panel_number']:03d}"
        png = chapter_dir / "panels" / f"{name}.png"
        draw_panel(panel, png)
        meta = next(p for p in prompts if p["page_number"] == panel["page_number"] and p["panel_number"] == panel["panel_number"])
        meta = {**meta, "backend": "mock_pillow", "created_at": now, "output_path": str(png.relative_to(project))}
        write_json(chapter_dir / "panels" / f"{name}.json", meta)
        assets.append({"id": f"asset_{name}", "type": "panel", "file_path": str(png.relative_to(project)), "prompt": meta["prompt"]})
    write_json(project / "assets" / "asset_index.json", {"assets": assets})

    for page_no in range(1, target_pages + 1):
        page = Image.new("RGB", (PAGE_W, PAGE_H), (250, 250, 246))
        draw = ImageDraw.Draw(page)
        draw.rectangle((0, 0, PAGE_W - 1, PAGE_H - 1), outline=(15, 15, 15), width=10)
        draw.text((MARGIN, 12), f"Chapter {chapter_number} / Page {page_no}", font=FONT_SUB, fill=(35, 35, 35))
        coords = [(MARGIN, MARGIN + 34), (MARGIN + PANEL_W + GUTTER, MARGIN + 34), (MARGIN, MARGIN + 34 + PANEL_H + GUTTER), (MARGIN + PANEL_W + GUTTER, MARGIN + 34 + PANEL_H + GUTTER)]
        for idx, panel in enumerate([p for p in panels if p["page_number"] == page_no]):
            page.paste(Image.open(chapter_dir / "panels" / f"page_{page_no:03d}_panel_{panel['panel_number']:03d}.png"), coords[idx])
        page_path = chapter_dir / "pages" / f"page_{page_no:03d}.png"
        page.save(page_path)
        shutil.copy2(page_path, project / "exports" / f"chapter_{chapter_number:03d}_pages" / page_path.name)

    export_pages = [Image.open(p).convert("RGB") for p in sorted((chapter_dir / "pages").glob("page_*.png"))]
    if export_pages:
        export_pages[0].save(project / "exports" / f"chapter_{chapter_number:03d}.pdf", save_all=True, append_images=export_pages[1:])

    (chapter_dir / "review_notes.md").write_text(
        "# Review Notes\n\n- Mock storyboard output only; review pacing, panel boundaries, captions, and prompt traceability.\n- Replace panels with a real renderer only after the script and prompts look right.\n",
        encoding="utf-8",
    )
    return project


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate a mock novel-comic-adapter chapter project.")
    parser.add_argument("--input", required=True, type=Path, help="Input .txt or .md novel file")
    parser.add_argument("--output-dir", default=Path("projects"), type=Path, help="Directory that will contain the project folder")
    parser.add_argument("--project", default="mock-comic-demo", help="Project folder name")
    parser.add_argument("--chapter", default=1, type=int, help="Chapter number to convert")
    parser.add_argument("--target-pages", default=4, type=int, choices=range(1, 13), metavar="1-12")
    args = parser.parse_args()
    project = build_project(args.input, args.output_dir, args.project, args.chapter, args.target_pages)
    print(project)


if __name__ == "__main__":
    main()
