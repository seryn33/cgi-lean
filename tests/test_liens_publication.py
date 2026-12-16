"""Contrôle hors ligne des liens locaux de la documentation publiée."""
import csv
from functools import lru_cache
from html import unescape
from html.parser import HTMLParser
from pathlib import Path
import re
import unittest
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]


def publication():
    """En préparation, limiter les cibles aux fichiers et dossiers de la livraison."""
    liste = ROOT / "docs/publication/INVENTAIRE.csv"
    if not liste.exists():
        return None
    with liste.open(encoding="utf-8", newline="") as flux:
        fichiers = {ROOT / ligne["chemin"] for ligne in csv.DictReader(flux)
                    if ligne["decision"] in {"publier", "réécrire"}}
    return fichiers | {p for f in fichiers for p in f.parents}


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.liens = set()
        self.ancres = set()

    def handle_starttag(self, tag, attrs):
        for cle, valeur in attrs:
            if cle in ("href", "src") and valeur:
                self.liens.add(valeur)
            if cle == "id" or (tag == "a" and cle == "name"):
                self.ancres.add(valeur)


@lru_cache(None)
def lire(source):
    texte = source.read_text(encoding="utf-8")
    page = Page()
    if source.suffix == ".md":
        texte = re.sub(r"(?ms)^ {0,3}(`{3,}|~{3,}).*?^ {0,3}\1[ \t]*$|<!--.*?-->", "", texte)
        for titre in re.findall(r"^ {0,3}#{1,6}\s+(.+)$", texte, re.M):
            titre = re.sub(r"\[([^]]+)\]\([^)]+\)|<[^>]+>|\s+#+$", r"\1", titre)
            base = re.sub(r"[^\w -]", "", unescape(titre).strip().lower()).replace(" ", "-")
            ancre, n = base, 0
            while ancre in page.ancres:
                n += 1
                ancre = f"{base}-{n}"
            page.ancres.add(ancre)
        texte = re.sub(r"(`+).*?\1", "", texte)
        # Liens, images et définitions de références, avec titre facultatif.
        motif = r"(?:\]\(\s*|^ {0,3}\[[^\]\n]+\]:\s*)(?:<([^>\n]+)>|((?:[^\s()]|\([^()]*\))+))"
        for angle, simple in re.findall(motif, texte, re.M):
            page.liens.add(unescape(angle or simple))
    page.feed(texte)
    page.close()
    return page


class LiensPublication(unittest.TestCase):
    def test_liens_locaux(self):
        publics = publication()
        pages = [ROOT / nom for nom in ("README.md", "README.en.md", "CONTRIBUTING.md",
                                        "CHANGELOG.md", "catalogue/SCHEMA.md", "catalogue/index.html",
                                        "results/fraicheur_20261213/index.html")]
        pages.extend(p for p in (ROOT / "docs").rglob("*")
                     if p.suffix in {".md", ".html"} and (publics is None or p in publics))
        for source in pages:
            for lien in sorted(lire(source).liens):
                with self.subTest(page=str(source.relative_to(ROOT)), lien=lien):
                    url = urlsplit(lien)
                    self.assertNotEqual(url.scheme, "file")
                    if url.scheme or url.netloc:
                        continue
                    chemin = unquote(url.path)
                    self.assertFalse(Path(chemin).is_absolute())
                    cible = (source.parent / chemin).resolve() if chemin else source
                    self.assertTrue(cible.is_relative_to(ROOT), "Cible hors du dépôt")
                    if publics is not None:
                        self.assertTrue(cible in publics, "Cible absente de la livraison")
                    self.assertTrue(cible.exists(), "Cible introuvable")
                    if url.fragment and cible.suffix in {".md", ".html"}:
                        self.assertIn(unquote(url.fragment), lire(cible).ancres)


if __name__ == "__main__":
    unittest.main()
