"""Rejoue l'export complet sur quelques lignes dans un répertoire temporaire."""
from contextlib import closing
import io
import json
from pathlib import Path
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from zipfile import ZipFile


class Export(unittest.TestCase):
    def test_octets_json_et_jsonl(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            tools, data, out = root / "tools", root / "data", root / "results"
            for path in (tools, data, out):
                path.mkdir()
            source = Path(__file__).resolve().parents[1] / "tools"
            for name in ("export.py", "corpus.py"):
                shutil.copyfile(source / name, tools / name)
            rows = [
                dict(family="famille", kind="TXT-02", basis="proved", screen="confirme",
                     quote='İ, € « texte »\n"cité" 🧾', detail={"é": [True, None, -0.5]}),
                dict(family="famille", kind="REF-01", basis="proved", screen="confirme",
                     quote="barre \\ et tabulation\t", detail={}),
            ]
            (data / "faults_final.json").write_text(json.dumps(rows))
            (data / "inputs.lock.json").write_text('{"france_law_commit": "abc"}')
            for name in ("lexifina_flags", "refs", "norms", "lint_lf2026_findings",
                         "lint_lf2026_verdicts", "lf2026_instructions", "lf2026_apply",
                         "rules", "units"):
                (data / f"{name}.json").write_text('[{"clé": 1}]')
            (data / "rules_sample_reading.jsonl").write_text("{}\n")
            (out / "calc_params.json").write_text("[]")
            subprocess.run([sys.executable, "-B", "tools/export.py"], cwd=root,
                           check=True, stdout=subprocess.DEVNULL)
            for name, records in (("faults", rows), ("refs", [{"clé": 1}]), ("mechanical", [])):
                with self.subTest(name=name):
                    reference = io.StringIO()
                    json.dump(records, reference, ensure_ascii=False)
                    lines = "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in records)
                    self.assertEqual((out / f"{name}.json").read_bytes(), reference.getvalue().encode())
                    self.assertEqual((out / f"{name}.jsonl").read_bytes(), lines.encode())
            self.assertEqual((out / "by-family/famille.jsonl").read_bytes(),
                             (out / "faults.jsonl").read_bytes())
            self.assertFalse((out / "by-family/famille.json").exists())

    def test_fraicheur_isolee_reproductible(self):
        stamp = "2026-12-13T21:27:49"
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            tools, data, out = root / "tools", root / "data", root / "results"
            tools.mkdir()
            data.mkdir()
            for name in ("export.py", "corpus.py"):
                shutil.copyfile(Path(__file__).resolve().parents[1] / "tools" / name, tools / name)
            fault = dict(family="REF", kind="REF-01", code="cgi", article="1", basis="proved")
            rows = [
                dict(fault, id="a", screen="confirme_double"),
                dict(fault, id="b", screen="rejete", verdict_reason="hors périmètre"),
                dict(fault, id="c", screen="incertain"),
                dict(fault, id="d", screen="anomalie_base", basis="official"),
                dict(fault, id="e", screen="rejete", basis="mechanical", verdict_reason="écarté"),
            ]
            (data / "faults_final.json").write_text(json.dumps(rows))
            (data / "refs.json").write_text('[{"src": "1"}]')

            def export():
                subprocess.run([sys.executable, "-B", "tools/export.py", "--fraicheur", stamp],
                               cwd=root, check=True, stdout=subprocess.DEVNULL)
                return {p.relative_to(out): p.read_bytes() for p in out.rglob("*") if p.is_file()}

            files = export()
            self.assertEqual(files, export())
            for name, ids in dict(faults="abcde", proved="ac", confirmed="a", mechanical="e",
                                  rejected="be", anomalies_base="d").items():
                records = json.loads((out / f"{name}.json").read_text())
                self.assertEqual([r["id"] for r in records], list(ids))
                self.assertTrue(all(r["horodatage"] == stamp for r in records))
            self.assertEqual((out / "by-family/REF.csv").read_bytes(), (out / "faults.csv").read_bytes())
            with closing(sqlite3.connect(out / "faults.sqlite")) as db:
                for table in ("faults", "refs", "summary"):
                    self.assertEqual(db.execute(f"SELECT DISTINCT horodatage FROM {table}").fetchall(), [(stamp,)])
            with ZipFile(out / "faults.xlsx") as workbook:
                self.assertIn(stamp.encode(), workbook.read("docProps/core.xml"))
                self.assertIn(stamp.encode(), workbook.read("xl/sharedStrings.xml"))
            mention = (out / "MENTION.txt").read_text()
            for term in (stamp, "LEGI", "DILA", "e43e5b33f9", "Licence Ouverte", "LICENSE", "LICENSE-DATA"):
                self.assertIn(term, mention)


if __name__ == "__main__":
    unittest.main()
