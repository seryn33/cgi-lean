"""Contrôle du choix glouton lorsque certaines opérations sont différées."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


class Distances(unittest.TestCase):
    def test_decisions(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            for name in ("data", "results", "tools"):
                (root / name).mkdir()
            for script in (Path(__file__).resolve().parents[1] / "tools").glob("*.py"):
                shutil.copyfile(script, root / "tools" / script.name)
            data = root / "data"
            (data / "corpus.json").write_text('{"articles": []}')
            v0 = dict(texte="alpha beta gamma", debut="2025", fin="2026-01-02", id="a", etat="MODIFIE", liens=[])
            v1 = dict(texte="un beta trois", debut=v0["fin"], fin="2999", id="b", etat="VIGUEUR",
                      liens=[dict(numtexte="2026-103", sens="cible", num="1")])
            (data / "legi_articles.json").write_text(json.dumps({"cgi": {"1": [v0, v1]}}))
            ops = [dict(code="cgi", article="1", lf="1", op="replace", a=a, b=b)
                   for a, b in [("alpha", "un"), ("beta", "deux"), ("gamma", "trois")]]
            (data / "lf2026_instructions.json").write_text(json.dumps(ops))
            subprocess.run([sys.executable, "tools/lf_apply.py"], check=True, cwd=root, capture_output=True)
            row, = json.loads((data / "lf2026_apply.json").read_text())
            self.assertEqual(row["deferred_ops"], 1)
            self.assertEqual(row["subs"], [["remplacement", 0, "alpha", "un"], ["remplacement", 8, "gamma", "trois"]])
            self.assertIn("différée", row["apply_log"][1])


if __name__ == "__main__":
    unittest.main()
