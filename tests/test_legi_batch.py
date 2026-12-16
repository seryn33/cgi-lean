"""Contrôle du lot et des commandes isolées sur un corpus artificiel."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools.legi_reader import load_articles, shared_articles

STEPS = ("legi_check", "verdicts", "lint_lf2026", "lf_apply", "lf_trace", "lf_l7_reading", "txt03")


class LegiBatchTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.data = self.root / "data"
        self.data.mkdir()
        self.source = self.data / "legi_articles.json"
        version = dict(num="1", id="A", debut="2026-03-01", fin="2999-01-01",
                       etat="VIGUEUR", texte="İci. ;",
                       liens=[dict(numtexte="2026-103", num="5", sens="source", type="CREATION"),
                              dict(numtexte="2026-103", num="6", sens="cible", type="MODIFIE")])
        self.source.write_text(json.dumps({"cgi": {"1": [version]}, "cibs": {}, "lpf": {}}))

    def test_scoped_snapshot(self):
        with self.assertRaises(RuntimeError):
            with shared_articles(self.root):
                data = load_articles(self.root)
                private = load_articles(self.root, private_versions=True)
                private["cgi"]["1"][0]["_lien_source"] = True
                self.assertNotIn("_lien_source", data["cgi"]["1"][0])
                self.source.write_text("{}")
                self.assertIs(load_articles(self.root), data)
                raise RuntimeError("interruption du lot")
        self.assertEqual(load_articles(self.root), {})
        with shared_articles(self.root):
            self.assertEqual(load_articles(self.root), {})
        self.source.write_text('{"cgi": {}}')
        with shared_articles(self.root):
            self.assertEqual(load_articles(self.root), {"cgi": {}})

    def test_batch_matches_standalone(self):
        tools = self.root / "tools"
        tools.mkdir()
        (self.root / "results").mkdir()
        for name in (*STEPS, "legi_batch", "legi_reader", "refs", "corpus"):
            shutil.copyfile(ROOT / "tools" / f"{name}.py", tools / f"{name}.py")
        article = dict(code="cgi", title="1", stem="1", body="İci. ;", status="inForce")
        (self.data / "corpus.json").write_text(json.dumps({"articles": [article]}))
        (self.data / "faults.json").write_text(json.dumps([
            dict(id="TXT-02-1", kind="TXT-02", code="cgi", article="1")]))
        (self.data / "verdicts_lecture1.jsonl").write_text("")
        (self.data / "lf2026_instructions.json").write_text(json.dumps([
            dict(lf=lf, code="cgi", article="1", op="create") for lf in ("5", "6")]))

        def run(root, name):
            return subprocess.check_output([sys.executable, "-B", f"tools/{name}.py"], cwd=root)

        def files(root):
            return {p.relative_to(root): p.read_bytes() for d in ("data", "results")
                    for p in (root / d).iterdir()}

        with tempfile.TemporaryDirectory() as tmp:
            single = shutil.copytree(self.root, Path(tmp) / "single")
            expected = b"".join(run(single, name) for name in STEPS)
            self.assertEqual(run(self.root, "legi_batch"), expected)
            self.assertEqual(files(self.root), files(single))
        rows = json.loads((self.data / "lf2026_apply.json").read_text())
        self.assertTrue(rows[0]["lien_source"])
        self.assertEqual(rows[0]["lf"], "5+6")


if __name__ == "__main__":
    unittest.main()
