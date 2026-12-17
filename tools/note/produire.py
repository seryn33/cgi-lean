"""Construire les HTML puis contrôler les nombres réellement visibles."""
from html.parser import HTMLParser
import re
from tools.note.chiffres import ROOT, JSON, lire
from tools.note.editions import documents, rendre


class Lecture(HTMLParser):
    def __init__(self):
        super().__init__()
        self.visible = True
        self.fragments = []

    def handle_starttag(self, tag, attrs):
        if tag in ("style", "script"):
            self.visible = False

    def handle_endtag(self, tag):
        if tag in ("style", "script"):
            self.visible = True

    def handle_data(self, data):
        if self.visible:
            self.fragments.append(data)


def valeurs(objet):
    if isinstance(objet, dict):
        for valeur in objet.values():
            yield from valeurs(valeur)
    elif isinstance(objet, list):
        for valeur in objet:
            yield from valeurs(valeur)
    else:
        yield str(objet)


def nombres(fragment):
    # Les espaces fines groupent les milliers. Les virgules des listes d’articles
    # restent contrôlées dans le passage source, y compris sans espace après la virgule.
    for nombre in re.findall(r"\d+(?:[  ]\d{3})*(?:[.,]\d+)?", fragment):
        yield nombre.replace(" ", "").replace(" ", "").replace(",", ".")


def verifier(html, chiffres):
    lecture = Lecture()
    lecture.feed(html)
    texte = " ".join(lecture.fragments)
    if re.search(r"premier|\bfirst\b|\u2014|/(?:Users|home)/", texte, re.I):
        raise ValueError("Formulation ou chemin à retirer")
    autorises = {n for x in valeurs(chiffres) for n in nombres(x)}
    absents = set(nombres(texte)) - autorises
    if absents:
        raise ValueError(f"Nombres hors chiffres.json : {sorted(absents)}")


def ecrire():
    chiffres = lire(JSON)
    for nom, doc in documents(chiffres).items():
        if nom.startswith("echantillon/"):
            continue  # Le document témoin est figé et contrôlé par empreinte.
        html = rendre(nom, doc, chiffres)
        verifier(html, chiffres)
        path = ROOT / "docs" / (nom + ".html")
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(html, encoding="utf-8")
        print(path.relative_to(ROOT))


if __name__ == "__main__":
    ecrire()
