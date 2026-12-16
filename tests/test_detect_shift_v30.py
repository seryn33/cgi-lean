"""Contrôle du chargement v18 sur des lots fictifs, sans entraîner le modèle."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from work_l4v18 import detect_shift_v18 as detect


def ecrire(path, *rows):
    path.write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8")


class SurchargesV30(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory(dir=detect.ROOT)
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        scope = patch.object(detect, "ROOT", root)
        scope.start()
        self.addCleanup(scope.stop)
        self.data = root / "data"
        self.data.mkdir()
        self.rows = {}
        for lot in range(1, 76):
            row = dict(code="cgi", stem=str(lot), unit=2, start=4, article=str(lot),
                       quote="Texte commun", n=0, carries_rule=True, read_kind="effet")
            self.rows[lot] = row
            ecrire(self.data / f"rules_reading_direct_lot{lot:02}.jsonl", row)
        self.b3 = dict(self.rows[21], code="an1")
        ecrire(self.data / "rules_reading_direct_blind3_ref.jsonl", self.b3)
        self.surcharge = self.data / "rules_reading_direct_v30.jsonl"

    def test_application_par_cle_et_temoin_brut(self):
        temoin = self.data / "rules_reading_direct_lot21_avant_v17.jsonl"
        ecrire(temoin, self.rows[21])
        ecrire(self.surcharge, dict(self.rows[75], carries_rule=False, read_kind=None),
               dict(self.b3, read_kind="obligation"), dict(self.rows[21], read_kind="delai"))
        lots = detect.load_lots()
        self.assertEqual(len(lots), 75)
        self.assertNotIn("B3", lots)
        self.assertEqual(lots["01"], [self.rows[1]])
        self.assertEqual(detect.lab(lots["21"][0]), "delai")
        self.assertEqual(detect.lab(lots["75"][0]), "NR")
        self.assertEqual(detect.load(temoin), [self.rows[21]])

    def test_rejet_surcharges_invalides(self):
        ligne = dict(self.rows[21], read_kind="taux")
        for autre in (ligne, dict(ligne, start=3), dict(self.b3, n=1), dict(self.b3, quote="Autre texte"),
                      dict(self.rows[75], article="76"), dict(self.rows[75], read_kind="inconnu"),
                      dict(self.rows[75], carries_rule=False), dict(self.rows[75], read_kind=None)):
            with self.subTest(autre=autre):
                ecrire(self.surcharge, ligne, autre)
                with self.assertRaises(ValueError):
                    detect.load_lots()

    def test_rejet_cle_source_dupliquee(self):
        ecrire(self.surcharge)
        ecrire(self.data / "rules_reading_direct_lot75.jsonl", self.rows[21])
        with self.assertRaises(ValueError):
            detect.load_lots()
