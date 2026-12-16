"""Rejouer les prédictions v6 et v7 de l’échantillon sans générer le corpus entier."""
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


class Precision(unittest.TestCase):
    def test_blind_sample(self):
        repo = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            for name in ("data", "tools", "results"):
                (root / name).mkdir()
            (root / "work_l4v7").symlink_to(repo / "work_l4v7", target_is_directory=True)
            for pattern in ("tools/rules*.py", "results/rules_model_cv.json",
                            "data/rules_model.json", "data/rules_reading_v7_blind*.jsonl"):
                for src in repo.glob(pattern):
                    shutil.copyfile(src, root / src.relative_to(repo))
            (root / "data/rules.json").write_text('[{"code":"cgi","basis":"lecture","kind":"taux"}]')
            subprocess.run([sys.executable, "-B", "tools/rules_precision.py"], cwd=root,
                           check=True, stdout=subprocess.DEVNULL)
            res = json.loads((root / "results/rules_precision.json").read_text())
            # Scores, intervalles, confusions et résultats par source du commit 4f8aafe.
            data = json.dumps(res["seed_31337"], ensure_ascii=False).encode()
            self.assertEqual(hashlib.sha256(data).hexdigest(),
                             "afb82cbe99ebcbf16f1d5db9b2e82df65a0ae048c0f0f7745d85b68a38696172")


if __name__ == "__main__":
    unittest.main()
