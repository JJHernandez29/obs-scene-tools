"""Exercise the CLI in temporary directories without touching an OBS profile."""

from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from PIL import Image


SCRIPT = Path(__file__).resolve().parents[1] / "build_stream_package.py"


class PackageTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)

    def invoke(self, *args):
        return subprocess.run(
            [sys.executable, str(SCRIPT), *args],
            cwd=self.root, capture_output=True, text=True, timeout=60,
        )

    def test_default_is_a_dry_run(self):
        result = self.invoke()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Dry run", result.stdout)
        self.assertEqual(list(self.root.iterdir()), [])

    def test_build_and_prevent_overwrite(self):
        result = self.invoke("--build", "--label", "STUDIO")
        self.assertEqual(result.returncode, 0, result.stderr)
        output = self.root / "build"
        self.assertEqual(len(list(output.glob("*.css"))), 4)
        self.assertEqual(len(list(output.glob("*.html"))), 3)
        images = list(output.glob("*.png"))
        self.assertEqual(len(images), 5)
        for file in images:
            with Image.open(file) as image:
                self.assertEqual(image.size, (2560, 1440))
                image.verify()
        original = (output / "starting.png").read_bytes()
        self.assertNotEqual(self.invoke("--build").returncode, 0)
        self.assertEqual((output / "starting.png").read_bytes(), original)

    def test_invalid_label_writes_nothing(self):
        self.assertNotEqual(self.invoke("--build", "--label", "???").returncode, 0)
        self.assertEqual(list(self.root.iterdir()), [])
