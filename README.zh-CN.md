# Resume Builder · 单文件 HTML 简历 Skill

[English](README.md) ｜ **简体中文**

**把一份原始简历，变成好看、可导出 PDF、内容不丢失的单文件 HTML。**

这是一个给 AI 编程助手（WorkBuddy / Claude Code / Cursor / Codex 等）使用的 Skill。给它一份原始简历（Word / PDF / 粘贴的文本），它会按验证过的「青色克制风」生成 3 页 A4 简历，输出一个双击即可打开的 HTML 文件，浏览器一键导出 PDF。

[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.8%2B-blue.svg)](https://www.python.org/)
[![Zero dependencies](https://img.shields.io/badge/dependencies-none-green.svg)](scripts/)
[![Install](https://img.shields.io/badge/install-npx%20skills%20add-black.svg)](#安装一条命令)

## 效果预览

![简历示例](examples/demo/resume-preview.png)

示例：[HTML](examples/demo/resume.html) · [导出后的 PDF](examples/demo/resume.pdf)。同一份简历的英文版：[HTML](examples/en/resume.html) · [PDF](examples/en/resume.pdf)。

示例数据全部为虚构内容。视觉特点：青色单一强调色 · 编号章节条 · 技能标签高亮 · 大数字成果格 · ✓ 成果列表。浅色底只用在定位框、标签和指标格，整体克制不花哨。

## 你会得到什么

| | |
|---|---|
| **产物** | 一个 `.html` 文件，无外部资源、无 CDN、不用装字体 |
| **篇幅** | 默认 3 页 A4（支持 2–5 页）——内容完整优先于页数 |
| **导出** | 页面自带「导出 PDF」按钮 → 浏览器打印，A4、边距无、勾选背景图形 |
| **语言** | 中文或英文界面文案，也可逐项自定义 |
| **校验** | 交付前机器检查页数、纸张尺寸、每页溢出 |

## 为什么做这个

市面上很多"AI 简历"要么过度设计（重色块、AI 味浓），要么把内容压得密密麻麻看不清（9pt 字、每行 70 字、满页塞满）。这套风格和方法来自一份经过 10+ 轮真实迭代的简历：

1. **内容完整优先**：原始简历里的每个公司、项目、日期、链接、数字都保留。任何删除或合并先跟你确认，数字绝不编造。
2. **数据与排版解耦**：内容写在 JSON 里，HTML 由脚本生成。你只改数据，不用碰 HTML——不会标签错配，也不会样式漂移。
3. **导出必检**：交付前导出 PDF，验证页数、A4、每页内容不越页脚。不通过不交付。

## 安装：一条命令

用 [`skills` CLI](https://www.skills.sh/docs/cli) 一键安装，无需手动复制文件：

```bash
npx skills add 0x-wen/resume-builder-skill -g -y
```

装好后，直接在你的 AI 助手里对话即可：

- "根据这份简历 PDF 生成 HTML 简历，内容全部保留"
- "把我的项目经历改成能力导向的表述，重新渲染并检查分页"
- "工作经历里云杉网络改成 2024.03 开始，其他不动"

AI 会读取 `SKILL.md`，按强制流程自动完成：抽取事实 → 打磨文案 → 配置分页 → 渲染 → QA。你只需要提供原始简历、确认内容，最后在浏览器里点「导出 PDF」。

<details>
<summary><b>安装到指定工具 / 指定项目</b>（可选）</summary>

```bash
# 只装到某个 AI 工具（claude-code / codex / cursor …）
npx skills add 0x-wen/resume-builder-skill -g -y -a claude-code

# 装到当前项目（团队共享），而非全局
npx skills add 0x-wen/resume-builder-skill -y

# 先看仓库里有哪些 Skill，不安装
npx skills add 0x-wen/resume-builder-skill --list
```

</details>

<details>
<summary><b>手动安装与命令行渲染</b>（非技术人员可不看）</summary>

不想用 `skills` CLI，也可以直接克隆后自己跑脚本。需要 Python 3.8+（只用标准库，无需 `pip install`）、Chrome/Chromium（导出 PDF 用）。

```bash
git clone https://github.com/0x-wen/resume-builder-skill.git
cd resume-builder-skill

# 渲染示例
python3 scripts/render.py examples/demo.data.json -o resume.html

# 用自己的数据：复制示例 JSON，改成你的真实经历
cp examples/demo.data.json my-resume.data.json
python3 scripts/render.py my-resume.data.json -o 张三-简历.html
python3 scripts/qa.py 张三-简历.html --pdf 张三-简历.pdf --strict --screenshot preview
```

数据格式见 `schema/resume.schema.json`，字段说明见示例文件注释。

可选：深度检查需要 poppler（`brew install poppler`），用于 `pdftotext` / `pdftoppm` 校验。

</details>

> **不用装任何东西也能看效果**：直接打开 [示例 HTML](examples/demo/resume.html) 或 [示例 PDF](examples/demo/resume.pdf)。

## 英文简历

版式与语言无关。改一个字段，界面文案就跟着切换：

```json
{ "meta": { "lang": "en" } }
```

工具栏提示、导出按钮、项目成果标签（Impact）、定位标签（Profile）都会变成英文；版式、标签 chip、分页和 PDF 流程完全一致。需要完全自定义时，可用 `meta.ui` 逐项覆盖（`hint` / `export` / `result_tag` / `positioning_label` / `html_lang`），也可用项目的 `result_label` 单独改某个项目的标签。详见 `schema/resume.schema.json`。

## 数据格式速览

```jsonc
{
  "meta":  { "doc_title": "...", "footer_left": "...", "lang": "zh" },
  "header": { "name": "...", "title": "...", "facts": [ { "k": "邮箱", "v": "..." } ] },
  "positioning": { "lead": "...", "sub": "..." },
  "strengths": [ { "title": "...", "body": "..." } ],
  "skills":    [ { "k": "语言 / 框架", "chips": [ { "t": "Go", "key": true } ] } ],
  "jobs":      [ { "date": "...", "company": "...", "role": "...", "desc": "..." } ],
  "metrics":   [ { "v": "40", "unit": "%", "k": "核心接口耗时下降", "s": "..." } ],
  "projects":  [ { "no": 1, "name": "...", "specs": [], "bullets": [], "results": [] } ],
  "education": [ { "date": "...", "school": "...", "major": "..." } ],
  "pages":     [ { "sections": [ { "type": "strengths", "no": "一", "title": "核心优势", "en": "Core Strengths" } ] } ]
}
```

完整字段与约束见 `schema/resume.schema.json`。

## QA 检查项

`qa.py` 会输出 JSON 报告，包含：

| 检查 | 说明 |
|------|------|
| HTML page divs | 页数结构存在 |
| PDF exported | Chrome 成功导出 |
| **no page overflow** | **每页最深内容不越过页脚**（关键） |
| page count | 实际页数 == `pages` 数组长度 |
| A4 portrait | 纸张为 A4 |
| fonts / pdftotext / placeholders | 字体、文字可提取、无占位符残留 |

`--strict` 让所有失败项都致命；默认只把页数、溢出、PDF 导出当致命项。

## 目录结构

```
resume-builder-skill/
├── SKILL.md                             # AI 助手遵循的工作流
├── README.md / README.zh-CN.md          # 英文版 / 中文版说明
├── schema/resume.schema.json            # 数据格式规范
├── assets/template/resume.template.html # HTML 模板（含 {{TOKEN}} 占位符）
├── scripts/render.py                    # JSON -> HTML（零依赖）
├── scripts/qa.py                        # HTML -> PDF + 检查（零依赖）
├── references/                          # 设计系统、文案、分页、故障排查
└── examples/                            # 虚构示例数据 + 渲染结果
```

## 设计说明

配色、字号、模块视觉规范见 `references/design-system.md`；文案规则见 `references/copy-writing.md`；分页与溢出处理见 `references/pagination.md`。

## License

MIT —— 可自由使用、修改、商用，欢迎提 issue / PR。

## 免责声明

示例数据中的姓名、联系方式均为虚构占位符。请用自己的真实信息替换后再投递。
