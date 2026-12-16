"""Comparer l’analyse aux réponses brutes, aux clés et au cumul de la note."""
import json
import unittest

from tools.note import chiffres
from tools.note.controles import calculer
from tools.publication import controles
from work_l4v30 import historique
from work_l4v31bis import analyse


class AnalyseV31(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.doc = analyse.calculer()

    def test_arbitrages_et_alternatives(self):
        self.assertEqual(self.doc, json.loads(analyse.SORTIE.read_bytes()))
        brut = chiffres.lire("results/rules_control_v31.json")
        controles.verifier_analyse(brut, 31)
        lectures = historique.controle(31, "31bis")
        actifs, _, _, _ = analyse.population()
        for r in lectures:
            source = actifs[r["cle"]][1]
            self.assertEqual(historique.COURT[source["read_kind"]], r["initial"], r["rang"])
        ecarts = [r for r in lectures if r["initial"] != r["lecteur"]]
        for r, d in zip(ecarts, self.doc["desaccords"], strict=True):
            self.assertEqual((r["rang"], r["cle"]), (d["rang"], historique.key(d)))
            self.assertEqual(d["compatible"], r["alternative"] == r["initial"])
            self.assertEqual(d["verdict"] == "ambigu", "~" in d["type_selon_guide"])
            self.assertIn(d["confiance"], ("haute", "moyenne", "faible"))

    def test_comparaison_sans_reclassement(self):
        comparaison = self.doc["comparaison"]
        note = calculer(chiffres.ROOT)
        cumul = note["cumul_strict"]
        accord = comparaison["accord_strict_combine"]
        self.assertEqual(cumul["affichage"]["accord"], f'{accord["k"]}/{accord["n"]}')
        self.assertEqual([round(x/100, 3) for x in cumul["ic95"]], accord["ic95"])
        self.assertEqual(comparaison["rangs_revises_en_v31"], [])
        self.assertEqual(comparaison["revisions_v8"], 89)
        self.assertEqual(comparaison["paires_communes"], ["CD/OB"])
        for t in note["tirages"]:
            version = f'v{t["version"]}'
            paires = comparaison["paires_initial_lecteur_par_rang"]
            self.assertEqual(comparaison["causes"][version], t["causes"])
            for c in t["classes"]:
                paire = historique.COURT[c["reference"]] + "/" + historique.COURT[c["lecture"]]
                self.assertEqual(len(paires[paire][version]), c["n"])
