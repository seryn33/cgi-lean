"""Contrôle v30 sur les seuls lots fictifs créés dans le dossier du test."""
import json
import unittest

if __package__:
    from . import test_rules_control_v29 as base
else:
    import test_rules_control_v29 as base


class ControleV30(base.ControleV29):
    version = 30
    guide = 7
    archives = [*base.ARCHIVES, "29"]
    fichiers = (*base.ControleV29.fichiers, "rules_control_v30.py")
    references = {"1": "CD", "76": "AS"}

    def setUp(self):
        super().setUp()
        self.archive = self.root / "work_l4v29/correspondance_rang_regle.json"
        self.override = self.data / "rules_reading_direct_v30.jsonl"
        lot = json.loads((self.data / "rules_reading_direct_lot01.jsonl").read_text().splitlines()[0])
        b3 = json.loads((self.data / "rules_reading_direct_v29_ref.jsonl").read_text())
        self.override.write_text(json.dumps(dict(lot, read_kind="condition")) + "\n" +
                                 json.dumps(dict(b3, read_kind="assiette")) + "\n")

    def test_exclusion_archive_v29(self):
        # Les 960 anciennes clés seraient toutes éligibles sans les exclusions.
        before = set(self.root.iterdir())
        private = self.draw(private="-")
        self.assertEqual(set(self.root.iterdir()) - before, {self.root / "enonce"})
        mapping = json.loads(private)
        self.assertEqual(mapping["eligibles"], 76)
        for path in (self.archive, self.override, self.source):
            self.assertIn(str(path.relative_to(self.root)), mapping["empreintes"])
        rows = json.loads(self.archive.read_text())["regles"]
        old = json.loads((self.root / "work_l4v28/correspondance_rang_regle.json").read_text())
        for invalid in (rows[:-1], [rows[1], *rows[1:]], [old["regles"][0], *rows[1:]]):
            self.archive.write_text(json.dumps(dict(regles=invalid)))
            self.assertEqual(self.draw("autre", "-", ok=False), "")
            self.assertFalse((self.root / "autre").exists())

    def test_integrite_surcharges(self):
        a, b = map(json.loads, self.override.read_text().splitlines())
        for invalid in (a, dict(b, n=100), dict(b, article="8"), dict(b, quote="Autre texte.")):
            self.override.write_text(json.dumps(a) + "\n" + json.dumps(invalid) + "\n")
            self.assertEqual(self.draw(private="-", ok=False), "")
            self.assertFalse((self.root / "enonce").exists())


if __name__ == "__main__":
    unittest.main()
