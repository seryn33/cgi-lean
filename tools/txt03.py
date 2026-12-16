"""Constat de forme TXT-03 : double ponctuation « . ; » dans le texte en vigueur (hors abréviations : art., n°, vol., lettres).
Lu par Modèle de langage le 08/12/2026 : chaque cas est une fin de citation consolidée avec le « ; » de l'instruction modificative.
Origine non vérifiée au Journal officiel (archive JORF locale limitée à la LF 2026). Sans effet juridique. Écrit data/txt03.json."""
import json, re, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from corpus import ROOT
from legi_reader import load_articles
from refs import norm
D = json.load(open(ROOT/"data/corpus.json")); L = load_articles(ROOT)
out = []
for a in D["articles"]:
    for m in re.finditer(r"(\S{0,25})\. ;", a["body"]):
        if re.search(r"(?:\b[A-Z]|art|n°|etc|cf|al|vol)$", m.group(1)): continue
        vs = L.get(a["code"], {}).get(norm(a["title"].replace("Article ", "")), []) or L.get(a["code"], {}).get(a["stem"].replace("-", " "), [])
        first = next((v for v in vs if re.search(r"\. ;", re.sub(r"\s+", " ", v["texte"]).replace("vol. ;", ""))), None)
        out.append(dict(code=a["code"], article=a["title"], stem=a["stem"], quote=a["body"][max(0, m.start()-80):m.end()].replace("\n", " "),
                        premiere_version=first["id"] if first else None, depuis=first["debut"] if first else None, verdict="confirme_faible",
                        reading="Double ponctuation « . ; » : le point final d'une citation et le point-virgule de l'instruction modificative ont vraisemblablement été repris ensemble dans le texte consolidé (hypothèse non vérifiée au JO) ; défaut de forme sans effet juridique, présent depuis la version indiquée."))
json.dump(out, open(ROOT/"data/txt03.json", "w"), ensure_ascii=False, indent=1)
print(len(out), [(o["article"], o["depuis"]) for o in out])
