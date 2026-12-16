"""Contrôles croisés du lot E2 livré, indépendants du lecteur des archives."""
from collections import Counter
import csv
import hashlib
import json
from pathlib import Path
import re
import sys
import unittest

RESULTATS = Path(__file__).resolve().parents[1] / "results"
LOT = RESULTATS / "fraicheur_20261213"
DATE = "2026-12-13T21:27:49"
sys.path.insert(0, str(RESULTATS.parent / "tools"))
import reconstruire
from diff_fraicheur import page


def charger(nom):
    return json.loads((LOT / nom).read_text(encoding="utf-8"))


class SortiesDatees(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.diff = charger("../diff_fraicheur_20261213.json")
        cls.lignes = cls.diff["defauts"]
        cls.bilan = charger("bilan.json")

    def test_archives_et_dates(self):
        archives = charger("archives.json")
        self.assertEqual(archives["fraicheur"], DATE)
        noms = [a["nom"] for a in archives["archives"]]
        self.assertEqual(len(noms), 40)
        self.assertEqual(noms[1:], sorted(set(noms[1:])))
        self.assertEqual(noms[-1], "LEGI_20261213-212749.tar.gz")
        stock = 0
        for archive in archives["archives"]:
            self.assertRegex(archive["sha256"], r"^[0-9a-f]{64}$")
            stock += archive["ajouts"] - archive["suppressions"]
            self.assertEqual(stock, archive["articles"])
        self.assertEqual(stock, self.bilan["final"]["xml"])

    def test_compteurs_et_csv(self):
        with (RESULTATS / "diff_fraicheur_20261213.csv").open(newline="", encoding="utf-8") as f:
            lignes = list(csv.DictReader(f))
        self.assertEqual(len(lignes), len({x["id"] for x in self.lignes}))
        for x, y in zip(lignes, self.lignes, strict=True):
            for champ in ("id", "statut", "code", "date_effet", "fraicheur"):
                self.assertEqual(x[champ], y[champ])
                self.assertTrue(x[champ])
            self.assertEqual(x["fraicheur"], DATE)
        for etat, champ in (("initial", "verdict_avant"), ("final", "verdict_apres")):
            self.assertEqual(sum(bool(x[champ]) for x in lignes), self.bilan[etat]["candidats"])
            self.assertEqual(sum(x[champ].startswith("confirme") for x in lignes), self.bilan[etat]["confirmes"])
        for champ in ("famille", "code"):
            par_cle = self.diff["compteurs"]["par_" + champ]
            self.assertEqual(set(par_cle), {x[champ] for x in lignes})
            for k, comptes in par_cle.items():
                self.assertEqual(Counter(comptes), Counter(x["statut"] for x in lignes if x[champ] == k))

    def test_cas_decret(self):
        attendus = {"T04": ("LEGIARTI000051762558", "220 quater", "LEGIARTI000055125024"),
                    "T08": ("LEGIARTI000006298592", "244 quater M", None),
                    "T16": ("LEGIARTI000032362648", "220 N", None)}
        cas = {x["cas"]: x for x in self.lignes if x["cas"]}
        self.assertEqual(cas.keys(), attendus.keys())
        controles = charger("controles_initial.json")
        xml = {x["id"]: x for x in controles["controle_xml"]}
        for k, attendu in attendus.items():
            x = cas[k]
            self.assertEqual((x["source_avant"], x["cible"], x["source_apres"]), attendu)
            self.assertEqual(x["statut"], "corrigé_depuis")
            self.assertIn("LEGI_20261123-213608.tar.gz", x["increments_source"])
            self.assertEqual(x["date_effet_changement"], "2026-11-23")
            self.assertEqual(x["texte_modificateur"]["cid"], "JORFTEXT000055119451")
            self.assertTrue(xml[x["id"]]["agree"])
            self.assertEqual(xml[x["id"]]["source_id"], attendu[0])
            self.assertTrue(controles["preuves"][x["id"]]["quote_in_official_text"])

    def test_historique_et_preuves(self):
        initial = charger("../faults.json")
        self.assertEqual({x["id"] for x in self.bilan["correspondance"]}, {x["id"] for x in initial})
        actifs = {x["id"] for x in charger("confirmed.json")}
        self.assertTrue({x["id"] for x in initial if x["screen"].startswith("confirme")} <= actifs)
        modules = sorted((LOT / "lean/CgiLean/F").glob("Proved*.lean"))
        ids = [ident for p in modules for ident in re.findall(r'id := "([^"]+)"', p.read_text())]
        self.assertEqual(ids, [x["id"] for x in charger("proved.json")])
        self.assertEqual(len(actifs.intersection(ids)), self.bilan["final"]["confirmes_prouves"])

    def test_deux_rejeux(self):
        a, b = [(RESULTATS / f"sha256_fraicheur_20261213_{lettre}.txt").read_bytes() for lettre in "ab"]
        self.assertEqual(a, b)
        attendus = reconstruire.references_fraicheur()
        for ligne in a.decode().splitlines():
            valeur, path = ligne.split("  ", 1)
            if valeur != attendus[Path(path)]:
                self.assertEqual(Path(path), reconstruire.PAGE_BILAN)
                historique = page(self.diff, self.bilan["initial"], self.bilan["final"], avec_relecture=False)
                self.assertEqual(hashlib.sha256(historique.encode()).hexdigest(), valeur)
            with (RESULTATS / path).open("rb") as f:
                self.assertEqual(hashlib.file_digest(f, "sha256").hexdigest(), attendus[Path(path)], path)

    def test_legende_relecture(self):
        rendu = page(self.diff, self.bilan["initial"], self.bilan["final"])
        self.assertEqual(rendu.encode(), (LOT / "index.html").read_bytes())
        self.assertIn('href="../../catalogue/defauts.csv"', rendu)
        note = "titre généré par le détecteur, pas une qualification juridique ; voir le statut dans le catalogue"
        entete, legende = rendu.split("<h2>", 1)
        self.assertIn(note, entete.split('href="confirmed.csv"')[0])
        self.assertIn(note, legende.split("<table>")[0])
        with (RESULTATS.parent / "catalogue/defauts.csv").open(newline="", encoding="utf-8") as f:
            catalogue = list(csv.DictReader(f))
        retenus = {r["id"] for r in catalogue if r["statut"] in {"actif", "vigueur_differee"}}
        ecartes = {r["id"] for r in catalogue if r["statut"] == "ecarte"}
        with (LOT / "confirmed.csv").open(newline="", encoding="utf-8") as f:
            confirmes = {r["id"] for r in csv.DictReader(f)}
        self.assertEqual(retenus | ecartes, confirmes)
        for texte in (f"{len(confirmes)} défauts confirmés avant relecture", f"{len(retenus)} sont retenus",
                      f"écarté {len(ecartes)} cas", "statut", "actif", "vigueur_differee", *ecartes):
            self.assertIn(texte, rendu.split('href="confirmed.csv"')[0])
