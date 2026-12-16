"""Rejeu de petites archives au format des livraisons LEGI."""
import hashlib
import io
import re
from pathlib import Path
import sys
import tarfile
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from tools.legi_increments import appliquer, charger


CODE = "code/LEGITEXT000006069577/article/"
A = CODE + "01/LEGIARTI000000000001.xml"
B = CODE + "02/LEGIARTI000000000002.xml"
C = CODE + "010/LEGIARTI000000000001.xml"
R = "legi/global/"


class IncrementsTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name)
        self.globale = self.archive("Freemium_legi_global_20261108-140000.tar.gz", {
            R + A: b"original",
            R + C: b"autre chemin",
            R + A.replace("069577", "000123"): b"hors selection",
            R + CODE + "LEGISCTA123.xml": b"section",
        })

    def archive(self, nom, membres):
        fichier = self.base / nom
        prefixe = nom[5:20] + "/" if nom.startswith("LEGI_") else ""
        with tarfile.open(fichier, "w:gz") as tar:
            for chemin, contenu in membres.items():
                info = tarfile.TarInfo("./" + prefixe + chemin)
                info.size = len(contenu)
                tar.addfile(info, io.BytesIO(contenu))
        return fichier

    def test_globale_seule(self):
        articles, bilan = appliquer(self.globale, [])
        self.assertEqual(articles, {A: b"original", C: b"autre chemin"})
        self.assertEqual(bilan["fraicheur"], "2026-11-08T14:00:00")

    def test_selection_complementaire(self):
        hors_code = A.replace("069577", "000123")
        articles, bilan = appliquer(self.globale, [], selection=re.compile(rb"LEGITEXT000006000123"))
        self.assertEqual(articles, {hors_code: b"hors selection"})
        origine, reference = appliquer(self.globale, [])
        self.assertNotIn(hors_code, origine)
        self.assertEqual(bilan["archives"][0]["sha256"], reference["archives"][0]["sha256"])

    def test_deux_livraisons_meme_jour(self):
        matin = self.archive("LEGI_20261116-104909.tar.gz", {
            R + A: b"matin", R + B: b"ajout",
        })
        soir = self.archive("LEGI_20261116-212357.tar.gz", {
            "liste_suppression_legi.dat": (R + A[:-4] + "\n").encode(),
            R + A: b"a supprimer", R + B: b"soir",
        })
        initial, suivi = {}, {}
        articles, bilan = appliquer(self.globale, iter([soir, matin]), apres_globale=initial.update, suivi=suivi)
        self.assertEqual(suivi[B], [matin.name, soir.name])
        self.assertEqual(suivi[A][-1], soir.name)
        self.assertNotIn(C, suivi)
        self.assertEqual(initial, {A: b"original", C: b"autre chemin"})
        self.assertEqual(articles, {B: b"soir", C: b"autre chemin"})
        self.assertEqual(bilan["fraicheur"], "2026-11-16T21:23:57")
        fichiers = [self.globale, matin, soir]
        archives = bilan["archives"]
        self.assertEqual([a["nom"] for a in archives], [p.name for p in fichiers])
        self.assertEqual([a["sha256"] for a in archives],
                         [hashlib.sha256(p.read_bytes()).hexdigest() for p in fichiers])
        self.assertEqual([(a["ajouts"], a["remplacements"], a["suppressions"])
                          for a in archives], [(2, 0, 0), (1, 1, 0), (0, 2, 1)])
        self.assertEqual(appliquer(self.globale, [matin, soir]), (articles, bilan))

    def test_suppression_dossier_sans_confondre_01_et_010(self):
        livraison = self.archive("LEGI_20261109-212854.tar.gz", {
            "liste_suppression_legi_dossier.dat": (R + CODE + "01 D\n").encode(),
        })
        articles, bilan = appliquer(self.globale, [livraison])
        self.assertEqual(articles, {C: b"autre chemin"})
        self.assertEqual(bilan["archives"][-1]["suppressions"], 1)

    def test_rejet_increments_anterieurs_et_doublons(self):
        matin = self.archive("LEGI_20261108-104909.tar.gz", {})
        soir = self.archive("LEGI_20261108-212357.tar.gz", {})
        for suite in ([matin], [soir, soir]):
            with self.assertRaises(ValueError):
                appliquer(self.globale, suite)

    def test_rejet_chemin_invalide(self):
        livraison = self.archive("LEGI_20261109-212854.tar.gz", {R + "../" + A: b"x"})
        with self.assertRaises(ValueError):
            appliquer(self.globale, [livraison])

    def test_lot_incomplet(self):
        dossier = self.base / "increments"
        dossier.mkdir()
        (dossier / "liste.txt").write_text("LEGI_20261213-212749.tar.gz\n")
        with self.assertRaisesRegex(ValueError, "liste.txt"):
            charger(self.base)


if __name__ == "__main__":
    unittest.main()
