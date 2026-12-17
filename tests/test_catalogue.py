"""Contrôles du catalogue livré, sans archive locale, navigateur ou accès distant."""
from collections import Counter
import csv
from datetime import date
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
LOT = ROOT / "results/fraicheur_20261213"
CAT = ROOT / "catalogue"
ARTICLE = "https://www.legifrance.gouv.fr/codes/article_lc/"


def lire(path):
    return json.loads(path.read_text(encoding="utf-8"))


def tableau(path):
    with path.open(encoding="utf-8", newline="") as flux:
        return list(csv.DictReader(flux))


class Catalogue(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.lignes = lire(CAT / "defauts.json")
        cls.relecture = lire(LOT.parent / "relecture_cibles_divergentes.json")
        cls.diff = {x["id"]: x for x in lire(LOT.parent / "diff_fraicheur_20261213.json")["defauts"]}
        cls.final = {x["id"]: x for x in lire(LOT / "confirmed.json")}
        cls.complement = lire(LOT.parent / "catalogue_legi_20261213.json")
        cls.html = (CAT / "index.html").read_text(encoding="utf-8")

    def test_population(self):
        attendus = {k for k, x in self.diff.items()
                    if any((x[champ] or "").startswith("confirme")
                           for champ in ("verdict_avant", "verdict_apres"))}
        ids = [r["id"] for r in self.lignes]
        self.assertEqual(len(ids), 273)
        self.assertEqual(ids, sorted(attendus))
        self.assertNotIn("REF-01-0193", ids)
        self.assertEqual({r["id"] for r in self.lignes if r["statut"] != "corrige_depuis"}, set(self.final))
        self.assertEqual(Counter(r["classe"] for r in self.lignes), dict(HIE=142, REF=127, TMP=3, LOG=1))
        self.assertEqual(Counter(r["statut"] for r in self.lignes),
                         dict(actif=208, vigueur_differee=53, corrige_depuis=8, ecarte=4))

    def test_relecture_et_versions(self):
        cas = self.relecture["cas"]
        index = {x["id"]: x for x in self.lignes}
        cgi = {"REF-01-" + n for n in "0128 0139 0141 0142 0143 0144 0145 0176".split()}
        self.assertEqual({i for i, t in cas.items() if t["decision"] == "maintenu"}, cgi)
        self.assertEqual({i for i, r in index.items() if r["statut"] == "ecarte"},
                         {"REF-01-0024", "REF-01-0059", "REF-01-0064", "REF-01-0164"})
        self.assertNotIn("HIE-01-0099", index)
        self.assertIsNone(cas["HIE-01-0099"]["theoreme"])
        self.assertIn("66 %", cas["REF-01-0064"]["contexte"])
        self.assertIsNone(index["REF-01-0064"]["cible"])
        self.assertEqual(index["REF-01-0139"]["debut_futur"], "2030-01-01")
        self.assertIn("reste à vérifier", index["REF-01-0165"]["classe_fr"])
        self.assertIn("annexe IV", index["REF-01-0165"]["portee_preuve"])
        for etat, nombre in (("initial", 10), ("final", 9)):
            lot = lire(LOT / f"controles_{etat}.json")
            jour = lot["etat"][:10]
            divergents = {m["id"]: m for m in lot["controle_xml"]
                          if m.get("cid_cite") != m.get("cid_attendu")}
            self.assertEqual(len(divergents), nombre)
            self.assertEqual(set(divergents), (cgi | {"HIE-01-0099", "REF-01-0164"}) -
                             ({"REF-01-0128"} if etat == "final" else set()))
            for i, m in divergents.items():
                c = cas[i]
                o = c["observations"][jour]
                self.assertEqual(c["classement"], "cible différente")
                self.assertIn(c["extrait"], c["passage_verifie"])
                if "précité" in c["passage_verifie"] or i == "HIE-01-0099":
                    self.assertIn("antecedent", c)
                self.assertEqual(c["cid_retenu"], m["cid_cite"])
                self.assertEqual(o["source"], m["source_id"])
                self.assertEqual(o["citations"][0]["id"], m["dila_citation_link"])
                self.assertEqual(o["version_citee_retrouvee"], i not in
                                 {"REF-01-0142", "REF-01-0143", "REF-01-0144", "REF-01-0145"})
                self.assertEqual(len(o["versions"][c["code_initial"]]), m["target_versions"])
                vs = o["versions"][c["code_retenu"]]
                self.assertEqual([v["id"] for v in vs if v["en_vigueur"]],
                                 [] if i in cgi else [c["version_retenue"]])
                if i in cgi:
                    self.assertEqual(index[i]["code_cible"], "cgi")
                    self.assertIn(index[i]["cible"], index[i]["description"])
                    self.assertIn("CGI", index[i]["description"])
                    dernier = max((v for v in vs if v["fin"] <= jour), key=lambda v: v["fin"])
                    self.assertEqual((dernier["etat"], dernier["id"]), ("ABROGE", index[i]["version_cible"]))
        self.assertEqual(len(cas["REF-01-0164"]["observations"]["2026-12-13"]["versions"]["JORFTEXT000000864438"]), 12)

    def test_derogation_2010(self):
        fiche = next(r for r in self.lignes if r["id"] == "REF-01-0024")
        self.assertEqual((fiche["classe"], fiche["classe_fr"], fiche["classe_en"]),
                         ("REF", "Signal écarté après relecture", "Finding excluded after review"))
        self.assertEqual((fiche["article_source"], fiche["version_source"], fiche["debut_source"]),
                         ("1640 B", "LEGIARTI000034596360", "2017-05-05"))
        self.assertEqual((fiche["cible"], fiche["version_cible"]), ("1609 bis", "LEGIARTI000006312331"))
        for preuve in ("au titre de l'année 2010", "31/03/2000", "01/01/2011 exclu", "ABROGE",
                       "2010-1657", "agent IA du projet", "15/12/2026", "sans lien LEGI explicite"):
            self.assertIn(preuve, fiche["description"])
        for motif in ("01/01/2010", "31/12/2010", "intervalle fourni", "hors de la preuve"):
            self.assertIn(motif, fiche["portee_preuve"])
        self.assertIn("Article du CGI en vigueur en 2010", self.html)

    def test_relecture_complementaire(self):
        index = {x["id"]: x for x in self.lignes}
        fiche = index["REF-01-0059"]
        self.assertEqual(fiche["version_source"], "LEGIARTI000053543390")
        self.assertIn("Aucun lien LEGI explicite", fiche["description"])
        self.assertIn("huit ans", fiche["description"])
        self.assertIn("intervalle", fiche["portee_preuve"])
        self.assertEqual(index["REF-01-0060"]["statut"], "vigueur_differee")
        self.assertIsNone(index["REF-01-0060"]["url_cible"])
        incertain = index["REF-01-0165"]
        self.assertEqual((incertain["statut"], incertain["code_cible"]), ("actif", "an4"))
        versions = self.relecture["cas"][incertain["id"]]["observations"]["2026-12-13"]["versions"]
        for code in ("JORFTEXT000000864438", "JORFTEXT000043965194"):
            article, = [v for v in versions[code] if v["en_vigueur"]]
            self.assertIn(article["id"], incertain["description"])
            self.assertIn(date.fromisoformat(article["debut"]).strftime("%d/%m/%Y"), incertain["description"])
        perime, = [v for v in versions["an4"] if v["etat"] == "PERIME"]
        self.assertIn(perime["id"], incertain["description"])
        self.assertIn(date.fromisoformat(perime["fin"]).strftime("%d/%m/%Y"), incertain["description"])
        self.assertIn("Gestion du fichier des comptes bancaires et assimilés", incertain["description"])
        for cas in (fiche, incertain):
            self.assertIn("fin non renseignée", cas["description"])
            self.assertNotIn("2999", cas["description"])
        legende = self.html.split('<form role="search"')[0]
        for ident in ("REF-01-0024", "REF-01-0059", "REF-01-0060", "REF-01-0165"):
            self.assertIn(ident, legende)
        for texte in (legende, incertain["description"]):
            self.assertIn("responsable du traitement", texte)
            self.assertIn("SIENA et FIU.net", texte)
            self.assertIn("reste indéterminé", texte)
            self.assertIn("en réserve", texte)

    def test_reserves(self):
        attendus = {"REF-01-0060": ("vigueur_differee", "DILA", "DILA"),
                    "REF-01-0165": ("actif", "article 2", "Article 2"),
                    **{i: ("actif", "01/01/2027", "1 January 2027") for i in ("HIE-01-0127", "HIE-01-0128")}}
        self.assertEqual({r["id"] for r in self.lignes if r["reserve"]}, set(attendus))
        for r in self.lignes:
            self.assertIs(r["reserve"], r["id"] in attendus)
            if r["reserve"]:
                statut, fr, en = attendus[r["id"]]
                self.assertEqual(r["statut"], statut)
                self.assertIn(fr, r["reserve_motif"])
                self.assertIn(en, r["reserve_motif_en"])
            else:
                self.assertIsNone(r["reserve_motif"])
                self.assertIsNone(r["reserve_motif_en"])

    def test_positions_et_balayage(self):
        from tools.catalogue_balayage import balayage, occurrences
        self.assertEqual(balayage(ROOT), self.relecture["balayage"])
        positions = {x["id"]: str(r["pos"]) for x, r in occurrences(LOT)}
        debuts = Counter((r["code"], r["article_source"], r["position"])
                         for r in self.lignes if r["position"] is not None)
        self.assertEqual(sum(debuts.values()), 261)
        self.assertEqual(sum(n for n in debuts.values() if n > 1), 45)
        self.assertEqual(debuts["lpf", "R*80 B-14", "750"], 8)
        for r in self.lignes:
            self.assertEqual(r["position"], positions.get(r["id"]))
        cles = {json.dumps({k:v for k,v in r.items() if k not in ("id", "theoreme")}, sort_keys=True) for r in self.lignes}
        self.assertEqual(len(cles), len(self.lignes))
        self.assertEqual([r["position"] for r in self.lignes if r["id"] in
                          {"REF-01-0142", "REF-01-0143", "REF-01-0144"}], ["546", "758", "1031"])

    def test_schema(self):
        schema = lire(CAT / "defauts.schema.json")
        Draft202012Validator.check_schema(schema)
        controle = Draft202012Validator(schema, format_checker=FormatChecker())
        controle.validate(self.lignes)
        reserve = next(r for r in self.lignes if r["reserve"])
        ordinaire = next(r for r in self.lignes if not r["reserve"])
        for modification in (dict(reserve=False), dict(reserve="true"),
                             dict(reserve_motif=None), dict(reserve_motif_en=" ")):
            self.assertFalse(controle.is_valid([{**reserve, **modification}]), modification)
        self.assertFalse(controle.is_valid([dict(ordinaire, reserve_motif="motif")]))
        for modification in (dict(extrait="x"*301), dict(date_constat="2026-02-31"),
                             dict(statut="corrige_depuis"), dict(url_source="http://example.org"),
                             dict(statut="vigueur_differee"), dict(theoreme=None), dict(autre=True)):
            self.assertFalse(controle.is_valid([{**self.lignes[0], **modification}]), modification)

    def test_versions_citations_et_liens(self):
        preuves = {k: lire(LOT / f"controles_{k}.json")["preuves"] for k in ("initial", "final")}
        for r in self.lignes:
            ident = r["id"]
            x = self.diff[ident]
            courant = ident in self.final
            jour = "2026-12-13" if courant else "2026-11-08"
            self.assertEqual(r["fraicheur"], "2026-12-13T21:27:49")
            self.assertEqual(r["date_constat"], jour)
            cas = self.relecture["cas"].get(ident, {})
            reclasse = cas.get("decision") == "maintenu"
            self.assertEqual((r["classe"], r["code"], r["article_source"], r["extrait"]),
                             ("HIE" if reclasse else x["famille"], x["code"], x["article"], x["citation"]))
            self.assertEqual(r["version_source"], x["source_apres" if courant else "source_avant"])
            self.assertEqual(r["url_source"], ARTICLE + r["version_source"] + "/" + jour)
            source = self.complement["sources"][r["version_source"]]
            self.assertEqual((r["debut_source"], r["fin_source"] or "2999-01-01", r["etat_source"]),
                             (source["debut"], source["fin"], source["etat"]))
            self.assertTrue(source["debut"] <= jour < source["fin"])
            if courant:
                self.assertEqual(self.final[ident]["source_sha256"], source["sha256"])
                self.assertEqual(self.final[ident]["quote"], r["extrait"])
            if r["classe"] in ("HIE", "REF"):
                controle = preuves["final" if courant else "initial"][ident]
                self.assertTrue(controle["quote_in_official_text"])
                if ident == "REF-01-0059":
                    self.assertEqual((x["cible"], cas["decision"]), ("1594", "sans changement"))
                    self.assertEqual((r["code_cible"], r["cible"], r["version_cible"], r["url_cible"]),
                                     ("cgi", "1594 I bis", "LEGIARTI000030783679", ARTICLE + "LEGIARTI000030783679"))
                elif reclasse or cas.get("decision") == "écarté":
                    self.assertEqual(r["code_cible"], cas["code_retenu"])
                    self.assertEqual(r["cible"], x["cible"] if r["code_cible"] else None)
                    self.assertEqual(r["version_cible"], cas["version_retenue"])
                    if reclasse:
                        attendu = self.final[ident]["legi_evidence"].split()[-1]
                        if r["cible"] in {"1649 quater E", "1649 quater H"}:
                            attendu += "/" + r["date_constat"]
                        self.assertEqual(r["url_cible"], attendu)
                else:
                    self.assertEqual((r["code_cible"], r["cible"]), (x["code_cible"], x["cible"]))
                    self.assertEqual(r["version_cible"], controle.get("id"))
                    attendu = controle.get("url")
                    if r["code_cible"] == "cgi" and r["cible"] in {"1649 quater E", "1649 quater H"}:
                        attendu += "/" + r["date_constat"]
                        self.assertNotEqual(r["url_cible"], r["url_future"])
                    elif ident == "REF-01-0053":
                        attendu += "/1979-07-01"
                    self.assertEqual(r["url_cible"], attendu)
                self.assertIsNone(r["url_cgi_associe"])
            elif r["classe"] == "TMP":
                self.assertEqual(r["cible"], self.final[ident]["date"])
                self.assertLess(date.fromisoformat(r["cible"]), date.fromisoformat(jour))
            else:
                self.assertEqual(r["extrait"], "articles " + r["cible"])
                self.assertEqual(r["url_cible"], ARTICLE + self.complement["bornes"]["164 L"])
            for champ, v in r.items():
                if champ == "url_cible" and ident == "REF-01-0164":
                    self.assertEqual(v, "https://www.legifrance.gouv.fr/loda/article_lc/LEGIARTI000042513755")
                elif champ.startswith("url_") and v and champ != "url_acte":
                    self.assertRegex(v, "^" + re.escape(ARTICLE) + r"LEGIARTI\d{12}(/\d{4}-\d{2}-\d{2})?$")

    def test_corrections_et_bornes(self):
        for r in self.lignes:
            x = self.diff[r["id"]]
            if r["statut"] == "corrige_depuis":
                self.assertEqual(r["date_effet_correction"], r["fin_source"])
                self.assertEqual(r["fin_source"], "2026-11-23")
                self.assertEqual(r["version_correction"], x["source_apres"] or x["source_avant"])
                url = ARTICLE + x["source_apres"] + "/2026-11-23" if x["source_apres"] else None
                self.assertEqual(r["url_correction"], url)
                self.assertEqual(r["acte_correcteur"], x["texte_modificateur"]["label"])
                self.assertEqual(r["article_acte"], "LEGIARTI000055121781")
                self.assertEqual(r["id_acte"], "JORFTEXT000055119451")
                self.assertEqual(r["url_acte"], "https://www.legifrance.gouv.fr/jorf/id/" + r["id_acte"])
                continue
            if r["statut"] == "ecarte":
                self.assertIsNone(r["debut_futur"])
                continue
            futurs = []
            for objet, code, num in (("source", r["code"], r["article_source"]),
                                     ("cible", r["code_cible"], r["cible"])):
                cle = re.sub(r"[\s-]+", "-", num.replace("*", "").replace("L. ", "L"))
                for v in self.complement["futurs"].get(code, {}).get(cle, []):
                    futurs.append((v["debut"], objet, v["id"]))
            self.assertEqual((r["debut_futur"], r["objet_futur"], r["version_future"]),
                             min(futurs, default=(None, None, None)))
            if futurs:
                self.assertGreater(r["debut_futur"], r["date_constat"])
                self.assertEqual(r["url_future"], ARTICLE + r["version_future"] + "/" + r["debut_futur"])
            self.assertEqual(r["statut"], "vigueur_differee" if r["fin_source"] or futurs else "actif")

    def test_preuves_importees(self):
        self.assertIn("import CgiLean.Catalogue", (ROOT / "CgiLean.lean").read_text().splitlines())
        texte = (ROOT / "CgiLean/Catalogue.lean").read_text(encoding="utf-8")
        self.assertIn("namespace CgiLean.Catalogue\n", texte)
        noms = re.findall(r"^theorem (\w+) :", texte, re.M)
        self.assertEqual(["CgiLean.Catalogue." + n for n in noms], [r["theoreme"] for r in self.lignes])
        self.assertEqual(len(set(noms)), len(self.lignes))
        self.assertEqual(texte.count(":= by decide +kernel"), len(noms))
        declarations = texte.split("\ntheorem ")[1:]
        for r, nom, declaration in zip(self.lignes, noms, declarations, strict=True):
            self.assertEqual(r["fichier_lean"], "CgiLean/Catalogue.lean")
            self.assertEqual(nom, r["id"].lower().replace("-", "_"))
            self.assertIn(f"-- {r['id']} | {r['version_source']} | {r['extrait']}\ntheorem {nom} :", texte)
            jour = r["date_constat"].replace("-", "")
            debut = r["debut_source"].replace("-", "")
            fin = (r["fin_source"] or "2999-01-01").replace("-", "")
            source = r["article_source"].replace("*", "").replace(" ", "-")
            self.assertIn(f'source {jour} {debut} {fin} .{r["code"]} "{source}"', declaration)
            if r["statut"] == "ecarte":
                self.assertNotIn("absent ", declaration)
                self.assertIn("Aucune absence", r["portee_preuve"])
                if r["id"] == "REF-01-0024":
                    for date in ("20100101", "20101231"):
                        self.assertIn(f"Nat.ble 20000331 {date} && Nat.blt {date} 20110101", declaration)
                elif r["id"] == "REF-01-0059":
                    for date in (debut, jour):
                        self.assertIn(f"Nat.ble 20150606 {date} && Nat.blt {date} 29990101", declaration)
            elif r["classe"] in ("HIE", "REF"):
                cible = re.sub(r"^([LRDA])\.\s*", r"\1", r["cible"]).replace("*", "").replace(" ", "-")
                self.assertIn(f'absent {jour} .{r["code_cible"]} "{cible}"', declaration)
            elif r["classe"] == "TMP":
                self.assertIn(f'Nat.blt {r["cible"].replace("-", "")} {jour}', declaration)
            else:
                self.assertIn("Nat.blt 'A'.toNat 'L'.toNat", declaration)
                self.assertIn(f'absent {jour} .an4 "164-A"', declaration)

    def test_csv_et_page(self):
        from tools.catalogue_csv import CHAMPS_CSV_JSON, lire_cells_csv
        csv_lu = [lire_cells_csv(r) for r in tableau(CAT / "defauts.csv")]
        self.assertEqual(csv_lu,
                         [{k: json.dumps(v) if k == "reserve" else v if k in CHAMPS_CSV_JSON else v or ""
                           for k, v in r.items()} for r in self.lignes])
        self.assertEqual(len(csv_lu[0]), 42)
        self.assertEqual(sum(r["substitution_legale"] is not None for r in self.lignes), 114)
        index = {r["id"]: r for r in self.lignes}
        self.assertEqual(index["REF-01-0069"]["version_cible"], "LEGIARTI000006302384")
        self.assertEqual(index["HIE-01-0080"]["version_cible"], "LEGIARTI000006309998")
        self.assertEqual(index["TMP-01-0014"]["fiche_liee"], "TMP-01-0015")
        self.assertEqual(index["TMP-01-0015"]["fiche_liee"], "TMP-01-0014")
        donnees = re.search(r'<script id="data" type="application/json">(.*?)</script>', self.html, re.S)
        self.assertEqual(json.loads(donnees[1]), self.lignes)
        self.assertNotRegex(self.html, r'(?i)<(?:link|img|iframe|object|embed)\b|<script[^>]+\bsrc=|@import|\bfetch\(')
        for chaine in ('id="classe"', 'id="statut"', 'id="code"', 'id="q"', 'id="sort"',
                       'id="reserve"', 'Réserves', 'Caveats', 'Motif de la réserve', 'Reason for the caveat',
                       'Recherche plein texte', 'Full-text search', 'utilisez les filtres', 'use the filters',
                       "Licence Ouverte 2.0", "DILA", "avis juridique", "viewport"):
            self.assertIn(chaine, self.html)
        document = (CAT / "SCHEMA.md").read_text(encoding="utf-8")
        for champ in self.lignes[0]:
            self.assertIn(f"`{champ}`", document)

    def test_reproductibilite(self):
        with tempfile.TemporaryDirectory() as tmp:
            for graine in ("7", "29"):
                dossier = Path(tmp) / graine
                subprocess.run([sys.executable, "-B", "tools/catalogue.py", "--sortie", str(dossier)],
                               cwd=ROOT, env=dict(os.environ, PYTHONHASHSEED=graine), check=True, capture_output=True)
                for nom in ("catalogue/defauts.csv", "catalogue/defauts.json", "catalogue/index.html",
                            "CgiLean/Catalogue.lean"):
                    self.assertEqual((dossier / nom).read_bytes(), (ROOT / nom).read_bytes(), nom)

    def test_echantillon(self):
        lignes = tableau(CAT / "echantillon.csv")
        self.assertEqual(list(lignes[0]), ["id", "statut_aujourdhui", "passage", "permalien",
                                            "date_consultation", "remarque"])
        ids = [r["id"] for r in lignes]
        self.assertEqual(len(ids), 30)
        self.assertEqual(len(set(ids)), 30)
        self.assertIn("REF-01-0024", ids)
        self.assertTrue(set(ids) <= {r["id"] for r in self.lignes})
        self.assertFalse(any(v for r in lignes for k, v in r.items() if k != "id"))
        # Empreinte de la sélection dans son ordre d'origine, LF après chaque ID.
        self.assertEqual(sha256(("\n".join(ids) + "\n").encode()).hexdigest(),
                         "13eb0a18ecc8a3a4d0fd1dd8e26fceaca6ab89e3d3b53dde41dbbbf3716e4827")


if __name__ == "__main__":
    unittest.main()
