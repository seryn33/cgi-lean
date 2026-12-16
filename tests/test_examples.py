"""Comparer les sorties standard des exemples aux fichiers publiés."""
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

RACINE = Path(__file__).resolve().parents[1]


class Exemples(unittest.TestCase):
    def lancer(self, nom, *arguments, racine=RACINE):
        resultat = subprocess.run(
            [sys.executable, f"examples/{nom}.py", *arguments],
            cwd=racine, capture_output=True, text=True,
        )
        self.assertEqual(resultat.returncode, 0, resultat.stderr)
        if nom == "preuve":
            self.assertNotIn("Build completed successfully", resultat.stderr)
        return resultat.stdout

    def comparer(self, nom, *arguments, racine=RACINE):
        attendu = (RACINE / f"examples/{nom}.txt").read_text(encoding="utf-8")
        self.assertEqual(self.lancer(nom, *arguments, racine=racine), attendu)

    def test_article(self):
        self.comparer("article", "an2", "286 I")
        # Même article, un constat actif et un autre avec date future.
        lignes = self.lancer("article", "an2", "371 C").splitlines()
        self.assertEqual([ligne.split()[0] for ligne in lignes], ["REF-01-0136"])

    def test_article_avec_renvoi_ecarte(self):
        # Le renvoi historique à 1609 bis est écarté, les trois autres restent actifs.
        lignes = self.lancer("article", "cgi", "1640 B").splitlines()
        self.assertEqual([ligne.split()[0] for ligne in lignes],
                         ["REF-01-0025", "REF-01-0026", "REF-01-0027"])

    def test_article_introuvable(self):
        for code, article in (("cgi", "371 C"), ("an2", "286-I")):
            with self.subTest(code=code, article=article):
                self.assertIn("Désignation introuvable dans le catalogue",
                              self.lancer("article", code, article))

    def test_article_sans_fiche_active(self):
        for code, article, statut in (("cgi", "1929 quater", "2 fiches avec date future"),
                                      ("cgi", "1840 G ter", "1 fiche écartée après relecture"),
                                      ("an3", "49 septies ZF", "1 fiche corrigée depuis")):
            with self.subTest(code=code, article=article):
                sortie = self.lancer("article", code, article)
                self.assertIn("Aucune fiche active", sortie)
                self.assertIn(statut, sortie)

    def test_compteurs(self):
        self.comparer("compteurs")

    def test_preuve(self):
        # Vérifier le départ sans cache et isoler la compilation du dépôt.
        with tempfile.TemporaryDirectory() as dossier:
            racine = Path(dossier)
            for nom in ("lean-toolchain", "lakefile.toml", "lake-manifest.json",
                        "examples/preuve.py", "catalogue/defauts.json"):
                (racine / nom).parent.mkdir(exist_ok=True)
                shutil.copyfile(RACINE / nom, racine / nom)
            shutil.copytree(RACINE / "CgiLean", racine / "CgiLean")
            self.comparer("preuve", "HIE-01-0002", racine=racine)
            sortie = self.lancer("preuve", "HIE-01-7955717ce0c40438", racine=racine)
            self.assertIn("CgiLean.Catalogue.hie_01_7955717ce0c40438 :", sortie)
