"""Contrôle ENF-13 sur une archive miniature, sans les données de production."""
from contextlib import redirect_stderr, redirect_stdout
import glob
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
import xml.etree.ElementTree as ET

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import second_check as check


class SecondCheck(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.base = self.root / "global"
        (self.root / "data").mkdir()
        self.cgi = self.base / check.CID["cgi"] / "article"
        self.other = self.base / "autre" / check.CID["cibs"] / "article"

    def xml(self, directory, ident, num, state="VIGUEUR", date="2020", body="", links="", end="2999-01-01"):
        directory.mkdir(parents=True, exist_ok=True)
        path = directory / f"LEGIARTI{ident}.xml"
        path.write_text(
            f"<ARTICLE><META_ARTICLE><NUM>{num}</NUM><ETAT>{state}</ETAT>"
            f"<DATE_DEBUT>{date}</DATE_DEBUT><DATE_FIN>{end}</DATE_FIN></META_ARTICLE>"
            f"<LIENS>{links}</LIENS>"
            f"<BLOC_TEXTUEL><CONTENU>{body}</CONTENU></BLOC_TEXTUEL></ARTICLE>")
        return path

    def test_equivalence_glob_et_priorite_des_doublons(self):
        self.xml(self.base / "avant" / check.CID["cgi"] / "article", "1", "3")
        self.xml(self.cgi, "1", "4")
        self.xml(self.cgi / "sous", "2", "5")
        self.xml(self.cgi / "sous" / check.CID["cgi"] / "article", "1", "6")
        self.xml(self.cgi / ".cache", "3", "7")
        self.xml(self.base / ".cache" / check.CID["cgi"] / "article", "4", "8")
        self.xml(self.cgi.parent / "autre", "5", "9")
        winner = self.xml(self.other, "2", "10")
        self.xml(self.root / "externe", "6", "11")
        (self.cgi / "lien").symlink_to(self.root / "externe", target_is_directory=True)
        reference = {}
        for cid in check.CID.values():
            pattern = self.base / "**" / cid / "article" / "**" / "LEGIARTI*.xml"
            for path in glob.glob(str(pattern), recursive=True):
                reference[Path(path).stem] = path
        paths = check.article_files(self.base)
        self.assertEqual(list(paths.items()), list(reference.items()))
        self.assertEqual(paths["LEGIARTI2"], str(winner))
        self.assertEqual(set(paths), {"LEGIARTI1", "LEGIARTI2", "LEGIARTI6"})

    def test_rapport_et_liens_hors_code(self):
        # Même date et état, l'identifiant départage les deux versions de la source.
        self.xml(self.cgi, "Z", "1", body="İ jusqu'au 31 décembre 2024", links=(
            '<LIEN typelien="CITATION" sens="cible" num="2" id="ignore"/>'
            '<LIEN typelien="CITATION" sens="source" num="2" id="LEGIARTI9"/>'))
        self.xml(self.cgi, "A", "1")
        self.xml(self.cgi, "B", "2", "VIGUEUR_DIFF", "2026-11-09")
        self.xml(self.cgi, "C", "2", "ABROGE")
        self.xml(self.cgi, "D", "3", "VIGUEUR_DIFF", "2026-11-08")
        self.xml(self.other, "9", "8")
        # Le code cibs n'est lu que par le lien, jamais parcouru en entier.
        self.xml(self.other, "bad", "99").write_text("<")
        faults = [dict(id=i, screen="confirme_officiel", code="cgi", article="1",
                       target_code="cgi", target=target, kind=kind)
                  for i, (kind, target) in enumerate(
                      [("REF-01", "2.*"), ("HIE-01", "3"), ("TXT-02", None), ("TMP-01", None)])]
        (self.root / "data/faults_verdicts.json").write_text(json.dumps(faults))
        with patch.object(check, "ROOT", self.root), \
                redirect_stdout(io.StringIO()):
            check.main(self.base)
        rows = [dict(id=i, method="CITATION DILA + XML brut") for i in range(4)]
        rows[0].update(target_versions=2, target_live=False, dila_citation_link="LEGIARTI9",
                       cited_version_state="VIGUEUR", agree=False)
        rows[1].update(target_versions=1, target_live=True, dila_citation_link=None, agree=False)
        for row in rows[2:]:
            row["agree"] = True
        expected = "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows)
        self.assertEqual((self.root / "data/second_check.jsonl").read_bytes(), expected.encode())

    def verifier_renvoi(self, code, num, texte, liens, date="2026-12-13"):
        self.xml(self.base / check.CID[code] / "article", "S", "1", body=texte, links=liens)
        f = dict(id="REF-01-test", screen="confirme_officiel", kind="REF-01", code=code,
                 article="1", target_code=code, target=num)
        (self.root / "data/faults_verdicts.json").write_text(json.dumps([f]))
        journal = io.StringIO()
        with redirect_stdout(io.StringIO()), redirect_stderr(journal):
            alertes = check.main(self.base, root=self.root, date=date)
        self.assertEqual(alertes, [json.loads(l) for l in journal.getvalue().splitlines()])
        return json.loads((self.root / "data/second_check.jsonl").read_text()), alertes

    def test_arrete_date_hors_index_signale_meme_sans_date_de_controle(self):
        for date in ("2026-12-13", None):
            with self.subTest(date=date):
                mesure, alertes = self.verifier_renvoi(
                    "an4", "4", "(1) Arrêté du 14 juin 1982, art. 4",
                    '<LIEN typelien="CITATION" sens="source" num="4" '
                    'cidtexte="JORFTEXT000000864438" id="LEGIARTI000006327130"/>', date)
                self.assertTrue(mesure["agree"])  # Mesure historique conservée.
                self.assertEqual(alertes, [dict(
                    id="REF-01-test", statut="à relire", date=date, source_id="LEGIARTIS",
                    cid_attendu=check.CID["an4"], cid_cite="JORFTEXT000000864438",
                    dila_citation_link="LEGIARTI000006327130", version_dans_index=False,
                    lien_retenu=True)])

    def test_annexe_citant_implicitement_le_cgi(self):
        self.xml(self.cgi, "C", "1649 quater H", "MODIFIE", end="2023-01-01")
        mesure, alertes = self.verifier_renvoi(
            "an2", "1649 quater H", "au sens de l’article 1649 quater H",
            '<LIEN typelien="CITATION" sens="source" num="1649 quater H" '
            f'cidtexte="{check.CID["cgi"]}" id="LEGIARTIC"/>')
        self.assertTrue(mesure["agree"])
        self.assertEqual(mesure["cited_version_state"], "MODIFIE")
        alerte, = alertes
        self.assertTrue(alerte["version_dans_index"])
        self.assertEqual(alerte["statut"], "à relire")
        self.assertEqual(alerte["cid_cite"], check.CID["cgi"])
        self.assertEqual(alerte["cid_attendu"], check.CID["an2"])

    def test_lien_concordant_et_homonyme(self):
        concordant = ('<LIEN typelien="CITATION" sens="source" num="9" '
                      f'cidtexte="{check.CID["an4"]}" id="LEGIARTIA"/>')
        autre = ('<LIEN typelien="CITATION" sens="source" num="9" '
                 f'cidtexte="{check.CID["an3"]}" id="LEGIARTIB"/>')
        mesure, alertes = self.verifier_renvoi("an4", "9", "article 9", concordant)
        self.assertEqual(alertes, [])
        avec_homonyme, alertes = self.verifier_renvoi("an4", "9", "article 9", autre + concordant)
        self.assertEqual(avec_homonyme, mesure)
        alerte, = alertes
        self.assertFalse(alerte["lien_retenu"])
        self.assertEqual(alerte["cid_cite"], check.CID["an3"])

    def test_xml_invalide_du_code_interroge(self):
        self.xml(self.cgi, "bad", "0").write_text("<")
        with self.assertRaises(ET.ParseError):
            check.version_index(check.article_files(self.base), [dict(code="cgi", kind="TXT-02")], self.base)


if __name__ == "__main__":
    unittest.main()
