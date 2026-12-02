#!/usr/bin/env python3
"""Readability contracts for the static website typography."""

from __future__ import annotations

import re
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
PUBLIC = ROOT / "public"
MINIMUM_TEXT_SIZE_PX = 10.0

BLOCK_PATTERN = re.compile(r"([^{}]+)\{([^{}]*)\}")
STYLE_PATTERN = re.compile(r"<style[^>]*>(.*?)</style>", re.IGNORECASE | re.DOTALL)
PIXEL_FONT_PATTERN = re.compile(
    r"(?:font-size\s*:\s*|font\s*:\s*)(\d+(?:\.\d+)?)px",
    re.IGNORECASE,
)


def violations_in(name: str, css: str) -> list[str]:
    found: list[str] = []
    for raw_selector, declarations in BLOCK_PATTERN.findall(css):
        selector = raw_selector.strip()
        for value in PIXEL_FONT_PATTERN.findall(declarations):
            size = float(value)
            if size < MINIMUM_TEXT_SIZE_PX:
                found.append(f"{name}: {selector} uses {size:g}px")
    return found


class TypographyContractTests(unittest.TestCase):
    def test_website_text_never_drops_below_readability_floor(self) -> None:
        violations: list[str] = []

        for stylesheet in sorted(PUBLIC.rglob("*.css")):
            violations += violations_in(
                stylesheet.name, stylesheet.read_text(encoding="utf-8")
            )
        for page in sorted(PUBLIC.rglob("*.html")):
            for block in STYLE_PATTERN.findall(page.read_text(encoding="utf-8")):
                violations += violations_in(page.name, block)

        self.assertEqual(
            violations,
            [],
            "Website text must remain at least 10px. "
            f"Violations: {violations}",
        )


if __name__ == "__main__":
    unittest.main()
