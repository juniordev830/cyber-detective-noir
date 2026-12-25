import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from casebook import CaseFile, demo_case
from detective_cli import run
from investigation import Clue


class SaveIntegrityTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.path = Path(self.directory.name) / "case.json"

    def cli(self, *args):
        return run(["--save", str(self.path), *args])

    def test_ambiguous_and_invalid_save_rejected_without_writes(self):
        normal = json.dumps(demo_case().to_dict())
        for raw in (
            normal.replace('"version": 1', '"version": 2, "version": 1', 1),
            normal.replace('"version": 1', '"ignored": NaN, "version": 1', 1),
            normal.replace('"culprit": "technician"', '"culprit": []'),
            '{"nested":' + '[' * 1500 + '0' + ']' * 1500 + '}',
        ):
            with self.subTest(raw=raw[:60]):
                self.path.write_text(raw, encoding="utf-8")
                before = self.path.read_bytes()
                code, msg = self.cli("inspect", "camera", "alley")
                self.assertEqual(code, 2, msg)
                self.assertEqual(self.path.read_bytes(), before)

    @unittest.skipUnless(hasattr(os, "mkfifo"), "POSIX FIFO")
    def test_fifo_does_not_block(self):
        os.mkfifo(self.path)
        process = subprocess.run(
            [sys.executable, "detective_cli.py", "--save", str(self.path), "status"],
            capture_output=True, timeout=2,
        )
        self.assertEqual(process.returncode, 2)

    def test_new_cannot_replace_existing_created_during_save(self):
        original = demo_case()
        original.inspect("camera", "alley")
        original.save(self.path)
        before = self.path.read_bytes()
        with self.assertRaises(FileExistsError):
            demo_case().save(self.path, exclusive=True)
        self.assertEqual(self.path.read_bytes(), before)

    def test_control_text_rejected(self):
        for value in ("A\x1bB", "A\x9bB", "A\u202eB", "A\ud800B"):
            with self.assertRaises(ValueError):
                Clue("fake", value, "somewhere")

    def test_mutation_lock_preserves_progress_and_is_not_removed(self):
        from save_io import save_transaction
        demo_case().save(self.path)
        lock = self.path.with_name("case.json.lock")
        before = self.path.read_bytes()
        with save_transaction(self.path):
            process = subprocess.run(
                [sys.executable, "detective_cli.py", "--save", str(self.path),
                 "inspect", "camera", "alley"], capture_output=True, timeout=5,
            )
            self.assertEqual(process.returncode, 2)
            self.assertIn(b"save busy", process.stdout)
            self.assertTrue(lock.exists())
            self.assertEqual(self.path.read_bytes(), before)
        self.assertFalse(lock.exists())
        self.assertEqual(self.cli("inspect", "camera", "alley")[0], 0)
        self.assertEqual(self.cli("inspect", "badge", "alley")[0], 0)
        self.assertEqual(CaseFile.load(self.path).progress()["found"], 2)

    def test_save_lock_released_on_failure(self):
        demo_case().save(self.path)
        before = self.path.read_bytes()
        self.assertEqual(self.cli("inspect", "logs", "office")[0], 2)
        self.assertFalse(self.path.with_name("case.json.lock").exists())
        self.assertEqual(self.path.read_bytes(), before)

    def test_regular_symlink_read_allowed_but_mutation_refused(self):
        original = self.path.with_name("original.json")
        demo_case().save(original)
        try:
            self.path.symlink_to(original)
        except OSError:
            self.skipTest("symbolic links unavailable")
        original_bytes = original.read_bytes()
        self.assertEqual(self.cli("status")[0], 0)
        self.assertEqual(self.cli("inspect", "camera", "alley")[0], 2)
        self.assertEqual(self.cli("new")[0], 2)
        self.assertTrue(self.path.is_symlink())
        self.assertEqual(original.read_bytes(), original_bytes)
