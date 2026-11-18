"""Tests for CSV tools and WORKDIR path confinement."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from src.tools import PathEscapeError, read_csv_movements, resolve_workdir_path


class TestWorkdirConfinement(unittest.TestCase):
    def setUp(self) -> None:
        self._tmpdir = tempfile.TemporaryDirectory()
        self.workdir = Path(self._tmpdir.name).resolve()
        (self.workdir / "expenses_log.csv").write_text(
            "date,concept,amount\n2026-06-01,Nómina mensual,+1350.00\n",
            encoding="utf-8",
        )
        (self.workdir / "nested").mkdir()
        (self.workdir / "nested" / "ok.csv").write_text(
            "date,concept,amount\n2026-06-02,Café,-3.50\n",
            encoding="utf-8",
        )

    def tearDown(self) -> None:
        self._tmpdir.cleanup()

    def test_relative_path_inside_workdir_resolves(self) -> None:
        resolved = resolve_workdir_path("expenses_log.csv", workdir=self.workdir)
        self.assertEqual(resolved, self.workdir / "expenses_log.csv")

    def test_nested_relative_path_allowed(self) -> None:
        resolved = resolve_workdir_path("nested/ok.csv", workdir=self.workdir)
        self.assertTrue(resolved.is_file())

    def test_workdir_plus_parent_traversal_rejected(self) -> None:
        with self.assertRaises(PathEscapeError):
            resolve_workdir_path("../etc/passwd", workdir=self.workdir)

    def test_deep_traversal_rejected(self) -> None:
        with self.assertRaises(PathEscapeError):
            resolve_workdir_path("../../etc/passwd", workdir=self.workdir)

    def test_absolute_external_path_rejected(self) -> None:
        with self.assertRaises(PathEscapeError):
            resolve_workdir_path("/etc/passwd", workdir=self.workdir)

    def test_absolute_path_inside_workdir_allowed(self) -> None:
        inside = str(self.workdir / "expenses_log.csv")
        resolved = resolve_workdir_path(inside, workdir=self.workdir)
        self.assertEqual(resolved, self.workdir / "expenses_log.csv")


class TestReadCsvMovements(unittest.TestCase):
    def setUp(self) -> None:
        self._tmpdir = tempfile.TemporaryDirectory()
        self.workdir = Path(self._tmpdir.name).resolve()
        (self.workdir / "expenses_log.csv").write_text(
            "date,concept,amount\n"
            "2026-06-01,Nómina mensual,+1350.00\n"
            "2026-06-02,Alquiler habitación,-700.00\n",
            encoding="utf-8",
        )

    def tearDown(self) -> None:
        self._tmpdir.cleanup()

    def test_reads_signed_amounts(self) -> None:
        rows = read_csv_movements("expenses_log.csv", workdir=self.workdir)
        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[0]["amount"], 1350.0)
        self.assertEqual(rows[1]["amount"], -700.0)
        self.assertEqual(rows[0]["concept"], "Nómina mensual")

    def test_missing_file_raises(self) -> None:
        with self.assertRaises(FileNotFoundError):
            read_csv_movements("missing.csv", workdir=self.workdir)

    def test_traversal_rejected_before_read(self) -> None:
        with self.assertRaises(PathEscapeError):
            read_csv_movements("../secret.csv", workdir=self.workdir)


if __name__ == "__main__":
    unittest.main()
