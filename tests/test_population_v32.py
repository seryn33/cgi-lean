"""Contrôler les exclusions sur les archives publiées, sans effectuer de tirage."""
import json
import unittest

from tools import rules_control_v31, rules_control_v32
from tools.rules_control_v29 import ROOT, key


class PopulationApresV31(unittest.TestCase):
    def test_exclusions(self):
        avant, _, _, _ = rules_control_v31.population()
        apres, empreintes, _, guide = rules_control_v32.population()
        self.assertEqual(guide, (ROOT / "data/rules_reading_guide_v7.txt").read_bytes())
        self.assertNotIn(rules_control_v31.V31.source, empreintes)
        self.assertTrue(all(avant[k] == valeur for k, valeur in apres.items()))
        exclues = set()
        for version in rules_control_v32.ARCHIVES:
            fichier = f"work_l4v{version}/correspondance_rang_regle.json"
            self.assertIn(fichier, empreintes)
            regles = json.loads((ROOT / fichier).read_bytes())["regles"]
            exclues.update(map(key, regles))
        self.assertEqual(len(exclues), 1080)
        self.assertTrue(exclues.isdisjoint(apres))
        dernier = ROOT / "work_l4v31bis/correspondance_rang_regle.json"
        archive = json.loads(dernier.read_bytes())
        self.assertEqual(len(avant), archive["eligibles"])
        self.assertEqual(len(apres), 16853)
        self.assertEqual(avant.keys() - apres.keys(), set(map(key, archive["regles"])))
        self.assertTrue(apres.keys() < avant.keys())
