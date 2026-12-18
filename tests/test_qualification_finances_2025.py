"""Consistency of public documentary assessments with the catalogue."""
from collections import Counter
import csv
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
RES = "residu_sans_reprise_etablie"
UND = "indetermine"
ACTS = {"11": ("JORFARTI000051168072", 35, 3),
        "26": ("JORFARTI000051168473", 5, 0),
        "110": ("JORFARTI000051169051", 1, 0)}
LEG = "https://www.legifrance.gouv.fr/"


def rows(path):
    with path.open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


class QualificationFinances2025(unittest.TestCase):
    def test_table(self):
        data = rows(DOCS / "qualification-loi-finances-2025.csv")
        index = {x["id"]: x for x in rows(ROOT / "catalogue/defauts.csv")}
        self.assertEqual(len(data), 44)
        self.assertEqual(len({x["id"] for x in data}), 44)
        counts = Counter()
        for row in data:
            with self.subTest(id=row["id"]):
                ref = index[row["id"]]
                for field, column in (("statut_catalogue", "statut"),
                                      ("version_source", "version_source"),
                                      ("version_cible", "version_cible"),
                                      ("position", "position")):
                    self.assertEqual(row[field], ref[column])
                art = row["article_loi_2025_127"]
                self.assertIn(row["qualification_axe_B"], (RES, UND))
                counts[art, row["qualification_axe_B"]] += 1
                self.assertEqual(row["permalien_acte"], LEG + "jorf/article_jo/" + ACTS[art][0])
                for role in ("source", "cible"):
                    url = row["permalien_" + role]
                    self.assertTrue(url.startswith(LEG))
                    self.assertIn(row["version_" + role], url.split("/"))
                    if ref["url_" + role]:
                        self.assertEqual(url, ref["url_" + role])
                for url in filter(None, row["permalien_complement"].split(" ; ")):
                    self.assertRegex(url, r"^https://www\.(?:legifrance\.gouv\.fr|impots\.gouv\.fr)/[^\s]+$")
        self.assertEqual(counts, Counter({(a, RES if i == 0 else UND): n
                                          for a, (_, *pair) in ACTS.items()
                                          for i, n in enumerate(pair) if n}))
        for name in ("QUALIFICATION-LOI-FINANCES-2025.md", "QUALIFICATION-FINANCE-LAW-2025.md"):
            doc = (DOCS / name).read_text(encoding="utf-8")
            table = re.findall(r"^\|[^|]+\| \[Art\. (\d+)\]\(([^)]+)\) \| (\d+) \| (\d+) \| (\d+) \|$", doc, re.M)
            self.assertEqual(table, [(a, LEG + "jorf/article_jo/" + ident,
                                      str(r+u), str(r), str(u)) for a, (ident,r,u) in ACTS.items()])
            self.assertRegex(doc, r"(?m)^\| Total \| \| 44 \| 41 \| 3 \|$")
