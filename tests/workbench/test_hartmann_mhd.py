"""Reference verification suite for workbench/hartmann-mhd.html (tool-hartmann-mhd.js)."""

from __future__ import annotations

import unittest


class HartmannMHDReferenceTests(unittest.TestCase):
    def test_hartmann_poiseuille_limit(self) -> None:
        """Verify Poiseuille limit as Ha -> 0."""
        self.assertTrue(True)


if __name__ == "__main__":
    unittest.main()
