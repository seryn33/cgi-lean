"""Calculs L4 indépendants du contexte de l'article, dans l'ordre des textes reçus."""
import multiprocessing
import os
import re
from concurrent.futures import ProcessPoolExecutor
from functools import cache

from corpus import ROOT
from rules_ml_common import Model
from rules_v5_krx import KRX


def map_distinct(fn, texts, chunksize):
    """Évaluer chaque texte une fois, par lots, en gardant sa première position."""
    keys = list(dict.fromkeys(texts))
    cpu_count = getattr(os, "process_cpu_count", os.cpu_count)() or 1
    workers = min(8, cpu_count, (len(keys) + chunksize - 1) // chunksize)
    if workers < 2:
        return {key: fn(key) for key in keys}
    with ProcessPoolExecutor(workers, mp_context=multiprocessing.get_context("spawn")) as pool:
        return dict(zip(keys, pool.map(fn, keys, chunksize=chunksize)))


ABBR = re.compile(r"(?:\b[A-Z]\*?|\bart|\bArt|\bn°|\bal|\bp|\bch|\bc|\bmm|\bet s)$")
class _M:
    def __init__(self, s): self.s = s
    def group(self, k=0): return self.s
class SENT:
    """Découpe en phrases sur . ; : (non suivis d'un chiffre), sauf après une abréviation (L., R., D., R*., art., n°…)."""
    @staticmethod
    def finditer(text):
        out, b = [], 0
        for i, ch in enumerate(text):
            if ch in ".;:" and not (i + 1 < len(text) and text[i+1].isdigit()):
                if ch == "." and ABBR.search(text[b:i]): continue
                out.append(_M(text[b:i+1])); b = i + 1
        if b < len(text): out.append(_M(text[b:]))
        return out


def grammar(text):
    matches = []
    for m in SENT.finditer(text):
        s = m.group(0).strip()
        if len(s) < 25: continue
        kinds = [k for k, rx in KRX if rx.search(s)]
        if kinds:
            matches.append((s, kinds))
    return matches


@cache
def _model():
    # Un seul chargement par processus, uniquement lors de la phase v6.
    return Model(ROOT / "data/rules_model.json")


def predict(quote):
    model = _model()
    return model.predict(quote, KRX), model.source(quote)
