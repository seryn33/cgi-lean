"""Contrôler le rejeu hors ligne sans télécharger ni extraire les archives."""
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from tools import reconstruire as r


class Reconstruction(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name).resolve()

    def test_manifestes_versionnes(self):
        archives = json.loads((r.RESULTATS / "fraicheur_20261213/archives.json").read_bytes())["archives"]
        attendus = {Path("increments" if i else ".") / x["nom"]: x["sha256"]
                    for i, x in enumerate(archives)}
        self.assertEqual(len(attendus), 40)
        self.assertEqual(r.entrees(r.ARCHIVES), attendus)
        controles = r.entrees(r.CONTROLES)
        self.assertEqual(set(controles), {Path("controles_aveugles.json"),
                                         *(Path(f"rules_control_v{v}.json") for v in (29, 30, 31))})
        for chemin, valeur in controles.items():
            self.assertEqual(r.sha(r.RESULTATS / chemin), valeur, chemin)
        for chemin, valeur in r.references_catalogue(r.RACINE).items():
            self.assertEqual(r.sha(r.RACINE / chemin), valeur, chemin)

    def test_catalogue_absent_ou_incomplet(self):
        manifeste = self.base / r.CATALOGUE
        manifeste.parent.mkdir(parents=True)
        manifeste.write_text("0" * 64 + "  catalogue/index.html\n")
        self.assertEqual(r.references_catalogue(self.base), {})
        (self.base / "catalogue").mkdir()
        with self.assertRaisesRegex(ValueError, "incomplet"):
            r.references_catalogue(self.base)
        (self.base / "tools").mkdir()
        for nom in ("catalogue.py", "catalogue_cibles.py", "catalogue_balayage.py", "catalogue_lean.py", "catalogue_legi.py", "catalogue.html"):
            (self.base / "tools" / nom).touch()
        with self.assertRaisesRegex(ValueError, "six sorties"):
            r.references_catalogue(self.base)

    def test_livraison_catalogue_et_complement(self):
        produits = self.base / "produits"
        fichiers = (r.RELECTURE, r.COMPLEMENT, Path("CgiLean/Catalogue.lean"), Path("catalogue/defauts.csv"),
                    Path("catalogue/defauts.json"), Path("catalogue/index.html"))
        for chemin in fichiers:
            fichier = produits / chemin
            fichier.parent.mkdir(parents=True, exist_ok=True)
            fichier.write_text(str(chemin))
        attendus = {p: r.sha(produits / p) for p in fichiers}
        depot, sortie = self.base / "depot", self.base / "rejeu"
        r.livrer(produits, depot, attendus)
        r.verifier(depot, attendus)
        r.livrer(produits, sortie, attendus, aplatir=True)
        r.verifier(sortie, {Path(p.name) if p in (r.COMPLEMENT, r.RELECTURE) else p: v for p, v in attendus.items()})

    def test_manifestes_mal_formes(self):
        liste = self.base / "reference"
        ligne = "a" * 64 + "  "
        for contenu in ("", "b  fichier", ligne + "../article", ligne + "/article",
                        (ligne + "article\n") * 2):
            with self.subTest(contenu=contenu), self.assertRaises(ValueError):
                liste.write_text(contenu)
                r.entrees(liste)

    def test_legende_limitee_a_la_page_du_bilan(self):
        publication = self.base / "tools/publication"
        publication.mkdir(parents=True)
        (publication / "inventaire.py").touch()
        liste = self.base / "BILAN.sha256"
        with patch.object(r, "RACINE", self.base), patch.object(r, "BILAN", liste):
            page = "a" * 64 + f"  {r.PAGE_BILAN}\n"
            csv = "b" * 64 + "  fraicheur_20261213/confirmed.csv\n"
            for contenu in (csv, page + csv):
                liste.write_text(contenu)
                with self.assertRaisesRegex(ValueError, "Seule la page"):
                    r.references_fraicheur()
            liste.write_text(page)
            self.assertEqual(r.references_fraicheur(), r.entrees(r.REFERENCES[0]) | {r.PAGE_BILAN: "a" * 64})

    def test_entrees_verifiees_avant_lecture(self):
        source = self.base / "archives"
        source.mkdir()
        with self.assertRaisesRegex(ValueError, "Archive absente"):
            r.preparer(source, self.base / "essai")
        globale = source / next(iter(r.entrees(r.ARCHIVES)))
        globale.write_bytes(b"archive tronquee")
        with self.assertRaisesRegex(ValueError, "SHA-256 incorrect"):
            r.preparer(source, self.base / "autre")
        self.assertEqual(globale.read_bytes(), b"archive tronquee")
        with self.assertRaisesRegex(ValueError, "hors du dossier"):
            r.reconstruire(source, source / "sortie")

    def test_aucun_masquage_par_une_sortie_anterieure(self):
        article = self.base / "article"
        article.write_bytes(b"contenu")
        attendus = {Path("article"): r.sha(article)}
        r.verifier(self.base, attendus)
        with self.assertRaisesRegex(ValueError, "article"):
            r.verifier(self.base, {})
        article.write_bytes(b"contenu change")
        with self.assertRaisesRegex(ValueError, "article"):
            r.verifier(self.base, attendus)
        article.unlink()
        with self.assertRaisesRegex(ValueError, "article"):
            r.verifier(self.base, attendus)

    def test_livraison_sans_ecriture_hors_sortie(self):
        sortie = self.base / "sortie"
        sortie.mkdir()
        fichier = self.base / "article"
        fichier.write_bytes(b"article")
        attendus = {Path("article"): r.sha(fichier)}
        lien = sortie / "article"
        lien.symlink_to(self.base / "autre")
        with self.assertRaisesRegex(ValueError, "non sûr"):
            r.livrer(self.base, sortie, attendus)
        self.assertFalse((self.base / "autre").exists())
        lien.unlink()
        r.livrer(self.base, sortie, attendus)
        self.assertEqual(lien.read_bytes(), fichier.read_bytes())
