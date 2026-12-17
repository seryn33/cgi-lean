"""Rendu A4 des deux gabarits HTML, sans navigateur. Requiert lxml et ReportLab."""
import argparse
from html import escape
from io import BytesIO
from pathlib import Path
import re
from tempfile import NamedTemporaryFile

from lxml import html
from reportlab import rl_config
from reportlab.lib.colors import HexColor, white
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas
from reportlab.platypus import Paragraph

ENCRE, VERT, TERRE, FOND, FILET, GRIS = map(
    HexColor, ("#123449", "#006b63", "#ad501f", "#eaf5f2", "#b8d5d0", "#445f6d"))
L, H = A4
X, Y = 17 * mm, 14 * mm
W = L - 2 * X
HAUT, BAS = H - Y - 36, Y + 32


def polices():
    dossier = Path("/System/Library/Fonts/Supplemental")
    noms = ("Arial", "Arial Bold", "Georgia", "Courier New")
    if not dossier.is_dir():
        dossier = Path("/usr/share/fonts/truetype/dejavu")
        noms = ("DejaVuSans", "DejaVuSans-Bold", "DejaVuSerif", "DejaVuSansMono")
    for nom, fichier in zip(("Sans", "Gras", "Livre", "Mono"), noms):
        pdfmetrics.registerFont(TTFont(nom, str(dossier / (fichier + ".ttf"))))
        pdfmetrics.registerFontFamily(nom, normal=nom)


def texte(noeud):
    return noeud.text_content().strip().replace("\u202f", "\xa0").replace("‑", "-")


def balises(noeud):
    if not len(noeud):
        return escape(texte(noeud))
    morceaux = [escape(noeud.text or "")]
    for a in noeud:
        if a.getprevious() is not None and "liens" in noeud.classes:
            morceaux.append("&#160;" * 5)
        if a.tag != "a" or not a.get("href", "").startswith(("https://", "http://")):
            raise ValueError(f"Lien inattendu à la ligne {a.sourceline}")
        morceaux.append(f'<a href="{escape(a.get("href"))}" color="#006b63">'
                        f'<u>{escape(texte(a))}</u></a>{escape(a.tail or "")}')
    return "".join(morceaux)


def paragraphe(noeud, largeur, police, taille, ligne, couleur=ENCRE, droite=False):
    style = ParagraphStyle("bloc", fontName=police, fontSize=taille, leading=ligne,
                           textColor=couleur, alignment=2 if droite else 0)
    p = Paragraph(balises(noeud), style)
    p.wrap(largeur, H)
    return p


def trait(c, y, couleur=FILET):
    c.setStrokeColor(couleur)
    c.setLineWidth(.65)
    c.line(X, y, X + W, y)


def paire(c, y, gauche, droite, taille=10, police="Gras", couleur=VERT):
    if c.stringWidth(gauche, police, taille) + c.stringWidth(droite, "Gras", taille) > W - 8:
        raise ValueError(f"Ligne trop longue {gauche} / {droite}")
    c.setFillColor(couleur)
    c.setFont(police, taille)
    c.drawString(X, y, gauche)
    c.setFont("Gras", taille)
    c.drawRightString(X + W, y, droite)


def tableau(c, t, y):
    largeurs = [float(v) * W / 100 for v in t.get("data-widths").split()]
    if min(largeurs) <= 0 or abs(sum(largeurs) - W) > .1:
        raise ValueError("Largeurs de colonnes invalides")
    lignes = t.xpath("./thead/tr|./tbody/tr|./tr")
    dense = "dense" in t.classes
    taille, inter, marge = (9.5, 11.5, 4) if dense else (10.5, 13, 6)
    nombres = [i > 0 and all(re.fullmatch(r"[0-9 %.,/+−–()\s-]+", texte(r[i]))
                            for r in lignes[1:]) for i in range(len(largeurs))]
    for j, r in enumerate(lignes):
        if len(r) != len(largeurs):
            raise ValueError("Nombre de colonnes incohérent")
        cellules = [paragraphe(td, w - 12, "Gras" if j == 0 else "Sans", taille,
                               inter, white if j == 0 else ENCRE, droite)
                    for td, w, droite in zip(r, largeurs, nombres)]
        hauteur = max(p.height for p in cellules) + 2 * marge
        y -= hauteur
        if not j or j % 2 == 0:
            c.setFillColor(ENCRE if not j else FOND)
            c.rect(X, y, W, hauteur, stroke=0, fill=1)
        x = X
        for p, w in zip(cellules, largeurs):
            p.drawOn(c, x + 6, y + (hauteur - p.height) / 2)
            x += w
        trait(c, y)
    return y


# Police, corps, interligne, couleur, espace avant et après.
STYLES = {
    "kicker": ("Gras", 10, 13, TERRE, 0, 6),
    "h1": ("Livre", 25, 30, ENCRE, 0, 13),
    "lead": ("Livre", 13.5, 18, VERT, 0, 10),
    "h2": ("Gras", 13, 17, VERT, 7, 5),
    "p": ("Sans", 11, 14.5, ENCRE, 0, 7),
    "callout": ("Sans", 11, 14.5, ENCRE, 3, 8),
    "source": ("Sans", 9, 12, GRIS, 0, 6),
    "liens": ("Gras", 11, 15, VERT, 0, 8),
    "extrait": ("Livre", 11.5, 15, ENCRE, 0, 9),
    "brouillon": ("Gras", 9, 12, TERRE, 0, 3),
    "explication": ("Sans", 11.5, 15, ENCRE, 0, 7),
    "preuve": ("Mono", 9.5, 12, ENCRE, 0, 4),
}


def blocs(c, elements, y, limite):
    for e in elements:
        genre = e.get("class", e.tag) if e.tag == "p" else e.tag
        if genre == "table":
            y = tableau(c, e, y)
            apres = 12
        elif genre == "pre":
            c.setFillColor(ENCRE)
            c.setFont("Mono", 9)
            for ligne in texte(e).splitlines():
                if c.stringWidth(ligne, "Mono", 9) > W:
                    raise ValueError(f"Commande trop longue {ligne}")
                y -= 13
                c.drawString(X, y, ligne)
            apres = 12
        else:
            police, taille, inter, couleur, avant, apres = STYLES[genre]
            marge = 9 if genre in ("callout", "extrait") else 0
            p = paragraphe(e, W - 2 * marge, police, taille, inter, couleur)
            h = p.height + 2 * marge
            y -= h + avant
            if marge:
                c.setFillColor(FOND)
                c.rect(X, y, W, h, fill=1, stroke=0)
                c.setFillColor(VERT)
                c.rect(X, y, 2, h, fill=1, stroke=0)
            p.drawOn(c, X + marge, y + marge)
        if y < limite:
            raise ValueError(f"Débordement de {limite-y:.1f} pt à partir de « {texte(e)[:45]} »")
        y -= apres


def fiche(c, article, haut, bas):
    ident, statut, *contenu, reserve, choix = article
    nom = texte(ident)
    paire(c, haut - 13, nom, texte(statut), 12, couleur=ENCRE)
    blocs(c, contenu, haut - 23, bas + 105)
    c.setFillColor(GRIS)
    c.setFont("Sans", 10)
    c.drawString(X, bas + 87, texte(reserve))
    c.setDash(1, 2)
    for ecart in (66, 47, 28):
        trait(c, bas + ecart, GRIS)
    c.setDash()
    for i, label in enumerate(map(texte, choix.findall("label"))):
        x = X + i * W / 3
        # Également visible à l’impression sans rendu des annotations.
        c.setStrokeColor(VERT)
        c.rect(x, bas, 13, 13)
        c.acroForm.radio(name=nom, value=label.strip(), tooltip=nom, shape="square",
                         buttonStyle="check", fieldFlags="radio", x=x, y=bas, size=13,
                         borderColor=VERT, textColor=VERT, fillColor=white)
        c.setFillColor(ENCRE)
        c.setFont("Gras", 10.5)
        c.drawString(x + 20, bas + 2, label.strip())


def page(c, section, numero):
    entete, main, pied = section
    paire(c, H - Y - 10, *map(texte, entete))
    trait(c, H - Y - 19, VERT)
    trait(c, Y + 18)
    paire(c, Y + 2, *map(texte, pied), taille=9, police="Sans", couleur=GRIS)
    articles = main.findall("article")
    titre = " · ".join(texte(a.find("h2")) for a in articles) or texte(main.find("h1"))
    cle = f"page{numero}"
    c.bookmarkPage(cle)
    c.addOutlineEntry(titre, cle)
    if articles:
        haut_page, second = main
        milieu = (HAUT + BAS) / 2
        fiche(c, haut_page, HAUT, milieu + 16)
        trait(c, milieu, VERT)
        fiche(c, second, milieu - 16, BAS)
    else:
        blocs(c, main, HAUT, BAS)
    c.showPage()


def convertir(source):
    # Flux Flate directs, inspectables par le scanner de publication.
    rl_config.useA85 = 0
    doc = html.document_fromstring(source.read_text(encoding="utf-8"))
    pages = doc.xpath("//body/section[@class='page']")
    if not pages:
        raise ValueError(f"Aucune page dans {source}")
    tampon = BytesIO()
    c = Canvas(tampon, pagesize=A4, invariant=1, lang=doc.get("lang", "fr"), initialFontName="Sans")
    c.setTitle(doc.findtext("head/title", source.stem))
    c.setAuthor("CGI Lean")
    for i, section in enumerate(pages, 1):
        try:
            page(c, section, i)
        except Exception as exc:
            raise ValueError(f"{source}, page {i}, {exc}") from exc
    c.save()
    destination = source.with_suffix(".pdf")
    with NamedTemporaryFile(dir=source.parent, delete=False) as fichier:
        fichier.write(tampon.getvalue())
    Path(fichier.name).chmod(0o644)
    Path(fichier.name).replace(destination)
    print(f"{destination} ({len(pages)} pages)")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sources", nargs="+", type=Path)
    polices()
    for source in parser.parse_args().sources:
        convertir(source)
