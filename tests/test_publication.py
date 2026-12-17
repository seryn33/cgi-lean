import zlib
"""Vérifier le refus des données sensibles sans conserver de valeur utilisable."""
import contextlib
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import zipfile

from openpyxl import load_workbook
from tools.publication import scan

ROOT = Path(__file__).resolve().parents[1]


class Confidentialite(unittest.TestCase):
    def test_familles(self):
        exemples = {
            "AWS": [b"AKIA" + b"Z" * 16, b"aws_secret_access_key=" + b"Q" * 40],
            "GitHub": [b"ghp_" + b"A" * 36, b"github_pat_" + b"x" * 82],
            "OpenAI": [b"sk-proj-" + b"M" * 50],
            "Google": [b"AIza" + b"C" * 35, b"ya29." + b"v" * 32],
            "JWT": [b"eyJ" + b"A" * 16 + b"." + b"B" * 18 + b"." + b"C" * 18],
            "PEM": [b"-----BEGIN " + b"RSA PRIVATE KEY-----"],
            "courriel": [b"exemple+test" + b"@example.org"],
            "telephone": [b"06 " + b"10 20 30 40", b"+33 " + b"6 10 20 30 40", b"06" + b"12" * 4],
            "chemin": [b"/" + p + b"/exemple" for p in (b"Users", b"workspace", b"private" + b"/tmp")],
            "agent": [b"Gr" + b"ok", b"Co" + b"dex", b"D" + b"ot", b"Clau" + b"de"],
            "Drive": [b"drive.google.com/drive/folders/" + b"Z" * 32, b"folder_id=" + b"A" * 31],
            "interne": [b"pi" + b"lote A/B", b"prompts" + b"/secret"],
        }
        self.assertEqual(set(exemples), set(scan.REGLES))
        for famille, valeurs in exemples.items():
            for exemple in valeurs:
                with self.subTest(famille=famille):
                    self.assertEqual(scan.chercher(exemple)[famille], 1)

    def test_compression(self):
        flux = io.BytesIO()
        with zipfile.ZipFile(flux, "w", compression=zipfile.ZIP_DEFLATED) as archive:
            archive.writestr("a.xml", b"ghp_" + b"x" * 36)
        self.assertGreaterEqual(scan.examiner(flux.getvalue())["GitHub"], 1)

        def pdf(stream):
            return b"%PDF-1.6\nstream\n" + zlib.compress(stream) + b"\nendstream\n"

        marqueur = b"d" + b"ot"
        adresse = b"contact: fonts at gnome " + marqueur + b"\norg."
        police = b"\x00\x01\x00\x00"
        self.assertFalse(scan.examiner(pdf(police + adresse)))
        self.assertEqual(scan.examiner(pdf(adresse))["agent"], 1)
        self.assertEqual(scan.examiner(pdf(police + adresse + b" " + marqueur + b" "))["agent"], 1)

    def test_echec_sans_divulgation(self):
        with tempfile.TemporaryDirectory() as d:
            temoin = "sk-" + "TEST" * 12
            Path(d, "piege.txt").write_text(temoin)
            sortie = io.StringIO()
            with patch("sys.argv", ["scan.py", "--arbre", d]), contextlib.redirect_stdout(sortie):
                self.assertEqual(scan.main(), 1)
            self.assertNotIn(temoin, sortie.getvalue())
            self.assertIn("piege.txt", sortie.getvalue())

    def test_ancres_et_dates(self):
        self.assertFalse(scan.chercher(b"1@Le texte / 37@Art. 4 : 02-50 01-42 06-12 / 2026-11-08"))


class Classeur(unittest.TestCase):
    def test_candidats_et_metadonnees(self):
        lot = ROOT / "results/fraicheur_20261213"
        donnees = json.loads((lot / "faults.json").read_bytes())
        classeur = load_workbook(lot / "faults.xlsx", read_only=True)
        try:
            self.assertFalse(classeur.properties.creator or classeur.properties.lastModifiedBy)
            lignes = classeur["faults"].values
            entete = next(lignes)
            i = entete.index("id")
            self.assertEqual([ligne[i] for ligne in lignes], [r["id"] for r in donnees])
        finally:
            classeur.close()
