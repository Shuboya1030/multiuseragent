import tempfile
from pathlib import Path
import unittest
from unittest.mock import patch

from .portable_cp63_handoff import prepare, verify_assets


class PortableCP63Tests(unittest.TestCase):
    def test_existing_workspace_is_preserved_before_any_material_or_capability_work(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            old_partial = root / "checkpoint-0000070-export.zip.part"
            old_partial.write_bytes(b"old-evidence")
            with patch("research.study4.v3.portable_cp63_handoff.verify_assets") as verify:
                with self.assertRaises(FileExistsError):
                    prepare(root / "absent-assets", root)
                verify.assert_not_called()
            self.assertEqual(old_partial.read_bytes(), b"old-evidence")

    def test_missing_assets_do_not_create_workspace(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            target = root / "fresh"
            with self.assertRaises(ValueError):
                prepare(root / "missing", target)
            self.assertFalse(target.exists())

    def test_different_exact_named_artifact_is_not_treated_as_a_recovery_point(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "checkpoint-0000063-export.zip").write_bytes(b"not-a-checkpoint")
            with self.assertRaises(ValueError):
                verify_assets(root)


if __name__ == "__main__":
    unittest.main()
