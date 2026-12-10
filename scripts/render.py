#!/usr/bin/env python3
"""Render a resume data JSON into a single-file A4 HTML resume.

Zero third-party dependencies: uses only the Python standard library.
Usage:
    python scripts/render.py examples/demo.data.json -o output/resume.html
    python scripts/render.py data.json                       # defaults to <data-stem>.html beside input
"""
from __future__ import annotations

import argparse
import html
import json
from pathlib import Path


def esc(value: object) -> str:
    """Escape text content, but callers pass through intentional markup via raw()."""
    return html.escape(str(value if value is not None else ""), quote=False)


# UI strings baked into the HTML shell (toolbar + section labels).
# Selected by data.meta.lang ("zh" default, "en" supported); any key can be
# overridden one by one through data.meta.ui.
UI = {
    "zh": {
        "html_lang": "zh-CN",
        "hint": "共 {pages} 页 A4。导出 PDF：目标选「另存为 PDF」，纸张 A4，边距「无」，勾选「背景图形」。",
        "export": "导出 PDF",
        "result_tag": "成果",
        "positioning_label": "定位",
    },
    "en": {
        "html_lang": "en",
        "hint": "{pages} A4 pages. To export: Print → Destination “Save as PDF”, Paper A4, Margins “None”, Background graphics on.",
        "export": "Export PDF",
        "result_tag": "Impact",
        "positioning_label": "Profile",
    },
}


def ui_strings(meta: dict) -> dict:
    lang = str(meta.get("lang") or "zh").lower()
    strings = dict(UI["en" if lang.startswith("en") else "zh"])
    strings.update({k: v for k, v in (meta.get("ui") or {}).items() if v})
    return strings


def raw(value: object) -> str:
    """Pass through user-authored inline markup (<b>, <span>, <a>) as-is."""
    return str(value if value is not None else "")


def section_head(section: dict) -> str:
    no = esc(section.get("no", ""))
    title = esc(section.get("title", ""))
    en = esc(section.get("en", ""))
    style = f' style="{esc(section["style"])}"' if section.get("style") else ""
    return (
        f'<div class="sec"{style}>\n'
        f'    <div class="sec-h"><span class="no">{no}</span><h2>{title}</h2><span class="en">{en}</span><span class="rule"></span></div>'
    )


def render_header(data: dict) -> str:
    h = data["header"]
    name = esc(h.get("name", ""))
    name_en = esc(h.get("name_en", ""))
    title = esc(h.get("title", ""))
    summary = raw(h.get("summary", ""))
    facts_html = "".join(
        f'<li><span class="k">{esc(x["k"])}</span>'
        + (
            f'<a href="{esc(x["href"])}">{esc(x["v"])}</a>'
            if x.get("href")
            else esc(x["v"])
        )
        + "</li>"
        for x in h.get("facts", [])
    )
    return f'''  <header class="mast">
    <div class="mast-l">
      <div class="name-row"><h1 class="name">{name}</h1>{f'<span class="name-en">{name_en}</span>' if name_en else ''}</div>
      <p class="title">{title}</p>
      <p class="sum">{summary}</p>
    </div>
    <ul class="facts">
{facts_html}
    </ul>
  </header>'''


def render_positioning(pos: dict, ui: dict) -> str:
    label = pos.get("label") or ui["positioning_label"]
    lead = pos.get("lead", "")
    sub = pos.get("sub", "")
    sub_html = f'\n      <p class="sub">{sub}</p>' if sub else ""
    return f'''  <div class="pos">
    <span class="k">{label}</span>
    <div>
      <p class="lead">{lead}</p>{sub_html}
    </div>
  </div>'''


def render_strengths(items: list, no: str, title: str, en: str, style: str) -> str:
    rows = "\n".join(
        f'    <div class="str"><span class="idx">{i+1:02d}</span><div><div class="t">{s["title"]}</div><p>{s["body"]}</p></div></div>'
        for i, s in enumerate(items)
    )
    return section_header(no, title, en, style) + f'\n{rows}\n  </section>'


def section_header(no: str, title: str, en: str, style: str) -> str:
    style_attr = f' style="{style}"' if style else ""
    en_html = f'<span class="en">{en}</span><span class="rule"></span>' if en else '<span class="rule"></span>'
    no_html = f'<span class="no">{no}</span>' if no else ""
    return f'  <section class="sec"{style_attr}>\n    <div class="sec-h">{no_html}<h2>{title}</h2>{en_html}</div>'


def render_skills(items: list, no: str, title: str, en: str, style: str) -> str:
    rows = "\n".join(
        '      <div class="skill"><span class="k">{k}</span><div class="chips">{chips}</div></div>'.format(
            k=s["k"],
            chips="".join(
                '<span class="chip{key}">{t}</span>'.format(
                    key=" key" if c.get("key") else "", t=c["t"]
                )
                for c in s["chips"]
            )
        )
        for s in items
    )
    return section_header(no, title, en, style) + f'\n    <div class="skills">\n{rows}\n    </div>\n  </section>'


def render_jobs(items: list, no: str, title: str, en: str, style: str) -> str:
    rows = "\n".join(
        f'    <div class="job"><span class="jd">{j["date"]}</span><div><span class="co">{j["company"]}</span><span class="role">{j["role"]}</span><p>{j["desc"]}</p></div></div>'
        for j in items
    )
    return section_header(no, title, en, style) + f'\n{rows}\n  </section>'


def render_metrics(items: list, no: str, title: str, en: str, style: str) -> str:
    rows = "\n".join(
        '      <div class="metric"><div class="v">{v}{unit}</div><div class="k">{k}</div>{s}</div>'.format(
            v=m["v"],
            unit=(f'<small>{m["unit"]}</small>' if m.get("unit") else ""),
            k=m["k"],
            s=(f'<div class="s">{m["s"]}</div>' if m.get("s") else ""),
        )
        for m in items
    )
    return section_header(no, title, en, style) + f'\n    <div class="metrics">\n{rows}\n    </div>\n  </section>'


def render_project(p: dict, mode: str, ui: dict) -> str:
    lite = " lite" if mode == "lite" else ""
    specs = "\n".join(
        f'        <div><dt>{s["k"]}</dt><dd>{s["v"]}</dd></div>' for s in p.get("specs", [])
    )
    spec_html = f'\n      <dl class="spec">\n{specs}\n      </dl>' if specs else ""
    bullets = "\n".join(f'        <li>{b}</li>' for b in p.get("bullets", []))
    bullet_html = f'\n      <ul class="b">\n{bullets}\n      </ul>' if bullets else ""
    results = "\n".join(f'        <li>{r}</li>' for r in p.get("results", []))
    result_tag = esc(p.get("result_label") or ui["result_tag"])
    result_html = (
        f'\n      <div class="res"><span class="tag">{result_tag}</span><ul class="res-list">\n{results}\n      </ul></div>'
        if results
        else ""
    )
    subtitle = f'<span class="ps">{esc(p["subtitle"])}</span>' if p.get("subtitle") else ""
    return f'''    <div class="proj{lite}">
      <div class="ph"><span class="no">{p["no"]}</span><span class="pn">{esc(p["name"])}</span>{subtitle}<span class="role">{esc(p["role"])}</span><span class="pd">{esc(p["date"])}</span></div>{spec_html}{bullet_html}{result_html}
    </div>'''


def render_projects(data: dict, section: dict, ui: dict) -> str:
    mode = section.get("project_mode", "full")
    indices = section.get("project_indices")
    projects = data.get("projects", [])
    if indices is None:
        chosen = projects
    else:
        chosen = [projects[i] for i in indices if 0 <= i < len(projects)]
    body = "\n\n".join(render_project(p, mode, ui) for p in chosen)
    head = section_header(
        section.get("no", ""),
        section.get("title", ""),
        section.get("en", ""),
        section.get("style", ""),
    )
    return head + "\n\n" + body + "\n  </section>"


def render_education(data: dict, section: dict) -> str:
    rows = "\n".join(
        f'    <div class="edu"><span class="d">{esc(e["date"])}</span><span class="s">{esc(e["school"])}</span><span class="m">{esc(e["major"])}</span></div>'
        for e in data.get("education", [])
    )
    head = section_header(
        section.get("no", ""),
        section.get("title", ""),
        section.get("en", ""),
        section.get("style", ""),
    )
    return head + "\n" + rows + "\n  </section>"


def render_section(data: dict, section: dict, ui: dict) -> str:
    t = section.get("type")
    no = section.get("no", "")
    title = section.get("title", "")
    en = section.get("en", "")
    style = section.get("style", "")
    if t == "header":
        return render_header(data)
    if t == "positioning":
        return render_positioning(data.get("positioning", {}), ui)
    if t == "strengths":
        return render_strengths(data.get("strengths", []), no, title, en, style)
    if t == "skills":
        return render_skills(data.get("skills", []), no, title, en, style)
    if t == "jobs":
        return render_jobs(data.get("jobs", []), no, title, en, style)
    if t == "metrics":
        return render_metrics(data.get("metrics", []), no, title, en, style)
    if t == "projects":
        return render_projects(data, section, ui)
    if t == "education":
        return render_education(data, section)
    raise ValueError(f"Unknown section type: {t!r}")


def render(data: dict, template: str) -> str:
    pages_html = []
    page_count = len(data["pages"])
    meta = data["meta"]
    ui = ui_strings(meta)
    footer_left = esc(meta["footer_left"])
    for idx, page in enumerate(data["pages"], start=1):
        sections = "\n\n".join(render_section(data, s, ui) for s in page["sections"])
        pages_html.append(
            f'<!-- ==================== PAGE {idx} ==================== -->\n'
            f'<div class="page">\n{sections}\n\n'
            f'  <div class="foil"><span>{footer_left}</span><span>{idx} / {page_count}</span></div>\n'
            f'</div>'
        )
    replacements = {
        "{{DOC_TITLE}}": esc(meta["doc_title"]),
        "{{PAGE_COUNT}}": str(page_count),
        "{{HTML_LANG}}": esc(ui["html_lang"]),
        "{{UI_HINT}}": esc(ui["hint"]).replace("{pages}", str(page_count)),
        "{{UI_EXPORT}}": esc(ui["export"]),
        "{{PAGES_HTML}}": "\n".join(pages_html),
    }
    out = template
    for token, value in replacements.items():
        out = out.replace(token, value)
    return out


def main() -> int:
    parser = argparse.ArgumentParser(description="Render resume data JSON to a single-file HTML resume.")
    parser.add_argument("data", help="Path to resume data JSON.")
    parser.add_argument("-o", "--output", help="Output HTML path. Defaults to <data-stem>.html beside data.")
    parser.add_argument(
        "--template",
        help="Path to resume.template.html. Defaults to assets/template/resume.template.html next to this script.",
    )
    args = parser.parse_args()

    data_path = Path(args.data).expanduser().resolve()
    if not data_path.exists():
        raise SystemExit(f"Data file not found: {data_path}")
    data = json.loads(data_path.read_text(encoding="utf-8"))

    template_path = (
        Path(args.template).expanduser().resolve()
        if args.template
        else Path(__file__).resolve().parents[1] / "assets" / "template" / "resume.template.html"
    )
    if not template_path.exists():
        raise SystemExit(f"Template file not found: {template_path}")
    template = template_path.read_text(encoding="utf-8")

    output_path = (
        Path(args.output).expanduser().resolve()
        if args.output
        else data_path.with_suffix(".html")
    )
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(render(data, template), encoding="utf-8")
    print(f"Rendered {data_path.name} -> {output_path} ({len(data['pages'])} A4 pages)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
