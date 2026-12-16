"""Conservation des mesures archivées et couverture des confusions, sans tirage."""
import json
import re
import unittest

from work_l4v30 import historique as hist


class Historique(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.lignes = hist.lectures()
        cls.synthese = hist.synthese()

    def test_rejeu_et_sources(self):
        attendu = json.loads((hist.RESULTS / "confusion_v12_v29.json").read_bytes())
        self.assertEqual(self.synthese, attendu)
        self.assertEqual(len(self.lignes), 960)
        self.assertEqual(len({r["cle"] for r in self.lignes}), 960)
        ancien = json.loads((hist.RESULTS / "rules_errors_v12_v28.json").read_bytes())
        ecarts = {(r["version"], r["rang"]): (r["initial"], r["lecteur"], r["alternative"])
                  for r in self.lignes if r["initial"] != r["lecteur"] and r["version"] != 29}
        self.assertEqual(ecarts, {(r["version"], r["rang"]): (r["initiale"], r["lecteur"], r["alternative"])
                                  for r in ancien["desaccords"]})
        self.assertEqual(ecarts[13, 59], ("NR", "CD", "NR"))
        self.assertEqual(self.synthese["fin"]["strict"], 702)
        self.assertEqual(self.synthese["alternatives"]["accord_compatible"], 773)

    def test_paires_et_matrice(self):
        paires = self.synthese["paires"]
        self.assertEqual(len(paires), 58)
        self.assertEqual(sum(p["n"] for p in paires), 258)
        self.assertEqual(sum(p["deux_admissibles"] for p in paires),
                         self.synthese["double_admissibilite"]["n"])
        self.assertEqual(sum(p["alternative_retrouve_initial"] for p in paires), 71)
        for p in paires:
            a, b = p["a"], p["b"]
            self.assertLess(a, b)
            self.assertEqual(p["n"], p["a_vers_b"] + p["b_vers_a"])
            self.assertEqual(p["a_vers_b"], sum(r["initial"] == a and r["lecteur"] == b for r in self.lignes))
            self.assertEqual(p["b_vers_a"], sum(r["initial"] == b and r["lecteur"] == a for r in self.lignes))

    def test_partition(self):
        macro = self.synthese["option_macroclasses"]
        self.assertTrue(5 <= len(macro["groupes"]) <= 7)
        self.assertCountEqual([c for g in macro["groupes"].values() for c in g], hist.CODES.keys())
        self.assertEqual(macro["strict"], 787)
        self.assertEqual(macro["strict"], sum(r["strict_macro"] for r in self.synthese["par_version"].values()))
        self.assertEqual(macro["gain"], sum(p["n"] for p in self.synthese["paires"]
                                           if hist.MACRO[p["a"]] == hist.MACRO[p["b"]]))

    def test_priorites(self):
        guide = (hist.ROOT / "data/rules_reading_guide_v7.txt").read_text(encoding="utf-8")
        self.assertLessEqual(len(guide), 15000)
        ordre = re.findall(r"^Q\d{2} ([A-Z]{2}) \|", guide, re.M)
        self.assertCountEqual(ordre, hist.CODES.keys())
        paires = []
        for ligne in guide.splitlines():
            if " > " in ligne:
                a, droite = ligne.split(" > ")
                for b in droite.split():
                    self.assertLess(ordre.index(a), ordre.index(b))
                    paires.append(tuple(sorted((a, b))))
        self.assertCountEqual(paires, [(p["a"], p["b"]) for p in self.synthese["paires"]])
