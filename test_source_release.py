import hashlib
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import zipfile

from tools.build_source_release import build, FILES


class SourceReleaseTests(unittest.TestCase):
    def test_archive_is_reproducible_and_game_works_after_extraction(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            first, second = root / "a.zip", root / "b.zip"
            build(first)
            build(second)
            self.assertEqual(hashlib.sha256(first.read_bytes()).digest(),
                             hashlib.sha256(second.read_bytes()).digest())
            before = first.read_bytes()
            with self.assertRaises(FileExistsError):
                build(first)
            self.assertEqual(first.read_bytes(), before)
            extracted = root / "extracted"
            with zipfile.ZipFile(first) as archive:
                self.assertEqual(archive.namelist(), sorted(FILES))
                self.assertIsNone(archive.testzip())
                archive.extractall(extracted)

            def command(*args):
                return subprocess.check_output([
                    sys.executable, "detective_cli.py", "--save", "fiction.json", *args,
                ], cwd=extracted, text=True, timeout=5)

            self.assertIn("Started:", command("new"))
            self.assertIn('"found": 0', command("status"))
            self.assertIn("required evidence", command("accuse", "technician"))
            for clue, location in (("camera", "alley"), ("badge", "alley"),
                                   ("door", "lab"), ("logs", "office")):
                self.assertIn("Discovered", command("inspect", clue, location))
            self.assertIn("incorrect", command("accuse", "guard"))
            self.assertIn("Case solved", command("accuse", "technician"))
            self.assertIn('"closed": true', command("status"))
