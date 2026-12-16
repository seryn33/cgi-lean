"""Les filtres rapides doivent conserver les décomptes de la version initiale."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


class Statistiques(unittest.TestCase):
    def test_limites_et_couches(self):
        repo = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / "data").symlink_to(repo / "data", target_is_directory=True)
            (root / "tools").mkdir()
            for f in ("tools/build_stats.py", "tools/corpus.py", "lean-toolchain"):
                shutil.copyfile(repo / f, root / f)
            (root / "results").mkdir()
            for f in (repo / "results").glob("*.json"):
                if f.name != "build_stats.json":
                    (root / "results" / f.name).symlink_to(f)
            for layer in ("A", "B"):
                (root / "CgiLean" / layer).mkdir(parents=True)
            (root / "CgiLean/A/a.lean").write_text("theorem a\ntheorem b\n theorem c\n")
            (root / "CgiLean/B/b.lean").write_text(
                "theorem d\n`sorry` sorry sorryX\n`native_decide` native_decide\n")
            subprocess.run([sys.executable, "tools/build_stats.py"], cwd=root, check=True, capture_output=True)
            stats = json.loads((root / "results/build_stats.json").read_text())
            self.assertEqual(stats["theorems"], 3)
            self.assertEqual(stats["theorems_by_layer"], {"A": 2, "B": 1})
            self.assertEqual((stats["sorry"], stats["native_decide"]), (1, 1))


if __name__ == "__main__":
    unittest.main()
