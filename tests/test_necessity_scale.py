"""Tests for the deterministic NECESSITY_SCALE helpers."""

from __future__ import annotations

import unittest

from src.config import NECESSITY_SCALE, expand_necessity, necessity_criteria


class TestNecessityScale(unittest.TestCase):
    def test_has_five_ordered_levels(self) -> None:
        self.assertEqual(list(NECESSITY_SCALE.keys()), [1, 2, 3, 4, 5])
        self.assertEqual(NECESSITY_SCALE[1]["label"], "Indispensable")
        self.assertEqual(NECESSITY_SCALE[5]["label"], "Innecesario")
        for level, meta in NECESSITY_SCALE.items():
            self.assertIn("description", meta)
            self.assertIn("tone", meta)
            self.assertIn("color", meta)
            self.assertTrue(meta["description"])

    def test_necessity_criteria_matches_scale_order(self) -> None:
        criteria = necessity_criteria()
        self.assertEqual(len(criteria), 5)
        self.assertEqual(criteria[0], NECESSITY_SCALE[1]["description"])
        self.assertEqual(criteria[4], NECESSITY_SCALE[5]["description"])

    def test_expand_necessity_enriches_level(self) -> None:
        expanded = expand_necessity(4)
        assert expanded is not None
        self.assertEqual(expanded["necessity_level"], 4)
        self.assertEqual(expanded["necessity_label"], "Dispensable")
        self.assertEqual(expanded["necessity_tone"], "excessive")
        self.assertIn("restaurant", expanded["necessity_description"].lower())

    def test_expand_necessity_rejects_unknown(self) -> None:
        self.assertIsNone(expand_necessity(None))
        self.assertIsNone(expand_necessity(99))


if __name__ == "__main__":
    unittest.main()
