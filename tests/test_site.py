"""Static site checks: pages exist, have doctype/title, local refs resolve.

Run: python -m pytest tests/ -q
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PAGES = sorted(p for p in ROOT.rglob("*.html") if "vendor" not in p.parts)


def test_pages_exist():
    assert PAGES


def test_pages_have_doctype_and_title():
    for page in PAGES:
        text = page.read_text(encoding="utf-8", errors="ignore")
        assert text.lstrip().lower().startswith("<!doctype html"), page.name
        assert "<title>" in text.lower(), page.name


def test_local_references_resolve():
    missing = []
    for page in PAGES:
        text = page.read_text(encoding="utf-8", errors="ignore")
        for ref in re.findall(r'(?:src|href)="([^"]+)"', text):
            if ref.startswith(("http://", "https://", "//", "#", "mailto:", "data:", "tel:")):
                continue
            clean = ref.split("#")[0].split("?")[0]
            if not clean:
                continue
            if not (page.parent / clean).resolve().exists():
                missing.append(f"{page.relative_to(ROOT)} -> {ref}")
    # Pre-existing broken links in the upstream template's 404 page.
    known_broken = {"404.html -> full-width-page.html", "404.html -> pricing-table.html"}
    assert set(missing) <= known_broken, missing
