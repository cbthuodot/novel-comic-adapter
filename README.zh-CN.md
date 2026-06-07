# Novel Comic Adapter

小说漫画改编技能：把小说章节整理成可追踪、可复查、可继续扩展的漫画制作资产。

[English README](README.md)

## 这个项目是什么

这是一个可以安装到 ChatGPT Skills 或 Codex Skills 的技能包。它的目标不是简单地把一段小说丢给图片模型生成一张图，而是把小说章节拆成一套可检查、可重跑、可继续扩展的漫画制作流程。

它会指导 AI 生成或维护这些资产：

- 故事设定、角色设定、场景设定和时间线
- 按章节扩展的角色、服装、场景、道具资产计划
- 漫画页脚本和分镜脚本
- 单格图像提示词和参考资产列表
- mock 占位图、漫画页面 PNG、PDF 导出目录

mock 输出只用于检查结构、节奏和提示词，不是最终成品漫画。

## 推荐安装方式：下载发行版压缩包

打开 [最新发行版](https://github.com/cbthuodot/novel-comic-adapter/releases/latest)，在 **Assets / 资源** 里下载：

```txt
novel-comic-adapter-skill.zip
```

这个 zip 里面就是可以安装的技能目录。

### 安装到 ChatGPT Skills

在 ChatGPT 的 Skills 管理界面中，上传 `novel-comic-adapter-skill.zip`。

如果你的界面要求上传文件夹而不是 zip，就先解压 zip，然后上传里面的 `novel-comic-adapter/` 文件夹。

### 安装到 Codex

```bash
unzip novel-comic-adapter-skill.zip
cp -R novel-comic-adapter ~/.codex/skills/
```

重启或刷新 Codex 后，技能名应显示为 `novel-comic-adapter`。

## 从源码安装

也可以直接 clone 仓库，然后复制仓库里的内层技能目录：

```bash
git clone https://github.com/cbthuodot/novel-comic-adapter.git
cp -R novel-comic-adapter/novel-comic-adapter ~/.codex/skills/
```

注意：仓库根目录用于放 README、授权和发布文件；真正的技能目录是内层的 `novel-comic-adapter/`。

## 目录结构

```txt
novel-comic-adapter/
├── README.md
├── README.zh-CN.md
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

## 本地 mock 预览

mock 脚本不会调用外部 API，也不会消耗付费图片额度。它会生成 JSON 资产、占位分镜图、页面 PNG 和 PDF，方便先检查章节节奏和提示词结构。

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

生成结果会放在 `projects/demo/`。

## 二创、二改和署名

本项目使用 CC BY 4.0 授权。

你可以复制、分享、修改、二创、二改，也可以用于商业用途，但必须标明原始来源，并说明你是否做过修改。

推荐署名格式：

```txt
基于 Novel Comic Adapter by cbthuodot：
https://github.com/cbthuodot/novel-comic-adapter
采用 CC BY 4.0 授权。此版本基于原项目修改。
```

如果你重新发布修改版，请保留来源链接，并写明“基于原项目修改”或类似说明。
