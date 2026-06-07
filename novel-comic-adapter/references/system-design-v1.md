# 小说转漫画系统设计文档 v1

## 1. 项目目标

本项目要实现一个本地运行的“小说文档生成漫画”工作流系统。

系统输入为小说文本文件，例如 `.txt`、`.md`、`.docx`。系统输出为漫画项目文件夹，包括角色设定、场景设定、分镜脚本、提示词、参考图索引、单格图像、漫画页面和最终导出的 PDF/图片集。

第一版不要追求一次性自动生成完整长篇漫画，而是先实现稳定的 MVP：

1. 读取小说前几章。
2. 抽取角色、场景、时间线、关系。
3. 生成角色圣经、场景圣经、风格圣经。
4. 为主要角色生成基础视觉资产需求表。
5. 将指定章节拆解成漫画页和漫画格。
6. 为每一格生成结构化脚本和图像提示词。
7. 根据资产库引用生成单格图片。
8. 将单格图片排版成漫画页面。
9. 输出完整项目目录，方便人工检查、重跑和迭代。

系统应优先保证“可控、可追踪、可重复生成”，不要做成一次性黑盒。

## 2. 重要原则

### 2.1 ChatGPT / LLM 负责理解和导演

LLM 主要负责：

* 阅读小说。
* 提取人物、场景、关系、世界观。
* 改写小说为漫画脚本。
* 设计分镜节奏。
* 生成图像提示词。
* 维护角色和场景一致性规则。
* 判断每一格需要调用哪些资产。

### 2.2 图像模型负责出图

图像模型或图像服务负责：

* 根据角色参考图生成新角度。
* 根据分镜提示词生成单格图。
* 根据姿势、线稿、深度图等控制信息稳定构图。
* 根据风格圣经统一画风。

图像后端第一版可以设计成可插拔：

* Mock 后端：不真实出图，只生成 prompt 和占位图。
* OpenAI Images 后端。
* ComfyUI 后端。
* Stable Diffusion WebUI 后端。
* StoryDiffusion 后端。
* 自定义 HTTP 图像服务后端。

MVP 先实现 Mock 后端和一种真实后端接口占位，保证系统架构跑通。

### 2.3 资产库必须结构化

不能只是把图片扔进文件夹。每张人物图、场景图、道具图都要有 metadata，例如角色 ID、服装、年龄阶段、表情、角度、姿势、风格、章节范围等。

后续生成漫画时，不是简单复制旧图，而是“检索参考图 + 控制生成新图”。

### 2.4 先做按章节扩展，不要一次性生成所有资产

系统不要一开始就给所有角色生成全部角度、全部服装、全部时期。正确方式是：

1. 先建立角色设定。
2. 根据第一个要漫画化的章节，判断需要哪些角色、服装、场景。
3. 只生成本章需要的关键资产。
4. 后续章节逐步扩充资产库。

这样可以避免资产爆炸。

## 3. 推荐技术栈

### 3.1 语言和运行环境

使用 Python 3.11+。

主要原因：

* 适合处理文本、JSON、图片和文件系统。
* 方便对接图像生成服务。
* 方便用 Pillow / reportlab / playwright 做漫画页面排版。
* 方便做 CLI。

### 3.2 推荐依赖

基础依赖：

```txt
pydantic
typer
rich
python-dotenv
python-docx
pillow
jinja2
jsonschema
pyyaml
requests
```

可选依赖：

```txt
openai
pymupdf
reportlab
playwright
sentence-transformers
chromadb
```

第一版尽量减少复杂依赖。向量库、LoRA 训练、复杂 ControlNet 工作流可以放到 v2。

## 4. 项目目录结构

Codex 应创建如下目录结构：

```txt
novel-comic-adapter/
├── AGENTS.md
├── README.md
├── pyproject.toml
├── .env.example
├── configs/
│   ├── default.yaml
│   ├── style_presets.yaml
│   └── render_backends.yaml
├── src/
│   └── novel_comic_adapter/
│       ├── __init__.py
│       ├── cli.py
│       ├── config.py
│       ├── models.py
│       ├── io/
│       │   ├── novel_reader.py
│       │   └── project_io.py
│       ├── llm/
│       │   ├── base.py
│       │   ├── openai_client.py
│       │   └── mock_client.py
│       ├── pipeline/
│       │   ├── ingest.py
│       │   ├── build_bibles.py
│       │   ├── plan_assets.py
│       │   ├── chapter_to_script.py
│       │   ├── panel_prompting.py
│       │   ├── render_panels.py
│       │   └── compose_pages.py
│       ├── assets/
│       │   ├── asset_index.py
│       │   └── retrieval.py
│       ├── renderers/
│       │   ├── base.py
│       │   ├── mock_renderer.py
│       │   ├── openai_image_renderer.py
│       │   └── comfyui_renderer.py
│       ├── compose/
│       │   ├── page_layout.py
│       │   └── lettering.py
│       └── prompts/
│           ├── extract_story_bible.md
│           ├── extract_character_bible.md
│           ├── extract_scene_bible.md
│           ├── chapter_to_manga_script.md
│           ├── panel_prompt.md
│           └── style_bible.md
├── tests/
│   ├── test_models.py
│   ├── test_novel_reader.py
│   ├── test_asset_index.py
│   └── test_pipeline_smoke.py
├── examples/
│   ├── sample_novel.md
│   └── sample_project/
└── .opencode/
    └── skills/
        └── novel-comic-adapter/
            └── SKILL.md
```

## 5. 生成后的项目工作区结构

当用户运行系统处理一本小说时，系统应创建如下工作区：

```txt
projects/
└── my_novel/
    ├── source/
    │   └── novel.md
    ├── bibles/
    │   ├── story_bible.json
    │   ├── character_bible.json
    │   ├── scene_bible.json
    │   ├── style_bible.json
    │   └── timeline.json
    ├── assets/
    │   ├── asset_index.json
    │   ├── characters/
    │   │   └── char_linmo/
    │   │       ├── refs/
    │   │       ├── generated/
    │   │       └── metadata.json
    │   ├── scenes/
    │   └── props/
    ├── chapters/
    │   └── chapter_001/
    │       ├── chapter_summary.json
    │       ├── manga_script.json
    │       ├── panel_prompts.json
    │       ├── panels/
    │       ├── pages/
    │       └── review_notes.md
    └── exports/
        ├── chapter_001.pdf
        └── chapter_001_pages/
```

## 6. 核心数据结构

所有核心数据结构应放在 `src/novel_comic_adapter/models.py`，使用 Pydantic 定义。

### 6.1 Character

```python
class Character(BaseModel):
    id: str
    name: str
    aliases: list[str] = []
    role: str | None = None
    age: str | None = None
    gender: str | None = None
    body_type: str | None = None
    face_features: str | None = None
    hair: str | None = None
    eyes: str | None = None
    personality: list[str] = []
    visual_keywords: list[str] = []
    default_outfit_id: str | None = None
    relationships: list[dict] = []
    chapter_ranges: list[str] = []
    notes: str | None = None
```

### 6.2 Outfit

```python
class Outfit(BaseModel):
    id: str
    character_id: str
    name: str
    description: str
    era_or_stage: str | None = None
    color_palette: list[str] = []
    chapter_ranges: list[str] = []
    visual_keywords: list[str] = []
```

### 6.3 Scene

```python
class Scene(BaseModel):
    id: str
    name: str
    location_type: str
    description: str
    era: str | None = None
    mood: str | None = None
    key_props: list[str] = []
    recurring: bool = False
    visual_keywords: list[str] = []
```

### 6.4 Asset

```python
class Asset(BaseModel):
    id: str
    type: Literal["character", "scene", "prop", "style", "panel"]
    file_path: str
    character_id: str | None = None
    scene_id: str | None = None
    outfit_id: str | None = None
    age_stage: str | None = None
    expression: str | None = None
    pose: str | None = None
    camera_angle: str | None = None
    shot_type: str | None = None
    style_id: str | None = None
    chapter_range: str | None = None
    prompt: str | None = None
    negative_prompt: str | None = None
    notes: str | None = None
```

### 6.5 MangaPanel

```python
class MangaPanel(BaseModel):
    page_number: int
    panel_number: int
    scene_id: str | None = None
    time_of_day: str | None = None
    weather: str | None = None
    characters: list[str] = []
    action: str
    emotion: str | None = None
    camera_shot: str | None = None
    camera_angle: str | None = None
    composition: str | None = None
    dialogue: list[dict] = []
    narration: str | None = None
    sfx: list[str] = []
    required_assets: list[str] = []
    image_prompt: str | None = None
    negative_prompt: str | None = None
```

### 6.6 MangaPage

```python
class MangaPage(BaseModel):
    chapter_number: int
    page_number: int
    page_goal: str
    pacing: Literal["slow", "medium", "fast", "climax"]
    mood: str | None = None
    layout_type: str | None = None
    panels: list[MangaPanel]
```

## 7. Pipeline 设计

### 7.1 ingest

命令：

```bash
novel-comic ingest --input path/to/novel.docx --project my_novel
```

功能：

1. 读取 `.txt`、`.md`、`.docx`。
2. 统一转成 markdown。
3. 拆分章节。
4. 保存到 `projects/my_novel/source/novel.md`。
5. 保存章节索引 `projects/my_novel/source/chapter_index.json`。

### 7.2 build-bibles

命令：

```bash
novel-comic build-bibles --project my_novel --chapters 1-3
```

功能：

1. 读取前几章。
2. 调用 LLM 生成：

   * `story_bible.json`
   * `character_bible.json`
   * `scene_bible.json`
   * `style_bible.json`
   * `timeline.json`
3. 对 JSON 做 schema 校验。
4. 若 LLM 输出不合法，自动要求 LLM 修复 JSON。

注意：第一版必须支持 mock LLM，以便不调用真实 API 也能跑测试。

### 7.3 plan-assets

命令：

```bash
novel-comic plan-assets --project my_novel --chapters 1
```

功能：

1. 读取目标章节。
2. 判断本章会出现哪些角色、服装、场景、关键道具。
3. 输出资产需求文件：

```txt
projects/my_novel/chapters/chapter_001/asset_plan.json
```

资产需求分级：

* required：本章必须有。
* recommended：建议生成。
* optional：后续可补。

角色基础资产建议：

* 正面半身。
* 45 度半身。
* 侧面半身。
* 全身。
* 平静表情。
* 愤怒表情。
* 悲伤表情。
* 惊讶表情。

场景基础资产建议：

* 远景 establishing shot。
* 中景。
* 夜晚/白天变体，如剧情需要。
* 关键道具特写，如剧情需要。

### 7.4 generate-assets

命令：

```bash
novel-comic generate-assets --project my_novel --chapter 1 --backend mock
```

功能：

1. 读取 `asset_plan.json`。
2. 为每个资产生成 prompt。
3. 调用 renderer 生成图片。
4. 写入 `assets/`。
5. 更新 `asset_index.json`。

第一版如果 backend 为 `mock`，生成带文字的占位 PNG，方便测试后续排版。

### 7.5 chapter-to-script

命令：

```bash
novel-comic chapter-to-script --project my_novel --chapter 1 --target-pages 8
```

功能：

1. 读取指定章节正文。
2. 读取 story/character/scene/style bible。
3. 将小说章节改写成漫画页脚本。
4. 每页包含页目标、节奏、情绪、布局类型。
5. 每格包含场景、角色、动作、镜头、对白、旁白、拟声词。
6. 输出：

```txt
projects/my_novel/chapters/chapter_001/manga_script.json
```

漫画改写规则：

* 不要逐字搬运小说。
* 内心独白要视觉化。
* 长对白要压缩。
* 每格只能表达一个主要动作或情绪。
* 每页要有明确节奏。
* 高潮点优先使用大格。
* 新场景第一次出现要有 establishing shot。
* 对话场景要避免连续同构图。

### 7.6 build-panel-prompts

命令：

```bash
novel-comic build-panel-prompts --project my_novel --chapter 1
```

功能：

1. 读取 `manga_script.json`。
2. 根据每格需要的角色和场景，从 `asset_index.json` 检索参考资产。
3. 生成每格最终图像 prompt。
4. 输出：

```txt
projects/my_novel/chapters/chapter_001/panel_prompts.json
```

Prompt 必须包含：

* 画风。
* 场景。
* 角色。
* 服装。
* 表情。
* 动作。
* 镜头。
* 构图。
* 氛围。
* 黑白/彩色要求。
* 参考资产列表。
* negative prompt。

### 7.7 render-panels

命令：

```bash
novel-comic render-panels --project my_novel --chapter 1 --backend mock
```

功能：

1. 读取 `panel_prompts.json`。
2. 调用图像后端生成每格图片。
3. 保存到：

```txt
projects/my_novel/chapters/chapter_001/panels/
```

文件命名：

```txt
page_001_panel_001.png
page_001_panel_002.png
```

渲染时必须保存 metadata：

```txt
page_001_panel_001.json
```

metadata 内容包括 prompt、negative prompt、参考资产、seed、backend、生成时间。

### 7.8 compose-pages

命令：

```bash
novel-comic compose-pages --project my_novel --chapter 1
```

功能：

1. 读取每页 panel 图片。
2. 根据 `manga_script.json` 里的 layout_type 排版。
3. 添加对白框、旁白框、拟声词。
4. 输出漫画页面 PNG。
5. 可选导出 PDF。

页面尺寸第一版默认：

* 竖版页面。
* 1600 x 2400 px。
* 黑白漫画风格。
* 4 到 6 格为主。
* 格子之间留白 24 px。

## 8. CLI 命令总览

Codex 应使用 Typer 实现 CLI，命令名为 `novel-comic`。

```bash
novel-comic ingest --input examples/sample_novel.md --project demo
novel-comic build-bibles --project demo --chapters 1-3
novel-comic plan-assets --project demo --chapters 1
novel-comic generate-assets --project demo --chapter 1 --backend mock
novel-comic chapter-to-script --project demo --chapter 1 --target-pages 8
novel-comic build-panel-prompts --project demo --chapter 1
novel-comic render-panels --project demo --chapter 1 --backend mock
novel-comic compose-pages --project demo --chapter 1
novel-comic run-chapter --project demo --chapter 1 --target-pages 8 --backend mock
```

`run-chapter` 是一键流水线，顺序执行：

1. plan-assets
2. generate-assets
3. chapter-to-script
4. build-panel-prompts
5. render-panels
6. compose-pages

## 9. LLM 提示词设计

所有提示词放在 `src/novel_comic_adapter/prompts/`。

### 9.1 extract_character_bible.md

目标：从小说中抽取角色设定。

要求：

* 只输出 JSON。
* 不要输出 markdown。
* 不确定的字段使用 null 或空数组。
* 每个角色必须有稳定的 `id`。
* 角色 ID 使用英文小写蛇形命名，例如 `char_lin_mo`。
* 区分“事实设定”和“视觉推断”。
* 不要擅自创造小说没有暗示的重要设定。

### 9.2 chapter_to_manga_script.md

目标：把小说章节改写成漫画脚本。

要求：

* 保留核心剧情。
* 压缩重复描述。
* 把心理活动转化为可视化动作、表情或构图。
* 每页有明确情绪目标。
* 每格只描述一个主要画面。
* 输出符合 `MangaPage` schema 的 JSON。
* 对白要简短，适合放进气泡。
* 给出镜头建议，例如 close-up、medium shot、wide shot、over-the-shoulder、low angle、high angle。

### 9.3 panel_prompt.md

目标：为单格漫画生成图像提示词。

要求：

* 每个 prompt 要包含角色身份约束。
* 每个 prompt 要引用角色资产和场景资产。
* 不要改变角色发型、年龄、服装核心设定。
* 镜头与动作要服从漫画脚本。
* 输出 prompt、negative_prompt、reference_assets。

## 10. 资产检索逻辑

第一版用简单规则检索，不必上向量数据库。

检索优先级：

1. character_id 完全匹配。
2. outfit_id 完全匹配。
3. age_stage 匹配。
4. expression 匹配。
5. pose 匹配。
6. camera_angle 匹配。
7. style_id 匹配。
8. chapter_range 匹配。

如果没有完全匹配，返回最接近的 1 到 3 个参考资产，并在 metadata 中记录 fallback_reason。

例如：

```json
{
  "requested": {
    "character_id": "char_lin_mo",
    "outfit_id": "school_uniform",
    "expression": "angry",
    "camera_angle": "side"
  },
  "matched_assets": [
    "asset_char_lin_mo_school_uniform_serious_45deg",
    "asset_char_lin_mo_school_uniform_neutral_front"
  ],
  "fallback_reason": "No exact angry side-angle asset found."
}
```

## 11. 图像后端接口

所有图像后端实现统一接口：

```python
class ImageRenderer(Protocol):
    def render(self, request: RenderRequest) -> RenderResult:
        ...
```

RenderRequest：

```python
class RenderRequest(BaseModel):
    prompt: str
    negative_prompt: str | None = None
    reference_assets: list[str] = []
    width: int = 1024
    height: int = 1024
    seed: int | None = None
    style_id: str | None = None
    output_path: str
    metadata: dict = {}
```

RenderResult：

```python
class RenderResult(BaseModel):
    output_path: str
    metadata_path: str
    backend: str
    seed: int | None = None
    success: bool
    error: str | None = None
```

MockRenderer：

* 生成白底占位图。
* 图中写入 page/panel/prompt 摘要。
* 用于测试全流程。

真实 Renderer 第一版只需要保留接口和清晰 TODO，不要求一次性实现所有后端。

## 12. 页面排版规则

第一版实现简单布局模板：

* 1 格：大跨页感单图。
* 2 格：上下两格。
* 3 格：上大下二。
* 4 格：2x2。
* 5 格：上二中一大下二。
* 6 格：2x3。

排版模块输入：

* MangaPage JSON。
* 对应 panel 图片路径。
* 对白和旁白内容。

输出：

* 单页 PNG。
* 可选 PDF。

第一版对白框可以用简单白色圆角矩形，不要求复杂气泡尾巴。后续再升级。

## 13. AGENTS.md 内容要求

Codex 应在项目根目录创建 `AGENTS.md`，内容包括：

```md
# AGENTS.md

## Project Goal

Build a local Python CLI system that converts novel chapters into structured manga production assets: story bible, character bible, scene bible, asset plans, manga scripts, panel prompts, rendered panels, composed pages, and exports.

## Development Rules

- Use Python 3.11+.
- Use Pydantic models for all structured JSON.
- Use Typer for CLI commands.
- Keep all pipeline steps resumable.
- Every generated artifact must be saved to disk.
- Do not build a black-box one-shot generator.
- Prefer small testable modules.
- Add tests for schema validation, novel reading, asset indexing, and mock rendering.
- The mock renderer must work without external API keys.
- Real image backends must be optional and configured through `.env` and YAML config.
- Never hardcode secrets.
- Keep prompts in separate markdown files under `src/novel_comic_adapter/prompts/`.

## Test Commands

- Install dependencies: `pip install -e ".[dev]"`
- Run tests: `pytest`
- Run demo:
  `novel-comic run-chapter --project demo --chapter 1 --target-pages 4 --backend mock`

## Acceptance Criteria

The project is acceptable when:

1. `pytest` passes.
2. The CLI can ingest `examples/sample_novel.md`.
3. The CLI can generate story, character, scene, and style bible JSON files.
4. The CLI can create an asset plan.
5. The mock renderer can create placeholder character assets and panel images.
6. The page composer can export at least one manga page PNG.
7. The whole demo can run without paid external APIs using the mock backend.
```

## 14. 可选 OpenCode Skill

如果需要兼容 OpenCode，Codex 应创建：

```txt
.opencode/skills/novel-comic-adapter/SKILL.md
```

内容大意：

```md
---
name: novel-comic-adapter
description: use when converting novel chapters into manga production assets, including story bible extraction, character and scene bibles, asset planning, storyboard generation, panel prompts, rendered panel orchestration, and manga page composition.
---

# Novel Comic Adapter

Use this skill when the user wants to convert a novel, chapter, or story document into a manga/comic production workflow.

Follow the local project pipeline:

1. Ingest source document.
2. Build story, character, scene, timeline, and style bibles.
3. Plan required character, scene, outfit, expression, and pose assets.
4. Generate or register assets.
5. Convert chapters into page-level and panel-level manga scripts.
6. Generate panel prompts using matching assets.
7. Render panels through the configured backend.
8. Compose manga pages.
9. Export pages and review notes.

Use the CLI commands in the repository. Prefer the mock renderer for tests and the configured real renderer for production.
```

## 15. MVP 验收标准

Codex 完成第一版后，必须满足：

1. 可以安装为本地 Python CLI。
2. 可以读取 `examples/sample_novel.md`。
3. 可以创建 `projects/demo/`。
4. 可以生成以下文件：

   * `story_bible.json`
   * `character_bible.json`
   * `scene_bible.json`
   * `style_bible.json`
   * `asset_plan.json`
   * `manga_script.json`
   * `panel_prompts.json`
   * panel 占位图
   * page PNG
5. 不需要 API key 也能跑通 mock demo。
6. 所有 JSON 都能通过 Pydantic 校验。
7. 所有步骤都可以单独重跑。
8. 失败时给出明确错误信息，而不是静默失败。

## 16. Codex 实施顺序

请 Codex 按这个顺序实现：

1. 创建项目结构。
2. 创建 `pyproject.toml`。
3. 实现 Pydantic models。
4. 实现 novel reader。
5. 实现 project workspace IO。
6. 实现 mock LLM。
7. 实现 prompt loader。
8. 实现 bibles pipeline。
9. 实现 asset index。
10. 实现 asset plan pipeline。
11. 实现 mock renderer。
12. 实现 chapter-to-script pipeline。
13. 实现 panel prompt pipeline。
14. 实现 page composer。
15. 实现 Typer CLI。
16. 添加 examples。
17. 添加 tests。
18. 写 README。
19. 写 AGENTS.md。
20. 运行测试并修复错误。

不要一开始就接真实图像 API。先让 mock 后端跑通，再加真实 renderer。

## 17. 给 Codex 的第一条任务提示词

请把下面这段直接发给 Codex：

```txt
请根据本仓库中的《小说转漫画系统设计文档 v1》实现一个 Python CLI 项目 novel-comic-adapter。

优先完成 MVP，不要一开始接真实图像 API。先实现 mock LLM 和 mock image renderer，确保全流程可以在本地无 API key 跑通。

请创建完整项目结构、Pydantic models、Typer CLI、pipeline 模块、prompt 文件、asset index、mock renderer、page composer、测试和 README。

验收命令：

pip install -e ".[dev]"
pytest
novel-comic run-chapter --project demo --chapter 1 --target-pages 4 --backend mock

验收结果：

projects/demo/ 下必须生成 bibles、asset plan、manga script、panel prompts、panel 占位图、page PNG 和 exports 文件。
```

## 18. 后续 v2 升级方向

MVP 完成后，再做：

1. 接入真实图像后端。
2. 接入 ComfyUI workflow。
3. 接入 StoryDiffusion 或其他长程一致性模型。
4. 为主要角色支持 LoRA / identity adapter。
5. 增加向量检索资产库。
6. 增加人工审核 UI。
7. 增加分镜重写命令。
8. 增加角色一致性评分。
9. 增加对白气泡智能布局。
10. 增加 PDF/CBZ/EPUB 导出。
11. 增加“只重画某一格”的局部重跑功能。
12. 增加“锁定角色设定，不允许漂移”的一致性检查。

## 19. 非目标

第一版不要做：

* 不要训练模型。
* 不要自动生成整部长篇。
* 不要做复杂 GUI。
* 不要做多人协作平台。
* 不要强依赖某一个商业图像 API。
* 不要把所有流程写死成一个巨大函数。
* 不要让生成结果只存在内存里，所有中间产物都必须保存。

## 20. 最终目标形态

最终这个系统应该像一个漫画制作流水线，而不是单次 AI 画图工具。

理想使用方式：

```bash
novel-comic ingest --input my_novel.docx --project my_novel
novel-comic build-bibles --project my_novel --chapters 1-5
novel-comic run-chapter --project my_novel --chapter 1 --target-pages 12 --backend comfyui
```

输出：

```txt
projects/my_novel/exports/chapter_001.pdf
projects/my_novel/exports/chapter_001_pages/
projects/my_novel/chapters/chapter_001/review_notes.md
```

用户可以检查每一页、每一格、每个 prompt、每个参考资产，并可以局部重跑。
