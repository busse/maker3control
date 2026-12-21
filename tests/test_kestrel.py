"""Verify the published Kestrel patterns without touching the working tree."""
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from xml.etree import ElementTree

KIT = Path(__file__).resolve().parents[1] / "examples" / "kestrel"


class KestrelTests(unittest.TestCase):
    def test_rebuild(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "reference").mkdir()
            for script in ("build.py", "preview.py"):
                shutil.copy(KIT / script, root)
                subprocess.run([sys.executable, script], cwd=root, check=True)
            patterns = sorted(KIT.glob("0*.svg"))
            self.assertEqual(len(patterns), 4)
            for path in patterns + sorted((KIT / "reference").glob("*.svg")):
                output = root / path.relative_to(KIT)
                self.assertEqual(output.read_text(), path.read_text(), path.name)
                ElementTree.parse(output)
            for path, count in zip(patterns, (11, 36, 0, 12)):
                layers = ElementTree.parse(path).getroot()
                self.assertEqual(layers[0].get("id"), "CUT")
                self.assertEqual(len(layers), 2 if count else 1)
                if count:
                    self.assertEqual(layers[1].get("id"), "SCORE")
                    self.assertEqual(layers[1].get("d").count("M"), count)
