"""Fonctions communes L4 (sans dépendance) : caractéristiques et prédiction d'un séparateur linéaire appris sur la lecture.
v6 : mots 1-2 grammes. v7 : mots 1-2 grammes + caractères 3-5 (char_wb), règles de priorité du guide v2 appliquées avant le modèle."""
import re, math, json
from rules_kind import principal
TOK = re.compile(r"(?u)\b\w[\w']*\b")
def feat(s, krx):
    p = principal(s)
    ks = [k for k, r in krx if r.search(s)]; kp = [k for k, r in krx if r.search(p)]
    return " ".join(["V5_" + ks[0] if ks else "V5_none"] + ["ANY_" + k for k in ks] + ["P_" + k for k in kp[:1]]) + " || " + p.lower() + " ## " + s[:60].lower()
def ngrams(text):
    t = TOK.findall(text.lower())
    return t + [a + " " + b for a, b in zip(t, t[1:])]
WS = re.compile(r"\s\s+")
def char_wb(text, lo=3, hi=5):
    """Reproduit l'analyseur char_wb de scikit-learn (minuscules, mots bordés d'espaces)."""
    out = []
    for w in WS.sub(" ", text.lower()).split():
        w = " " + w + " "; L = len(w)
        for n in range(lo, hi + 1):
            off = 0; out.append(w[off:off + n])
            while off + n < L:
                off += 1; out.append(w[off:off + n])
            if off == 0: break
    return out
def _vec(grams, voc, idf):
    cnt = {}
    for g in grams:
        j = voc.get(g)
        if j is not None: cnt[j] = cnt.get(j, 0) + 1
    x = {j: (1 + math.log(c)) * idf[j] for j, c in cnt.items()}
    n = math.sqrt(sum(v * v for v in x.values())) or 1.0
    return {j: v / n for j, v in x.items()}
class Model:
    def __init__(self, path, prio_mod="rules_prio_v7"):
        self.prio_mod = prio_mod; m = json.load(open(path)); self.voc = m["vocabulary"]; self.idf = m["idf"]; self.coef = m["coef"]; self.b = m["intercept"]; self.classes = m["classes"]
        self.cvoc = m.get("char_vocabulary"); self.cidf = m.get("char_idf"); self.ccoef = m.get("char_coef"); self.prio = m.get("prio", False)
    def scores(self, s, krx):
        f = feat(s, krx); x = _vec(ngrams(f), self.voc, self.idf)
        xc = _vec(char_wb(f), self.cvoc, self.cidf) if self.cvoc else {}
        return {cl: self.b[c] + sum(self.coef[c][j] * v for j, v in x.items()) + (sum(self.ccoef[c][j] * v for j, v in xc.items()) if xc else 0.0)
                for c, cl in enumerate(self.classes)}
    def predict(self, s, krx):
        if self.prio:
            prio = __import__(self.prio_mod).prio
            k = prio(s)
            if k: return k
        sc = self.scores(s, krx); return max(sc, key=sc.get)
    def source(self, s):
        if self.prio:
            prio = __import__(self.prio_mod).prio
            if prio(s): return "priorite_guide_v2"
        return "modele"
