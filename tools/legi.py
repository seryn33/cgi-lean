"""ENF-08 : recontrôle sur la source officielle (archive LEGI globale de la DILA, Licence Ouverte 2.0).
Lit les articles XML des 7 codes et écrit data/legi_articles.json : par code, numéro -> versions."""
import hashlib
import json, pathlib, re, sys, collections, os
from concurrent.futures import ProcessPoolExecutor
from itertools import repeat
import xml.etree.ElementTree as ET
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from corpus import ROOT
from legi_base import parse_legi_base

def code_of(title):
    t = (title or "").lower()
    if "procédures fiscales" in t: return "lpf"
    if "impositions sur les biens et services" in t: return "cibs"
    if "général des impôts" in t:
        m = re.search(r"annexe\s+(iv|iii|ii|i)\b", t)
        return {"i": "an1", "ii": "an2", "iii": "an3", "iv": "an4"}[m.group(1)] if m else "cgi"
    return None
def txt(e): return "".join(e.itertext()).strip() if e is not None else ""

def encode(value):
    return json.dumps(value, ensure_ascii=False).encode("utf-8")

def corps_xml(contenu):
    """Séparer les blocs, conserver les éléments en ligne (exposants, italique)."""
    if contenu is None:
        return ""
    def fragments(e):
        bloc = e.tag in {"p", "br", "div", "li", "tr"}
        if bloc:
            yield "\n"
        yield e.text or ""
        for enfant in e:
            yield from fragments(enfant)
            yield enfant.tail or ""
        if bloc:
            yield "\n"
        elif e.tag in {"td", "th"}:
            yield " "
    lignes = (" ".join(l.split()) for l in "".join(fragments(contenu)).splitlines())
    return "\n\n".join(l for l in lignes if l)


def parse_article(p, base):
    # Le rejeu daté transmet le chemin relatif et les octets au même parseur.
    en_memoire = isinstance(p, tuple)
    if en_memoire:
        relatif, brut = p
        p = base / relatif
        root = ET.fromstring(brut)
    else:
        try: root = ET.parse(p).getroot()
        except ET.ParseError: return None
    num = txt(root.find(".//META_ARTICLE/NUM")); etat = txt(root.find(".//META_ARTICLE/ETAT"))
    deb = txt(root.find(".//META_ARTICLE/DATE_DEBUT")); fin = txt(root.find(".//META_ARTICLE/DATE_FIN"))
    tt = root.find(".//CONTEXTE/TEXTE/TITRE_TXT")
    code = code_of(txt(tt))
    if not code or not num: return None
    liens = [dict(type=l.get("typelien"), sens=l.get("sens"), nature=l.get("naturetexte"), num=l.get("num"), date=l.get("datesignatexte"),
                  cid=l.get("cidtexte"), numtexte=l.get("numtexte"), id=l.get("id"), label=txt(l)) for l in root.findall(".//LIENS/LIEN")]
    version = dict(id=root.findtext(".//META_COMMUN/ID"), num=num, etat=etat, debut=deb, fin=fin,
                   liens=liens, texte=txt(root.find(".//BLOC_TEXTUEL/CONTENU")), path=str(p.relative_to(base)))
    if en_memoire:
        version["sha256"] = hashlib.sha256(brut).hexdigest()
        version["texte"] = corps_xml(root.find(".//BLOC_TEXTUEL/CONTENU"))
    # Ne transférer qu'un bloc UTF-8 par version plutôt que l'arbre de ses liens.
    return code, num, deb, encode(version)

def write_articles(out, stream):
    # Même ordre, échappement et séparateurs que json.dump(..., ensure_ascii=False).
    stream.write(b"{")
    for i, (code, articles) in enumerate(out.items()):
        if i:
            stream.write(b", ")
        stream.write(encode(code) + b": {")
        for j, (key, versions) in enumerate(articles.items()):
            if j:
                stream.write(b", ")
            stream.write(encode(key) + b": [")
            versions.sort(key=lambda pair: pair[0])
            stream.write(b", ".join(data for _, data in versions))
            stream.write(b"]")
        stream.write(b"}")
    stream.write(b"}")

def extract(base, paths, destination, workers):
    # L'import de refs construit un index du corpus, inutile dans les processus fils.
    from refs import norm
    out = collections.defaultdict(lambda: collections.defaultdict(list))
    n = 0
    with ProcessPoolExecutor(max_workers=workers) as pool:
        # map préserve l'ordre de rglob, y compris à date de début égale.
        for row in pool.map(parse_article, paths, repeat(base), chunksize=96):
            if row is not None:
                code, num, deb, data = row
                out[code][norm(num)].append((deb, data))
                n += 1
    with destination.open("wb") as stream:
        write_articles(out, stream)
    return n, {c: len(v) for c, v in out.items()}

if __name__ == "__main__":
    base = parse_legi_base()
    cpus = getattr(os, "process_cpu_count", os.cpu_count)() or 1
    n, counts = extract(base, base.rglob("LEGIARTI*.xml"), ROOT/"data/legi_articles.json", min(8, cpus))
    print(n, "versions d'articles lues ;", counts)
