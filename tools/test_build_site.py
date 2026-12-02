#!/usr/bin/env python3
"""Safety tests for static-site assembly."""

from __future__ import annotations

import unittest

from build_site import SOURCE, safe_destination


class BuildBoundaryTests(unittest.TestCase):
    def test_build_output_cannot_overlap_public_source(self) -> None:
        with self.assertRaises(ValueError):
            safe_destination(SOURCE)


if __name__ == "__main__":
    unittest.main()
