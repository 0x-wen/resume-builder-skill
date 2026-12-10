#!/usr/bin/env python3
"""QA a rendered resume HTML: export PDF, verify page count / A4 / overflow / fonts / text.

Zero third-party dependencies. Requires Chrome/Chromium for PDF export and
poppler (pdfinfo, pdffonts, pdftotext, pdftoppm) for the deeper checks; when
poppler is missing those checks degrade to warnings rather than failing.

Usage:
    python scripts/qa.py output/resume.html --pdf output/resume.pdf --pages 3 --strict
"""
from __future__ import annotations

import argparse
import html as html_lib
import json
import re
import shutil
import subprocess
import tempfile
from pathlib import Path


def run(command: list[str]) -> tuple[int, str, str]:
    p = subprocess.run(command, capture_output=True, text=True)
    return p.returncode, p.stdout, p.stderr


def find_chrome(explicit: str | None) -> str | None:
    if explicit:
        return explicit
    for candidate in [
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        "/Applications/Chromium.app/Contents/MacOS/Chromium",
        shutil.which("google-chrome"),
        shutil.which("chromium"),
        shutil.which("chromium-browser"),
    ]:
        if candidate and Path(candidate).exists():
            return candidate
    return None


class Report:
    def __init__(self, strict: bool):
        self.checks: list[dict] = []
        self.strict = strict

    def add(self, name: str, passed: bool, evidence: str, *, required: bool = True) -> None:
        # In non-strict mode, only page count / overflow / PDF export are fatal.
        hard = required if self.strict else name in {"PDF exported", "page count", "no page overflow"}
        self.checks.append(
            {"name": name, "passed": bool(passed), "required": hard, "evidence": evidence.strip()}
        )

    @property
    def ok(self) -> bool:
        return not [c for c in self.checks if c["required"] and not c["passed"]]

    def emit(self, html_path: Path, pdf_path: Path) -> None:
        print(json.dumps(
            {
                "html": str(html_path),
                "pdf": str(pdf_path),
                "ok": self.ok,
                "checks": self.checks,
            },
            ensure_ascii=False,
            indent=2,
        ))


# ---------------------------------------------------------------------------
# DOM probe: measure each .page's deepest visible content vs its .foil top.
# Overflow > 0 means content is being clipped at the page bottom.
# ---------------------------------------------------------------------------
PROBE_SCRIPT = r"""
<script id="__resume_qa_probe">
(() => {
  const pages = Array.from(document.querySelectorAll('.page'));
  const out = [];
  pages.forEach((page, i) => {
    const pageRect = page.getBoundingClientRect();
    const foil = page.querySelector('.foil');
    const foilRect = foil ? foil.getBoundingClientRect() : null;
    let maxBottom = -Infinity;
    page.querySelectorAll('*').forEach(el => {
      if (el === foil || (foil && foil.contains(el))) return;
      const style = getComputedStyle(el);
      if (style.display === 'none' || style.visibility === 'hidden') return;
      const rect = el.getBoundingClientRect();
      if (rect.width <= 0 || rect.height <= 0) return;
      if (!el.textContent.trim()) return;
      if (rect.bottom > maxBottom) maxBottom = rect.bottom;
    });
    out.push({
      page: i + 1,
      contentBottom: Math.round(maxBottom - pageRect.top),
      foilTop: foilRect ? Math.round(foilRect.top - pageRect.top) : null,
      overflowPx: foilRect ? Math.round(maxBottom - foilRect.top) : null,
      // The footer is pushed out of the paper when content exceeds the fixed
      // page box, so comparing content against the footer alone can report 0.
      // Measure against the page box itself as well.
      boxOverflowPx: Math.max(0, page.scrollHeight - page.clientHeight),
      pageHeight: Math.round(pageRect.height)
    });
  });
  const pre = document.createElement('pre');
  pre.id = '__resume_qa_metrics';
  pre.style.display = 'none';
  pre.textContent = JSON.stringify({pages: out});
  document.body.appendChild(pre);
})();
</script>
"""


def probe_overflow(html_path: Path, chrome: str) -> tuple[list[dict] | None, str]:
    source = html_path.read_text(encoding="utf-8", errors="ignore")
    instrumented = re.sub(
        r"</body\s*>", lambda _: PROBE_SCRIPT + "\n</body>", source, count=1, flags=re.I
    ) if re.search(r"</body\s*>", source, flags=re.I) else source + PROBE_SCRIPT

    tmp: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w", encoding="utf-8", suffix=".html", prefix=".resume-qa-",
            dir=html_path.parent, delete=False
        ) as f:
            f.write(instrumented)
            tmp = Path(f.name)
        code, stdout, stderr = run([
            chrome, "--headless", "--disable-gpu", "--no-sandbox",
            "--allow-file-access-from-files",
            "--virtual-time-budget=2500", "--dump-dom", tmp.resolve().as_uri(),
        ])
        if code != 0:
            return None, stderr or stdout or "DOM probe failed"
        m = re.search(r'<pre id="__resume_qa_metrics"[^>]*>(.*?)</pre>', stdout, re.S)
        if not m:
            return None, "DOM probe output not found"
        return json.loads(html_lib.unescape(m.group(1)))["pages"], "DOM probe OK"
    except (OSError, json.JSONDecodeError, KeyError) as exc:
        return None, str(exc)
    finally:
        if tmp is not None:
            tmp.unlink(missing_ok=True)


def export_pdf(html_path: Path, pdf_path: Path, chrome: str) -> tuple[bool, str]:
    pdf_path.parent.mkdir(parents=True, exist_ok=True)
    code, stdout, stderr = run([
        chrome, "--headless", "--disable-gpu", "--no-sandbox",
        "--no-pdf-header-footer",
        f"--print-to-pdf={pdf_path}", html_path.resolve().as_uri(),
    ])
    if code != 0:
        return False, stderr or stdout or "Chrome PDF export failed"
    if not pdf_path.exists() or pdf_path.stat().st_size == 0:
        return False, "Chrome produced no PDF"
    return True, f"Created {pdf_path} ({pdf_path.stat().st_size} bytes)"


def check_pdfinfo(pdf_path: Path, expected_pages: int | None, report: Report) -> None:
    tool = shutil.which("pdfinfo")
    if not tool:
        report.add("pdfinfo available", False, "not installed (brew install poppler)", required=False)
        return
    code, stdout, stderr = run([tool, str(pdf_path)])
    if code != 0:
        report.add("pdfinfo runs", False, stderr or stdout)
        return
    pm = re.search(r"^Pages:\s+(\d+)", stdout, re.M)
    pages = int(pm.group(1)) if pm else -1
    if expected_pages is None:
        report.add("page count", pages >= 1, f"Pages: {pages} (expected >=1)")
    else:
        report.add("page count", pages == expected_pages, f"Pages: {pages} (expected {expected_pages})")
    sm = re.search(r"^Page size:\s+(.+)$", stdout, re.M)
    size = sm.group(1) if sm else ""
    a4 = bool(re.search(r"59[0-9]\.?\d*\s+x\s+84[0-9]\.?\d*", size) or "A4" in size)
    report.add("A4 portrait", a4, size or "not found", required=False)


def check_fonts(pdf_path: Path, report: Report) -> None:
    tool = shutil.which("pdffonts")
    if not tool:
        report.add("fonts listed", False, "pdffonts not installed", required=False)
        return
    code, stdout, stderr = run([tool, str(pdf_path)])
    report.add("fonts listed", code == 0 and bool(stdout.strip()), stdout or stderr, required=False)


def check_text(pdf_path: Path, html_path: Path, report: Report, forbid: list[str]) -> None:
    tool = shutil.which("pdftotext")
    text = ""
    if tool:
        code, stdout, stderr = run([tool, "-layout", str(pdf_path), "-"])
        text = stdout if code == 0 else ""
        report.add("pdftotext runs", code == 0, f"{len(text)} chars extracted" if code == 0 else stderr, required=False)
    else:
        report.add("pdftotext available", False, "not installed", required=False)
    hits = [t for t in forbid if t and t in (text + html_path.read_text(encoding="utf-8", errors="ignore"))]
    report.add("no placeholder leftovers", not hits,
               "clean" if not hits else "found: " + ", ".join(sorted(set(hits))), required=False)


def main() -> int:
    ap = argparse.ArgumentParser(description="QA a rendered resume HTML and its PDF.")
    ap.add_argument("html", help="Path to resume.html")
    ap.add_argument("--pdf", help="PDF output path (default: beside HTML)")
    ap.add_argument("--pages", type=int, help="Expected A4 page count (default: derived from HTML .page count)")
    ap.add_argument("--chrome", help="Chrome/Chromium path")
    ap.add_argument("--strict", action="store_true", help="Make all failed checks fatal")
    ap.add_argument("--screenshot", help="Optional pdftoppm screenshot prefix")
    ap.add_argument("--forbid", action="append", default=[], help="Extra forbidden substring")
    args = ap.parse_args()

    html_path = Path(args.html).expanduser().resolve()
    if not html_path.exists():
        raise SystemExit(f"HTML not found: {html_path}")
    pdf_path = Path(args.pdf).expanduser().resolve() if args.pdf else html_path.with_suffix(".pdf")
    report = Report(args.strict)

    # Expected page count from HTML structure unless overridden.
    html_source = html_path.read_text(encoding="utf-8", errors="ignore")
    html_pages = len(re.findall(r'<div class="page">', html_source))
    expected = args.pages if args.pages is not None else (html_pages or None)
    report.add("HTML page divs present", html_pages >= 1, f"found {html_pages} .page blocks")

    chrome = find_chrome(args.chrome)
    if not chrome:
        report.add("Chrome available", False, "Chrome/Chromium not found")
        report.emit(html_path, pdf_path)
        return 1
    report.add("Chrome available", True, chrome)

    ok, evidence = export_pdf(html_path, pdf_path, chrome)
    report.add("PDF exported", ok, evidence)
    if not ok:
        report.emit(html_path, pdf_path)
        return 1

    pages, probe_evidence = probe_overflow(html_path, chrome)
    if pages is None:
        report.add("no page overflow", False, probe_evidence)
    else:
        def bad(p: dict) -> bool:
            return (p.get("overflowPx") or 0) > 0 or (p.get("boxOverflowPx") or 0) > 1
        overflows = [p for p in pages if bad(p)]
        detail = ", ".join(
            f"p{p['page']}:{p['overflowPx']}px/box{p.get('boxOverflowPx', 0)}px" for p in pages
        )
        report.add("no page overflow", not overflows,
                   f"overflows={len(overflows)} [{detail}]")
        # Also assert the probed page count matches expectations.
        if expected is not None:
            report.add("probed page count", len(pages) == expected,
                       f"probed {len(pages)} (expected {expected})")

    check_pdfinfo(pdf_path, expected, report)
    check_fonts(pdf_path, report)
    check_text(pdf_path, html_path, report, args.forbid)

    if args.screenshot and shutil.which("pdftoppm"):
        prefix = Path(args.screenshot).expanduser().resolve()
        prefix.parent.mkdir(parents=True, exist_ok=True)
        code, stdout, stderr = run([str(shutil.which("pdftoppm")), "-png", "-r", "110", str(pdf_path), str(prefix)])
        report.add("screenshot rendered", code == 0, stdout or stderr, required=False)

    report.emit(html_path, pdf_path)
    return 0 if report.ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
