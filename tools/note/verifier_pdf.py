"""Relire chaque page PDF et comparer texte, liens et formulaires au HTML."""
from collections import Counter
from pathlib import Path
import re
import sys
from lxml import html
from pypdf import PdfReader


def normaliser(s):
    return re.sub(r"\s", "", s)


def verifier(path):
    doc = html.document_fromstring(path.read_text(encoding="utf-8"))
    sections = doc.xpath("//body/section")
    pdf = PdfReader(path.with_suffix(".pdf"))
    if len(sections) != len(pdf.pages) or len(pdf.outline) != len(sections):
        raise ValueError(f"{path} : pagination ou signets incohérents")
    for numero, (section, page) in enumerate(zip(sections, pdf.pages), 1):
        if abs(page.mediabox.width - 595.28) > 1 or abs(page.mediabox.height - 841.89) > 1:
            raise ValueError(f"{path} : format de papier inattendu")
        # Le moteur dessine d’abord l’en-tête et le pied, puis le corps.
        texte = "".join(section[i].text_content() for i in (0, 2, 1))
        if normaliser(texte) != normaliser(page.extract_text()):
            raise ValueError(f"{path} : le texte diffère à la page {numero}")
        liens = Counter(a.get_object()["/A"]["/URI"] for a in page.get("/Annots", [])
                        if a.get_object()["/Subtype"] == "/Link")
        if liens != Counter(section.xpath(".//a/@href")):
            raise ValueError(f"{path} : liens différents à la page {numero}")
    champs = pdf.get_fields() or {}
    if set(champs) != set(doc.xpath("//input/@name")):
        raise ValueError("Champs manquants")
    for ident, champ in champs.items():
        choix = doc.xpath("//input[@name=$nom]/@value", nom=ident)
        if len(champ["/Kids"]) != len(choix) or champ.get("/V", "/Off") != "/Off":
            raise ValueError(f"{ident} : état du formulaire")
        for widget, valeur in zip(champ["/Kids"], choix):
            w = widget.get_object()
            if (w["/AS"] != "/Off" or not w["/F"] & 4
                    or set(w["/AP"]["/N"]) != {"/Off", "/" + valeur}):
                raise ValueError(f"{ident} : apparence ou impression des choix")
    print(f"{path.name} · texte, format A4, liens et champs vérifiés")


if __name__ == "__main__":
    for nom in sys.argv[1:]:
        verifier(Path(nom))
