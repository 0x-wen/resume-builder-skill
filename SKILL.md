---
name: resume-builder
description: 从用户提供的原始简历（DOCX/PDF/HTML/粘贴文本）生成单文件 HTML 简历，可直接在浏览器导出 A4 PDF。特色是「青色章节条 + 中文编号 + 技能标签 + 数字成果格 + ✓成果列表」的视觉风格，默认 3 页、内容完整保真优先。触发词：生成简历、做简历、简历改版、把简历做成网页、导出PDF简历、resume/CV HTML。当用户要求「好看的简历」「单文件HTML简历」「可导出PDF」时务必使用。Turn a raw resume (DOCX/PDF/pasted text) into a content-faithful single-file A4 HTML resume with one-click PDF export; supports English UI labels via meta.lang = "en".
---

# Resume Builder（单文件 HTML 简历）

把一份原始简历转成**视觉清晰、内容保真、可直接导出 PDF** 的单文件 HTML。默认产出 3 页 A4，风格固定为本项目验证过的「青色克制风」，不逐页猜版式。

## 为什么需要这套流程

简历生成失败通常不是写字，而是：内容被悄悄删掉、字号过小看着累、分页溢出把内容裁掉、左右结构错位。本 skill 把数据与排版解耦，用脚本渲染 + 自动化 QA 规避这些问题。

三条硬原则：

1. **内容保真**：原始简历的每个公司、项目、日期、数字、链接默认都要保留。任何删除、合并、弱化都要先问用户。数字绝不编造。
2. **数据驱动**：所有内容写在 JSON 数据文件里，HTML 由模板渲染生成，**不手写 HTML**。要改内容就改 JSON 重新渲染。
3. **导出必检**：交付前必须跑 `qa.py` 导出 PDF，确认页数正确、无页面溢出。不通过不交付。

## 目录结构

```
resume-builder-skill/
├── SKILL.md                          # 本文件
├── README.md                         # 用户说明（英文，GitHub 默认展示）
├── README.zh-CN.md                   # 用户说明（中文）
├── LICENSE                           # MIT
├── schema/resume.schema.json         # 数据格式规范
├── assets/template/resume.template.html  # HTML 模板（含 {{TOKEN}} 占位符）
├── scripts/
│   ├── render.py                     # JSON -> HTML（零依赖）
│   └── qa.py                         # HTML -> PDF + 检查（零依赖）
├── references/
│   ├── design-system.md              # 配色/字号/模块设计说明
│   ├── copy-writing.md               # 文案打磨规则（能力导向、不编数字）
│   ├── pagination.md                 # 分页与溢出处理经验
│   └── troubleshooting.md            # 常见失败模式
└── examples/
    ├── demo.data.json                # 示例数据（个人信息已脱敏，中文）
    ├── demo/resume.html + resume.pdf # 渲染示例（中文）
    └── en/                           # 同一份简历的英文示例（meta.lang = "en"）
        ├── demo.data.json
        └── resume.html + resume.pdf + resume-preview.png
```

## 强制工作流（每次都做，不可跳过）

### 第 1 步：抽取事实到数据文件

从用户的原始简历抽取内容，写入 `resume.data.json`（结构见 `schema/resume.schema.json`，示例见 `examples/demo.data.json`）。

- 保留全部：姓名、联系方式、每家公司/职位/日期、项目、技术栈、链接、量化数字、教育背景。
- 不确定的数字（如"大概提升了 30%"）**不要自己填**，标注后问用户。
- 结构映射：
  - 个人优势/自评 → `strengths`
  - 技能清单 → `skills`（每项 4-6 个 chip，核心技术设 `"key": true` 高亮）
  - 工作履历 → `jobs`（一行概括即可，细节放项目）
  - 量化成绩 → `metrics`（3 的倍数填满网格，6 个最佳）
  - 项目经历 → `projects`（前几个 `full` 详写，其余 `lite`）
  - 教育 → `education`（本科非全/专科全日制等学历性质建议写明）
- 向用户展示抽取的数据清单再继续，让用户确认有没有遗漏。
- **简历语言与界面文案**：内容用什么语言由数据决定；界面文案（工具栏提示、导出按钮、成果标签、定位标签）由 `meta.lang` 决定——默认 `zh`，简历为英文时设 `"lang": "en"`（标签变 `Impact` / `Profile`，按钮变 `Export PDF`）。个别文案可用 `meta.ui` 覆盖，单个项目的成果标签可用 `result_label` 覆盖。

### 第 2 步：打磨文案（内容层，不写 HTML）

按 `references/copy-writing.md` 优化，重点：

- 工作内容用**能力导向**引导词：解决什么风险 / 建立什么机制 / 支撑什么决策，而不是平铺"测试了 XX 功能"。
- 成果用 ✓ 列表（`results` 数组），每条 `<b>引导词：</b>` + 具体产出，数字用 `<span class="nb">` 高亮。
- 全文不出现虚构数字。用户没给的数字宁可不写。

### 第 3 步：配置分页

在数据的 `pages` 数组里定义每页放哪些模块。默认 3 页布局：

- **P1**：`header` + `positioning` + `strengths`（一）+ `skills`（二）+ `jobs`（三）+ `metrics`（四）
- **P2**：`projects`（五，`project_indices: [0,1]`，`project_mode: "full"`，首个 section 加 `style: "margin-top:0;"`）
- **P3**：`projects`（六，其余项目，`project_mode: "lite"`）+ `education`（七）

项目编号 `no` 用中文数字「一二三…」，跨页的项目区块标题要连续（五、六）。项目卡片内的 `no` 是阿拉伯数字，从 1 连续到 N。

内容多于 3 页时可加到 4-5 页；内容少时可压到 2 页。原则是**内容完整优先于页数**。

### 第 4 步：渲染

```bash
python3 scripts/render.py resume.data.json -o 张三-简历.html
```

模板默认取 `assets/template/resume.template.html`。渲染器会按 `pages` 数组生成每页，自动计算总页数与页脚。生成后**不要手写改 HTML**——要改就改 JSON 重新渲染。

### 第 5 步：导出与 QA（硬门槛）

```bash
python3 scripts/qa.py 张三-简历.html --pdf 张三-简历.pdf --strict --screenshot preview
```

检查项：页数 == 期望、A4 纸张、**每页无内容溢出**（DOM 探针同时测「最深内容底部 vs 页脚」与「内容高度 vs 纸张框」）、字体、无占位符残留。

两个溢出信号都要清零：`overflowPx > 0` 表示内容顶到/压过页脚；`boxOverflowPx > 0` 表示内容已超出纸张框（此时页脚被挤出纸外，页脚本身可能被裁掉）。

- 若 `no page overflow` 失败（某页 `overflowPx > 0`）：按 `references/pagination.md` 收紧该页间距，重新渲染、重新 QA。
- 不要因为溢出就删内容或缩字号到 12px 以下。
- QA 通过后才把 HTML + PDF 交给用户。

## 用户交互要点

- 修改请求默认**只改用户点名的位置**，其余不动。例如"改工作经历时间"就不要动项目里的时间。
- 用户说"排成一行"时，优先**精简文案**，不要一味压间距——间距压过头会"挤在一起不好看"。
- 涉及事实（日期、学历性质、数字）先确认再写，不替用户编。
- 用户只要小改时，直接改 JSON 重渲染，不必重走全流程。

## 环境与依赖

- Python 3.8+（仅标准库，无需 pip install）
- Chrome / Chromium（导出 PDF 与 DOM 探针）
- 可选：poppler（`pdfinfo`/`pdffonts`/`pdftotext`/`pdftoppm`），缺失时相关检查降级为警告；macOS `brew install poppler`

## 参考文档

- `references/design-system.md`：配色 token、字号、各模块的视觉规范与微调经验
- `references/copy-writing.md`：能力导向写法、STAR、常见弱措辞替换表
- `references/pagination.md`：分页策略、溢出诊断与收紧顺序、成果区间距经验
- `references/troubleshooting.md`：Chrome sandbox、字体、错版等常见问题的排查
