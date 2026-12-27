#!/usr/bin/env python3
"""Regression checks for XSS-safe FAB rendering and page headers (build-index.py)."""
import pathlib
import re
import subprocess
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parent
BUILD = ROOT / "build-index.py"


def extract_js_const(name: str) -> str:
    src = BUILD.read_text(encoding="utf-8")
    pat = rf"^{name} = \"\"\"(.*?)\"\"\""
    m = re.search(pat, src, re.S | re.M)
    if not m:
        raise AssertionError(f"{name} not found in build-index.py")
    return m.group(1)


class TestSearchSecuritySource(unittest.TestCase):
    def test_fab_menu_uses_safe_dom(self):
        js = extract_js_const("JS")
        idx = js.find("getElementById('fabMenu')")
        self.assertGreater(idx, 0)
        fab = js[idx:]
        self.assertNotIn("menu.innerHTML", fab)
        self.assertIn("replaceChildren", fab)


class TestGeneratedOutput(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        subprocess.run(
            [sys.executable, str(BUILD)],
            check=True,
            cwd=ROOT,
            capture_output=True,
        )

    def test_csp_meta_present(self):
        html = (ROOT / "index.html").read_text(encoding="utf-8")
        self.assertIn("Content-Security-Policy", html)
        self.assertIn("referrer", html)

    def test_all_generated_pages_safe_fab_menu(self):
        for name in (
            "index.html",
            "news.html",
            "events.html",
            "vreme.html",
            "search.html",
            "assistants.html",
        ):
            path = ROOT / name
            if not path.is_file():
                continue
            html = path.read_text(encoding="utf-8")
            self.assertNotIn(
                "menu.innerHTML",
                html,
                msg="%s still uses menu.innerHTML" % name,
            )


if __name__ == "__main__":
    unittest.main()