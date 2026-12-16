"""Contrôle les dates des deux sorties de verdicts.py sans corpus externe."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


class ExportDateFin(unittest.TestCase):
    def test_preuve_et_motif(self):
        with tempfile.TemporaryDirectory() as tmp:
            scripts, data = Path(tmp) / "tools", Path(tmp) / "data"
            scripts.mkdir()
            data.mkdir()
            for name in ("corpus.py", "refs.py", "legi_reader.py", "verdicts.py"):
                shutil.copyfile(Path(__file__).with_name(name), scripts / name)
            versions = {
                "cgi": {"2": [
                    dict(id="V1", etat="PERIME", debut="2002-03-31", fin="2003-08-31"),
                    dict(id="V2", etat="VIGUEUR_DIFF", debut="2028-01-01", fin="2999-01-01"),
                ]},
                "lpf": {"303": [
                    dict(id="V3", etat="ABROGE", debut="2010-02-01", fin="2015-06-30"),
                ]},
            }
            faults = [dict(id=kind, kind=kind, code="cgi", article="1", target_code="cgi",
                           target=num, quote=f"article {num}") for kind, num in (("REF-01", "2"), ("HIE-01", "303"))]
            for name, value in {"corpus": {"articles": []}, "legi_articles": versions,
                                "legi_evidence": {}, "faults": faults}.items():
                (data / f"{name}.json").write_text(json.dumps(value))
            (data / "verdicts_lecture1.jsonl").touch()
            subprocess.run([sys.executable, "-IB", scripts / "verdicts.py"], cwd=tmp,
                           check=True, stdout=subprocess.DEVNULL)
            verdicts = [json.loads(line) for line in (data / "verdicts.jsonl").read_text().splitlines()]
            rows = json.loads((data / "faults_verdicts.json").read_text())
            base = "https://www.legifrance.gouv.fr/codes/article_lc/"
            expected = {
                "REF-01": (f"PERIME 2003-08-31 {base}V1", "LEGI : CGI 2 périmé depuis le 31/03/2002"
                           " ; seule une version future au 01/01/2028 existe."),
                "HIE-01": (f"ABROGE 2015-06-30 {base}V3", "Absent de CGI ; dans LPF (code visé"
                           " implicitement) l'article est abrogé depuis le 01/02/2010."),
            }
            for output, reason in ((verdicts, "reason"), (rows, "verdict_reason")):
                self.assertCountEqual([r["id"] for r in output], expected.keys())
                for row in output:
                    with self.subTest(output=reason, case=row["id"]):
                        proof, motif = expected[row["id"]]
                        self.assertEqual(row[reason], motif)
                        self.assertEqual(row["legi_evidence"], proof)


if __name__ == "__main__":
    unittest.main()
