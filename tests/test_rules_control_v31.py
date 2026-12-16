"""Contrôle v31 dans une copie minimale, sur des textes et des archives fictifs."""
import json
import unittest

if __package__:
    from . import test_rules_control_v30 as base
else:
    import test_rules_control_v30 as base


class ControleV31(base.ControleV30):
    version = 31
    guide = 8
    archives = [*base.ControleV30.archives, "30"]
    fichiers = (*base.ControleV30.fichiers, "rules_control_v31.py")

    def setUp(self):
        super().setUp()
        guide = self.root / "work_l4v31bis/controle_aveugle" / self.copie
        guide.parent.mkdir(parents=True)
        self.source = self.source.rename(guide)

    def test_exclusion_archive_v30(self):
        archive = self.root / "work_l4v30/correspondance_rang_regle.json"
        mapping = json.loads(self.draw(private="-"))
        self.assertEqual(len(self.archives) * 60, 1020)
        self.assertEqual(mapping["eligibles"], 76)
        self.assertEqual(mapping["composition"], {"CGI": 45, "annexes": 15})
        self.assertTrue(all(int(r["article"]) <= 76 for r in mapping["regles"]))
        for path in (archive, self.override, self.source):
            self.assertIn(str(path.relative_to(self.root)), mapping["empreintes"])
        rows = json.loads(archive.read_text())["regles"]
        old = json.loads(self.archive.read_text())["regles"]
        for invalid in (rows[:-1], [rows[1], *rows[1:]], [old[0], *rows[1:]]):
            archive.write_text(json.dumps(dict(regles=invalid)))
            self.assertEqual(self.draw("autre", "-", ok=False), "")
            self.assertFalse((self.root / "autre").exists())
