"""Vérifie les fichiers Lint sans exécuter le générateur dans le dépôt."""
import hashlib
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
LINT = Path("CgiLean/Lint")
REPORT = Path("results/lint_lean_cases.json")
BLOCK = re.compile(rb"\(Nat\.add \(Nat\.shiftLeft (0x[0-9a-f]+) ([0-9]+)\) 0x([0-9a-f]+)\)")
# Fichiers *.lean de CgiLean/Lint au commit 4f8aafe, triés par nom.
ORIGINAL_SHA256 = "361b64d7495b1a90b86a421e6f60df063843d43d9f4ff046bca4e75e9a4ed7d2"


class LintLiteralsTest(unittest.TestCase):
    def test_exact_original_sources(self):
        def join_digits(match):
            high, shift, low = match.groups()
            self.assertEqual(int(shift), 4 * len(low))
            return high + low

        digest = hashlib.sha256()
        for path in sorted((ROOT / LINT).glob("*.lean")):
            data = path.read_bytes()
            self.assertIsNone(re.search(rb"0x[0-9a-f]{4097}", data), path.name)
            # Reconstituer les littéraux de l'intérieur vers l'extérieur.
            while True:
                data, count = BLOCK.subn(join_digits, data)
                if count == 0:
                    break
            digest.update(path.name.encode() + b"\0" + data + b"\0")
        self.assertEqual(digest.hexdigest(), ORIGINAL_SHA256)

    def test_regeneration(self):
        with tempfile.TemporaryDirectory() as directory:
            tmp = Path(directory)
            for name in ("tools", "data", "CgiLean", "results"):
                (tmp / name).mkdir()
            script = "tools/gen_lint_lean.py"
            for name in (script, "tools/corpus.py", "data/lf2026_apply.json"):
                shutil.copyfile(ROOT / name, tmp / name)
            subprocess.run([sys.executable, "-B", script], cwd=tmp, check=True)
            expected = {p.name for p in (ROOT / LINT).glob("*.lean")}
            self.assertEqual({p.name for p in (tmp / LINT).glob("*.lean")}, expected)
            for path in [REPORT, *(LINT / name for name in expected)]:
                self.assertTrue((tmp / path).read_bytes() == (ROOT / path).read_bytes(), path)


if __name__ == "__main__":
    unittest.main()
