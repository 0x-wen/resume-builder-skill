# Resume Builder · Single-file HTML Resume Skill

**English** ｜ [简体中文](README.zh-CN.md)

**Turn a raw resume into a clean, content-faithful, print-ready single-file HTML — 3 A4 pages, one click to PDF.**

A skill for AI coding assistants (Claude Code, Cursor, Codex, WorkBuddy, …). Hand it your resume — Word, PDF, or pasted text — and it produces a 3-page A4 resume in a proven "restrained teal" style: one HTML file you double-click to open, with a toolbar button that exports a pixel-identical PDF.

[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.8%2B-blue.svg)](https://www.python.org/)
[![Zero dependencies](https://img.shields.io/badge/dependencies-none-green.svg)](scripts/)
[![Install](https://img.shields.io/badge/install-npx%20skills%20add-black.svg)](#install-one-command)

## Preview

![Resume sample](examples/en/resume-preview.png)

Live sample: [HTML](examples/en/resume.html) · [exported PDF](examples/en/resume.pdf). Chinese edition of the same resume: [HTML](examples/demo/resume.html) · [PDF](examples/demo/resume.pdf).

The sample data is entirely fictional. Visual system: a single teal accent, numbered section bars, highlighted skill chips, a big-number impact grid, and ✓-style impact lists. Tinted backgrounds are reserved for the profile box, chips and metric cells — everything else stays quiet.

## What you get

| | |
|---|---|
| **Output** | One `.html` file, no external assets, no CDN, no fonts to install |
| **Length** | 3 A4 pages by default (2–5 supported) — content complete beats page count |
| **Export** | Built-in "Export PDF" button → browser print, A4, margins none, backgrounds on |
| **Language** | Chinese or English UI labels, or override each one |
| **Verification** | Page count, paper size, and per-page overflow are machine-checked before delivery |

## Why another resume tool

Most "AI resume" output fails one of two ways: over-designed (heavy colour blocks, obvious AI flavour) or crammed past readability (9pt text, 70 characters per line, every page full). This skill encodes a style that survived 10+ rounds of real iteration on a working resume:

1. **Content fidelity first.** Every company, project, date, link, and number from the original is kept. Any deletion or merge is confirmed with you first. Metrics are never invented.
2. **Data separated from layout.** Content lives in JSON; the HTML is generated. You edit data, never markup — no broken tags, no drifting styles.
3. **Export must pass QA.** Before delivery the skill exports a PDF and verifies page count, A4, and that no page's content crosses the footer line. It does not hand you a broken file.

## Install (one command)

Using the [`skills` CLI](https://www.skills.sh/docs/cli) — nothing to copy by hand:

```bash
npx skills add 0x-wen/resume-builder-skill -g -y
```

That's it. It installs the skill for your AI assistant. Then just ask, in plain language:

- "Turn this resume PDF into an HTML resume, keep every detail."
- "Rewrite my project bullets to be capability-oriented, then re-render and check pagination."
- "Change Cloudspruce Networks' start date to 2024.03 — leave everything else alone."

The assistant reads `SKILL.md` and runs the enforced pipeline: extract facts → sharpen copy → configure pagination → render → QA. You supply the resume, confirm the content, and click "Export PDF" at the end.

<details>
<summary><b>Install for a specific tool or project</b> (optional)</summary>

```bash
# Only for one AI tool (claude-code / codex / cursor / …)
npx skills add 0x-wen/resume-builder-skill -g -y -a claude-code

# Into the current project (shared with the team) instead of globally
npx skills add 0x-wen/resume-builder-skill -y

# List the skills in the repo without installing
npx skills add 0x-wen/resume-builder-skill --list
```

</details>

<details>
<summary><b>Manual install &amp; command-line rendering</b> (non-technical users can skip this)</summary>

Prefer the plain scripts? Clone the repo and run them yourself. Requires Python 3.8+ (standard library only — no `pip install`) and Chrome/Chromium (for PDF export).

```bash
git clone https://github.com/0x-wen/resume-builder-skill.git
cd resume-builder-skill

# Render the sample
python3 scripts/render.py examples/demo.data.json -o resume.html

# Use your own data: copy the sample JSON and replace the content
cp examples/demo.data.json my-resume.data.json
python3 scripts/render.py my-resume.data.json -o Jane-Doe-resume.html
python3 scripts/qa.py Jane-Doe-resume.html --pdf Jane-Doe-resume.pdf --strict --screenshot preview
```

Schema: `schema/resume.schema.json`. Optional: poppler (`brew install poppler`) for deeper text/font checks.

</details>

> **No install needed to see the result:** open the [sample HTML](examples/demo/resume.html) or the [sample PDF](examples/demo/resume.pdf).

## English resumes

The layout is language-agnostic. Set one field and the shell follows:

```json
{ "meta": { "lang": "en" } }
```

The toolbar hint, the export button, the project impact tag ("Impact") and the profile label ("Profile") switch to English. Layout, chips, page fitting and the PDF pipeline are identical — only the labels change. Need something else entirely? Override any single string with `meta.ui` (`hint`, `export`, `result_tag`, `positioning_label`, `html_lang`), or override the tag per project with `result_tag` … see `schema/resume.schema.json`.

## Data format at a glance

```jsonc
{
  "meta":  { "doc_title": "...", "footer_left": "...", "lang": "zh" },
  "header": { "name": "...", "title": "...", "facts": [ { "k": "Email", "v": "..." } ] },
  "positioning": { "lead": "...", "sub": "..." },
  "strengths": [ { "title": "...", "body": "..." } ],
  "skills":    [ { "k": "Languages / Frameworks", "chips": [ { "t": "Go", "key": true } ] } ],
  "jobs":      [ { "date": "...", "company": "...", "role": "...", "desc": "..." } ],
  "metrics":   [ { "v": "40", "unit": "%", "k": "Core API latency reduced", "s": "..." } ],
  "projects":  [ { "no": 1, "name": "...", "specs": [], "bullets": [], "results": [] } ],
  "education": [ { "date": "...", "school": "...", "major": "..." } ],
  "pages":     [ { "sections": [ { "type": "strengths", "no": "一", "title": "核心优势", "en": "Core Strengths" } ] } ]
}
```

Full fields and constraints: `schema/resume.schema.json`.

## What QA checks

`qa.py` prints a JSON report:

| Check | Meaning |
|---|---|
| HTML page divs | The page structure exists |
| PDF exported | Chrome rendered the file successfully |
| **no page overflow** | **Deepest content on each page does not cross the footer** (the important one) |
| page count | Actual pages == `pages` array length |
| A4 portrait | Paper size is A4 |
| fonts / pdftotext / placeholders | Fonts load, text is extractable, no `{{TOKEN}}` left behind |

`--strict` makes every failure fatal; by default only page count, overflow, and PDF export are fatal.

## Layout of this repo

```
resume-builder-skill/
├── SKILL.md                             # the workflow the assistant follows
├── README.md / README.zh-CN.md          # this file, and its Chinese edition
├── schema/resume.schema.json            # data format contract
├── assets/template/resume.template.html # HTML template with {{TOKEN}} placeholders
├── scripts/render.py                    # JSON -> HTML (zero deps)
├── scripts/qa.py                        # HTML -> PDF + checks (zero deps)
├── references/                          # design system, copywriting, pagination, troubleshooting
└── examples/                            # fictional sample data + rendered HTML/PDF
```

## Design notes

Colours, type scale and module specs: `references/design-system.md`. Writing rules: `references/copy-writing.md`. Pagination and overflow handling: `references/pagination.md`. Failure modes: `references/troubleshooting.md`.

## License

MIT — use it, fork it, ship it commercially. Issues and PRs welcome.

## Disclaimer

All personal details in `examples/` are fictional placeholders. Replace them with your own information before sending a resume anywhere.
