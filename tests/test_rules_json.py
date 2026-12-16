"""Les deux fichiers du typage conservent le format de json.dump, sans saut de ligne."""
import io
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


class JsonRegles(unittest.TestCase):
    def test_utf8(self):
        repo = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            for name in ("data", "tools", "results"):
                (root / name).mkdir()
            for pattern in ("tools/*.py", "results/rules_model_cv.json", "data/rules_model.json"):
                for src in repo.glob(pattern):
                    shutil.copyfile(src, root / src.relative_to(repo))
            article = dict(stem="9999", code="cgi", title='Épreuve "A"',
                           body="Le taux est fixé à 10 % du revenu.\n| été | 100 € |")
            (root / "data/corpus.json").write_text(json.dumps(dict(articles=[article])))
            subprocess.run([sys.executable, "-B", "tools/rules.py"], cwd=root,
                           check=True, stdout=subprocess.DEVNULL)
            for name in ("rules", "units"):
                data = (root / f"data/{name}.json").read_bytes()
                rows = json.loads(data)
                self.assertEqual(len(rows), 2)
                self.assertEqual(rows[0]["article"], article["title"])
                ref = io.StringIO()
                json.dump(rows, ref, ensure_ascii=False)
                self.assertEqual(data, ref.getvalue().encode())


if __name__ == "__main__":
    unittest.main()
