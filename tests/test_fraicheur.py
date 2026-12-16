"""Contrôles des dates d'effet, du rapprochement des signaux et du diff."""
from pathlib import Path
import sys
import unittest
from unittest.mock import patch
import xml.etree.ElementTree as ET

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from diff_fraicheur import comparer
from fraicheur import actives, identifier, identites
from legi import corps_xml
from legi_reader import en_vigueur
import refs


def version(ident, debut="2020-01-01", fin="2999-01-01", etat="VIGUEUR", liens=()):
    return dict(id=ident, debut=debut, fin=fin, etat=etat, liens=liens,
                texte="article 11", sha256="abc")


def signal(ident):
    return dict(id=ident, family="REF", kind="REF-01", code="cgi", article="10",
                stem="10", target_code="cgi", target="11", quote="article 11",
                screen="confirme_double")


def etat(date, versions, ids):
    base = {"cgi": {"10": versions}}
    return dict(date=date, fraicheur=date + "T19:00:00", actifs=actives(base, date),
                versions={("cgi", "10"): {v["id"]: v for v in versions}},
                defauts={i: signal(i) for i in ids})


class Fraicheur(unittest.TestCase):
    def test_dates(self):
        differee = version("id", "2026-11-23", "2026-12-01", "VIGUEUR_DIFF")
        self.assertFalse(en_vigueur(differee, "2026-11-22"))
        self.assertTrue(en_vigueur(differee, "2026-11-23"))
        self.assertFalse(en_vigueur(differee, "2026-12-01"))
        self.assertTrue(en_vigueur(version("id", etat="ABROGE_DIFF"), "2026-12-01"))
        self.assertFalse(en_vigueur(version("id", etat="ABROGE"), "2026-12-01"))
        fin = version("id", etat="ABROGE", fin="2027-01-01")
        self.assertTrue(en_vigueur(fin, "2026-12-13"))
        self.assertFalse(en_vigueur(fin, "2027-01-01"))

    def test_blocs(self):
        doc = ET.fromstring("<CONTENU><p>Le <b>1</b>er</p><p>alinéa<br/>suivant</p></CONTENU>")
        self.assertEqual(corps_xml(doc), "Le 1er\n\nalinéa\n\nsuivant")

    def test_citation_exacte(self):
        a = dict(code="cgi", stem="10", body="Sur le fondement de l'article 220 N.")
        with patch.object(refs, "lookup", side_effect=lambda c, d: "220" if d == "220" else None):
            self.assertEqual(refs.extract(a)[0]["tgt"], "220")
            a["citations"] = [["cgi", "220-N"]]
            r = refs.extract(a)[0]
            self.assertEqual((r["tgt"], r["status"]), ("220-N", "missing"))

    def test_multiplicite_et_ajout(self):
        historique = {cle: f["id"] for f, cle in identites([signal("x"), signal("y")])}
        lignes = [dict(signal(""), target="12"), signal(""), signal("")]
        identifier(lignes, historique)
        self.assertEqual([x["id"] for x in lignes[1:]], ["x", "y"])
        self.assertIsNone(lignes[0]["id_historique"])
        autre = [dict(signal(""), target="12")]
        identifier(autre, historique)
        self.assertEqual(autre[0]["id"], lignes[0]["id"])

    def test_acte_sur_successeur_et_suppression_technique(self):
        initial = etat("2026-11-08", [version("v1")], ["a"])
        lien = dict(sens="cible", type="MODIFIE", date="2026-11-19", numtexte="2026-1073")
        cloture = version("v1", fin="2026-11-23", etat="MODIFIE")
        suite = version("v2", "2026-11-23", liens=[lien])
        final = etat("2026-12-13", [cloture, suite], [])
        ligne = comparer(initial, final)["defauts"][0]
        self.assertEqual(ligne["statut"], "corrigé_depuis")
        self.assertEqual(ligne["version_legi"], "v2")
        self.assertEqual(ligne["texte_modificateur"], lien)
        self.assertEqual(ligne["date_effet"], "2026-11-23")
        self.assertEqual(comparer(initial, etat("2026-12-13", [], []))["defauts"][0]["statut"], "modifié")

    def test_abrogation(self):
        a = etat("2026-11-08", [version("v")], ["a"])
        lien = dict(sens="cible", type="ABROGE", date="2026-11-19")
        b = etat("2026-12-13", [version("v", fin="2026-11-23", etat="ABROGE", liens=[lien])], [])
        ligne = comparer(a, b)["defauts"][0]
        self.assertEqual(ligne["statut"], "corrigé_depuis")
        self.assertEqual(ligne["version_legi"], "v")
        self.assertIsNone(ligne["source_apres"])

    def test_signaux_et_compteurs(self):
        a = etat("2026-11-08", [version("v")], ["a", "b"])
        b = etat("2026-12-13", [version("v")], ["a", "b", "c"])
        b["defauts"]["b"]["screen"] = "rejete"
        stats = comparer(a, b)["compteurs"]
        self.assertEqual(stats["total"], {"inchangé": 1, "modifié": 1, "nouveau": 1, "corrigé_depuis": 0})
        self.assertEqual(stats["total"], stats["par_famille"]["REF"])
        self.assertEqual(stats["total"], stats["par_code"]["cgi"])
