"""Tester les paramètres numériques et les durées rédigées en toutes lettres."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


class Normes(unittest.TestCase):
    def test_durees_et_nombres(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            for name in ("tools", "data"):
                (root / name).mkdir()
            for script in ("norms", "corpus"):
                name = Path("tools", script + ".py")
                shutil.copyfile(Path(__file__).resolve().parents[1] / name, root / name)
            body = "Texte neutre.\nun an\ndeux ans\ntrois journées\nun jour\ndeux jours\nun mois\nune année\nun année\ndix années\n٣ %\n1 234,50 €"
            a = dict(code="cgi", title="Essai", stem="a", body=body)
            (root / "data/corpus.json").write_text(json.dumps({"articles": [a]}))
            (root / "data/subdivs.json").write_text('{"cgi:a":[]}')
            subprocess.run([sys.executable, "-B", "tools/norms.py"], cwd=root,
                           check=True, stdout=subprocess.DEVNULL)
            rows = json.loads((root / "data/norms.json").read_text())
            self.assertEqual([p["text"] for r in rows for p in r["params"]],
                             ["deux ans", "un jour", "deux jours", "un mois",
                              "un année", "dix années", "٣ %", "1 234,50 €"])


if __name__ == "__main__":
    unittest.main()
