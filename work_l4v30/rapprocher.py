"""Relecture transversale sans filtre de motif sur les entrées.

Comparer chaque proposition aux formulations des AUTRES articles. Index
inversé sur les groupes de deux et trois mots. Les renvois et nombres sont
neutralisés, le contexte d'une liste est un canal distinct. Une proximité
sert à demander une confrontation au guide, jamais à changer un code.
"""
from collections import defaultdict
from functools import lru_cache
import math
import re

from .procedure import principale, ORDRE
from tools.rules_control_v29 import headers

MOTS = re.compile(r"[a-zàâçèéêëîïôùûüÿœ]+|[%€]|\d+")
NOMBRE = re.compile(r"\d+(?:[,.]\d+)?")
ARTICLE = re.compile(r"\barticles? [lr]?\.?\s*\d+(?:-\d+)*(?: [a-z] | bis | ter )?")


@lru_cache(maxsize=50000)
def decoupe(texte):
    """Conserver les négations et le contexte du verbe, y compris au passif."""
    s = ARTICLE.sub("article ", principale(texte))
    return MOTS.findall(NOMBRE.sub("0", s))


def traits(d, ps):
    mots = ["^"] + decoupe(d["quote"])[:100] + ["$"]
    for taille in (2, 3):
        for i in range(len(mots)-taille+1):
            yield " ".join(mots[i:i+taille])
    u = d["unit"]
    if u and not ps[u][:d["start"]].strip(" -–"):
        j = next(headers(ps, u), None)
        if j is not None:
            chapeau = decoupe(ps[j])[-18:]
            for a, b in zip(chapeau, chapeau[1:]):
                yield "C " + a + " " + b


def analogies(regles, paragraphes, references):
    """Un vote par article. Les catégories absentes ont un appui nul."""
    index = defaultdict(list)
    for i, d in enumerate(regles):
        if i not in references:
            continue
        for t in set(traits(d, paragraphes[d["code"], d["stem"]])):
            index[t].append(i)
    taille = len(references) + 1
    poids = {t: math.log(taille/(len(ids)+1)) ** 2 for t, ids in index.items()
             if 1 <= len(ids) <= 300}
    normes = [0.0] * len(regles)
    for i, d in enumerate(regles):
        ts = set(traits(d, paragraphes[d["code"], d["stem"]]))
        normes[i] = math.sqrt(sum(poids.get(t, 0) for t in sorted(ts)))
    articles = [(r["code"], r["stem"]) for r in regles]
    for i, d in enumerate(regles):
        scores = defaultdict(float)
        for t in sorted(set(traits(d, paragraphes[articles[i]]))):
            if t not in poids:
                continue
            for j in index[t]:
                if articles[j] != articles[i]:
                    scores[j] += poids[t]
        par_article = {}
        for j, produit in scores.items():
            val = produit / (normes[i] * normes[j])
            if val > par_article.get(articles[j], (0,))[0]:
                par_article[articles[j]] = (val, j)
        proches = sorted(par_article.values(), reverse=True)[:5]
        appuis = dict.fromkeys(ORDRE, 0.0)
        for val, j in proches:
            appuis[references[j]] += val ** 2
        total = sum(appuis.values())
        choix = max(appuis, key=appuis.get) if total else None
        meilleur = next(((s, j) for s, j in proches if references[j] == choix), (0, None))
        yield choix, round(meilleur[0], 4), round(appuis.get(choix, 0)/(total or 1), 4), meilleur[1]
