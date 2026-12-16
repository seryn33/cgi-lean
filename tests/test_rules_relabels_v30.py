"""Contrôles structurels v7 et bijection des clés, sans aucun tirage."""
import csv
from collections import Counter
import json
import re
import unittest

from tools.rules_direct import CODES, key
from tools.rules_control_v30 import population
from work_l4v30.appliquer import (AUTRES, BILAN, COUVERTURE, DIRECT, JOURNAL,
                                 annotations, base)
from work_l4v30.historique import COURT, lectures
from work_l4v30.mesure import GUIDE, verifier
from work_l4v30.procedure import QUESTION, parcours


def tableau(path):
    with path.open(encoding="utf-8") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def cle(r):
    return r["code"], r["stem"], int(r["unit"]), int(r["start"])


class Guide(unittest.TestCase):
    def test_questions(self):
        questions = dict((code, q) for q, code in re.findall(
            r"^(Q\d{2}) ([A-Z]{2}) \|", GUIDE.read_text(), re.M))
        self.assertEqual(questions, QUESTION)
        for attendu, extrait in (
            ("RT", "La valeur est déterminée en application de l'article 123."),
            ("RV", "Un décret fixe les montants."),
            ("CD", "Pour bénéficier du régime, l'usager produit une attestation."),
            ("EX", "Les titres sont exonérés à concurrence de la moitié de leur valeur."),
            ("FG", "Le report d'imposition prend fin le jour de la vente."),
            ("OB", "La déclaration mentionne les recettes."),
            ("DL", "La durée de l'exonération est portée à huit ans."),
            ("AS", "Le montant est égal au produit du taux par la surface."),
            ("EF", "Les régions peuvent percevoir la taxe."),
        ):
            with self.subTest(attendu=attendu):
                self.assertEqual(parcours(extrait, [extrait], 0, 0)[0].code, attendu)
        self.assertEqual(parcours("Autres cas.", ["Autres cas."], 0, 0), ())
        ps = ["Les entreprises sont tenues de fournir le relevé dès les seuils suivants :",
              "1° 500 euros pour le transport ;"]
        self.assertEqual(parcours(ps[1], ps, 1, 0)[0].code, "OB")

    def test_developpement(self):
        m = verifier()
        self.assertEqual(m["n"], 960)
        for nom in ("avant_precisions", "v7"):
            etape = m[nom]
            self.assertEqual(etape["n"], 258)
            self.assertEqual(etape["tranches"], sum(
                c["passe_initiale"] == c["passe_lecteur"] and "~" not in c["passe_lecteur"]
                for c in etape["cas"]))
        self.assertGreaterEqual(m["v7"]["tranches"] / 258, .9)

    def test_population_sans_selection(self):
        actives, empreintes, _, guide = population()
        anciennes = {r["cle"] for r in lectures()}
        lectures_directes = {k: row for k, (_, row) in base().items()}
        for ligne in DIRECT.read_bytes().splitlines():
            d = json.loads(ligne)
            lectures_directes[key(d)] = d
        self.assertEqual(guide, GUIDE.read_bytes())
        self.assertIn("work_l4v29/correspondance_rang_regle.json", empreintes)
        self.assertFalse(anciennes & actives.keys())
        self.assertEqual({k: r for k, (_, r) in actives.items()},
                         {k: r for k, r in lectures_directes.items()
                          if r["carries_rule"] and k not in anciennes})

    def test_journal(self):
        lignes, couverture = tableau(JOURNAL), tableau(COUVERTURE)
        decisions = annotations()
        bilan = json.loads(BILAN.read_bytes())
        self.assertEqual(len(couverture), 27879)
        self.assertEqual(len(set(map(cle, couverture))), len(couverture))
        self.assertEqual(len(lignes), bilan["changements"])
        self.assertEqual(len(set(map(cle, lignes))), len(lignes))
        self.assertEqual(Counter(l["avant"] + ">" + l["apres"] for l in lignes), bilan["transitions"])
        self.assertEqual(Counter(l["statut"] for l in couverture), bilan["par_statut"])
        trace = {cle(l): l for l in lignes if l["groupe"] != "élément"}
        self.assertEqual(set(trace), {cle(l) for l in couverture if l["avant"] != l["apres"]})
        for l in lignes:
            self.assertNotEqual(l["avant"], l["apres"])
            self.assertEqual(QUESTION[l["apres"]], l["question"])
            if l["groupe"] != "élément":
                self.assertEqual(decisions.pop(l["lot-n"]), (l["apres"], l["raison"], l["groupe"]))
        self.assertFalse(decisions)
        precedent = base()
        for fichier in (DIRECT, AUTRES):
            for d in map(json.loads, fichier.read_bytes().splitlines()):
                l = trace.pop(key(d))
                self.assertEqual(l["article"], d["article"])
                self.assertEqual(l["question"], d["question"])
                self.assertEqual(CODES[l["apres"]], d["read_kind"])
                if fichier == DIRECT:
                    lot, src = precedent[key(d)]
                    self.assertEqual(f"{lot}-{src['n']}", d["origine_v30"])
                    self.assertEqual(src["quote"], d["quote"])
                    self.assertEqual(l["avant"], COURT[src["read_kind"]])
                else:
                    self.assertEqual(l["avant"], COURT[d["avant"]])
        self.assertFalse(trace)
