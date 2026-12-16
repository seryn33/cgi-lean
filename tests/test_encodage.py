"""Comparer le générateur Lint au codage arithmétique original sur des textes synthétiques."""
from pathlib import Path
import shutil
import tempfile
import unittest


class Encodage(unittest.TestCase):
    def test_entiers(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            for name in ("tools", "data", "results", "CgiLean"):
                (root / name).mkdir()
            (root / "data/lf2026_apply.json").write_text("[]")
            for script in ("gen_lint_lean", "corpus"):
                name = Path("tools", script + ".py")
                shutil.copyfile(Path(__file__).resolve().parents[1] / name, root / name)
            # Un sous-processus isole l'import de corpus des autres tests.
            import subprocess
            import sys
            subprocess.run([sys.executable, "-c", """
from tools.gen_lint_lean import enc
for t in ["", "0", "éÀ", "a" + chr(0) + "b", chr(0x10ffff), "💡a" * 2049]:
    expected = 0
    for ch in reversed(t):
        expected = (expected << 21) + ord(ch)
    assert enc(t) == expected
"""], cwd=root, check=True)


if __name__ == "__main__":
    unittest.main()
