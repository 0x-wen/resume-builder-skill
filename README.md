# Resume Builder · 单文件 HTML 简历 Skill

**把一份原始简历，变成好看、可导出 PDF、内容不丢失的单文件 HTML。**

这是一个给 AI 编程助手（WorkBuddy / Claude / Cursor 等）使用的 Skill。给它一份原始简历（Word / PDF / 粘贴的文本），它会按验证过的「青色克制风」生成 3 页 A4 简历，输出一个双击即可打开的 HTML 文件，浏览器一键导出 PDF。

[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.8%2B-blue.svg)](https://www.python.org/)
[![Zero dependencies](https://img.shields.io/badge/dependencies-none-green.svg)](scripts/)

## 效果预览

![简历示例](examples/demo/resume-preview.png)

示例：[examples/demo/resume.html](examples/demo/resume.html) · [导出后的 PDF](examples/demo/resume.pdf)

视觉特点：青色单一强调色 · 中文编号章节条 · 技能标签高亮 · 大数字成果格 · ✓ 成果列表。浅色底只用在定位框、标签和指标格，整体克制不花哨。

## 为什么做这个

市面上很多"AI 简历"要么过度设计（重色块、AI 味浓），要么把内容压得密密麻麻看不清。这套风格和方法来自一份经过 10+ 轮真实迭代的简历：

- **内容完整优先**：不为了压页数删内容、缩字号。宁可 3 页也要读得清。
- **视觉有结构**：章节条 + 编号 + 标签 + 卡片 + 数字格，层级清楚但不花哨。
- **数据驱动**：内容在 JSON 里，HTML 由脚本生成，改内容不手写 HTML。
- **导出必检**：自动检查页数、A4、页面溢出，不通过不交付。

## 快速开始

### 1. 准备环境

- Python 3.8+（**只用标准库，无需 pip install**）
- Chrome 或 Chromium（导出 PDF / DOM 探针用）
- 可选：poppler（`brew install poppler`），用于深度检查

### 2. 渲染示例

```bash
git clone <your-repo-url> resume-builder-skill
cd resume-builder-skill
python3 scripts/render.py examples/demo.data.json -o examples/demo/resume.html
```

打开 `examples/demo/resume.html`，点右上角「导出 PDF」即可。

### 3. 生成你的简历

复制示例数据，改成你自己的内容：

```bash
cp examples/demo.data.json my-resume.data.json
# 编辑 my-resume.data.json：替换成你的真实经历
python3 scripts/render.py my.data.json -o 张三-简历.html
python3 scripts/qa.py 张三-简历.html --pdf 张三-简历.pdf --strict --screenshot preview
```

数据格式见 `schema/resume.schema.json`，字段说明见示例文件注释。

## 在 AI 编程助手里使用

把这个仓库作为 Skill 安装（WorkBuddy 放到 `~/.workbuddy/skills/resume-builder/`），然后直接对话：

- "根据这份简历 PDF 生成 HTML 简历，内容全部保留"
- "把我的项目经历改成能力导向的表述，重新渲染并检查分页"
- "工作经历里云杉网络改成 2024.03 开始，其他不动"

AI 会读 `SKILL.md` 按强制流程处理：抽取事实 → 打磨文案 → 配置分页 → 渲染 → QA。

## 数据格式速览

```jsonc
{
  "meta":  { "doc_title": "...", "footer_left": "..." },
  "header": { "name": "...", "title": "...", "facts": [ { "k":"邮箱", "v":"..." } ] },
  "positioning": { "lead": "...", "sub": "..." },
  "strengths": [ { "title": "...", "body": "..." } ],
  "skills":    [ { "k": "接口自动化", "chips": [ { "t":"Pytest", "key":true } ] } ],
  "jobs":      [ { "date":"...", "company":"...", "role":"...", "desc":"..." } ],
  "metrics":   [ { "v":"60", "unit":"%", "k":"全量回归提速", "s":"..." } ],
  "projects":  [ { "no":1, "name":"...", "specs":[...], "bullets":[...], "results":[...] } ],
  "education": [ { "date":"...", "school":"...", "major":"..." } ],
  "pages":     [ { "sections":[ { "type":"header" }, { "type":"strengths", "no":"一", "title":"核心优势", "en":"Core Strengths" } ] } ]
}
```

完整字段与约束见 `schema/resume.schema.json`。

## QA 检查项

`qa.py` 会输出 JSON 报告，包含：

| 检查 | 说明 |
|------|------|
| HTML page divs | 页数结构存在 |
| PDF exported | Chrome 成功导出 |
| no page overflow | **每页最深内容不越过页脚**（关键） |
| page count | 实际页数 == `pages` 数组长度 |
| A4 portrait | 纸张为 A4 |
| fonts / pdftotext / placeholders | 字体、文字可提取、无占位符残留 |

`--strict` 让所有失败项都致命；默认只把页数、溢出、PDF 导出当致命项。

## 设计说明

配色、字号、模块视觉规范见 `references/design-system.md`；文案规则见 `references/copy-writing.md`；分页与溢出处理见 `references/pagination.md`。

## License

MIT —— 可自由使用、修改、商用，欢迎提 issue / PR。

## 免责声明

示例数据中的姓名、联系方式均为虚构占位符。请用自己的真实信息替换后再投递。
