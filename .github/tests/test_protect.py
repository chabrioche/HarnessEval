import tempfile
import unittest
from pathlib import Path

from harness_workbench import protect


class FingerprintTest(unittest.TestCase):
    def test_lists_the_files_that_changed(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            for name in ("same", "changed", "deleted"):
                (root / name).write_text("a")
            before = protect.fingerprints([root])
            (root / "changed").write_text("b")
            (root / "deleted").unlink()
            (root / "added").write_text("c")
            names = [Path(p).name for p in protect.changed(before, protect.fingerprints([root]))]
            self.assertEqual(names, ["added", "changed", "deleted"])

    def test_ignores_the_files_that_macos_adds(self):
        with tempfile.TemporaryDirectory() as folder:
            (Path(folder) / ".DS_Store").write_text("x")
            self.assertEqual(protect.fingerprints([folder]), {})

    def test_a_deleted_folder_is_a_change(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder) / "harness"
            root.mkdir()
            (root / "CLAUDE.md").write_text("a")
            before = protect.fingerprints([root])
            (root / "CLAUDE.md").unlink()
            root.rmdir()
            self.assertEqual(len(protect.changed(before, protect.fingerprints([root]))), 1)
