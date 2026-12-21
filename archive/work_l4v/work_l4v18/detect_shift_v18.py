"""v18 : détecteur de décalage renforcé. Pour chaque lot de lecture directe, un classifieur bayésien naïf (mots et bigrammes, Python pur)
est appris sur les étiquettes de TOUS LES AUTRES lots (jamais sur le lot testé), puis lissé (mélange 90 % modèle, 10 % uniforme) pour
borner l'influence d'une règle. Un Viterbi à trois états de décalage d in {-1, 0, +1} cherche la segmentation la plus probable des
étiquettes : émission log p(étiquette du rang r | citation du rang r + d), pénalité PEN par changement d'état. Une zone d != 0 d'au
moins MINZ règles signale une lecture décalée. Contrairement au détecteur v17 (accord argmax avec le typage v8 par fenêtres), la
vraisemblance utilise la probabilité de l'étiquette même quand elle n'est pas la prédiction principale : une zone longue d'étiquettes
courantes (PR, OB, DF) mais décalées accumule un écart, alors que l'accord argmax y reste plat.
Usage : python3 work_l4v18/detect_shift_v18.py [test] ; écrit work_l4v18/detect_shift_v18.json."""
import json, re, math, sys, collections, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from tools.rules_direct import CODES, key
PEN, MINZ, MIX = 6.0, 6, 0.9
def toks(q):
    w = re.findall(r"[a-zàâçéèêëîïôûùüÿœ']+|\d+|%", q.lower()[:400]); return w + [a + "_" + b for a, b in zip(w, w[1:])]
def lot_files():
    files = (ROOT / "data").glob("rules_reading_direct_lot[0-9][0-9].jsonl")
    return {path.stem[-2:]: str(path) for path in sorted(files)}


def load(f):
    """Lecture brute, y compris pour le témoin du lot 21 avant réalignement."""
    with open(f, encoding="utf-8") as source:
        return [json.loads(ligne) for ligne in source]


def load_lots():
    """Appliquer les seuls changements v30, aux mêmes rangs dans les 75 lots."""
    files = lot_files()
    if set(files) != {f"{i:02}" for i in range(1, 76)}:
        raise ValueError("75 lots attendus pour le diagnostic v18")
    data = {lot: load(path) for lot, path in files.items()}
    # B3 figure dans la surcharge commune. Vérifier ses clés et son texte,
    # sans l'utiliser pour apprendre le modèle ni pour détecter les décalages.
    data["B3"] = load(ROOT / "data/rules_reading_direct_blind3_ref.jsonl")
    positions = {}
    for lot, rows in data.items():
        for i, row in enumerate(rows):
            k = key(row)
            if k in positions or row["n"] != i:
                raise ValueError(f"clé ou rang source invalide {lot} {i} {k}")
            positions[k] = (lot, i)
    for row in load(ROOT / "data/rules_reading_direct_v30.jsonl"):
        k = key(row)
        if k not in positions:
            raise ValueError(f"clé v30 absente ou répétée {k}")
        lot, i = positions.pop(k)
        old = data[lot][i]
        kind = row["read_kind"]
        carries_rule = kind is not None
        if (any(row[f] != old[f] for f in ("n", "article", "quote"))
                or kind not in CODES.values() or row["carries_rule"] is not carries_rule):
            raise ValueError(f"surcharge v30 invalide {lot} {i} {k}")
        data[lot][i] = row
    del data["B3"]
    return data

def lab(d): return d["read_kind"] if d.get("carries_rule") in (True, "True") and d.get("read_kind") else "NR"
class NB:
    def __init__(s, rows):
        s.cc = collections.Counter(); s.wc = collections.defaultdict(collections.Counter); s.tot = collections.Counter(); V = set()
        for d in rows:
            c = lab(d); s.cc[c] += 1
            for t in set(toks(d["quote"])): s.wc[c][t] += 1; s.tot[c] += 1; V.add(t)
        s.V = len(V); s.C = sorted(s.cc); s.N = sum(s.cc.values())
    def proba(s, q):
        T = set(toks(q)); lp = {}
        for c in s.C:
            den = s.tot[c] + s.V; lp[c] = math.log(s.cc[c] / s.N) + sum(math.log((s.wc[c][t] + 1) / den) for t in T)
        m = max(lp.values()); z = sum(math.exp(v - m) for v in lp.values()); return {c: math.exp(lp[c] - m) / z for c in s.C}
def emis(P, c, K): return math.log(MIX * P.get(c, 0.0) + (1 - MIX) / K)
def viterbi(L, Ps, K):
    n = len(L); S = (-1, 0, 1); INF = -1e18
    def e(i, d):
        j = i + d
        return emis(Ps[j], L[i], K) if 0 <= j < n else emis({}, L[i], K)
    V = [{d: (e(0, d) - (0 if d == 0 else PEN)) for d in S}]; B = [{}]
    for i in range(1, n):
        v = {}; b = {}
        for d in S:
            best = max(S, key=lambda p: V[-1][p] - (0 if p == d else PEN)); v[d] = V[-1][best] - (0 if best == d else PEN) + e(i, d); b[d] = best
        V.append(v); B.append(b)
    d = max(S, key=lambda x: V[-1][x]); path = [d]
    for i in range(n - 1, 0, -1): d = B[i][d]; path.append(d)
    path.reverse(); zones = []; i = 0
    while i < n:
        j = i
        while j < n and path[j] == path[i]: j += 1
        if path[i] != 0 and j - i >= MINZ:
            gain = sum(e(k, path[i]) - e(k, 0) for k in range(i, j)); zones.append(dict(debut=i, fin=j - 1, decalage=path[i], gain_nats=round(gain, 1)))
        i = j
    return zones
def run(test_rows=None, lots=None):
    data = load_lots(); out = {}
    for k in (lots or sorted(data)):
        rows = test_rows if test_rows is not None else data[k]
        nb = NB([d for kk, v in data.items() if kk != k for d in v]); K = len(nb.C)
        Ps = [nb.proba(d["quote"]) for d in rows]; L = [lab(d) for d in rows]
        acc = sum(max(P, key=P.get) == l for P, l in zip(Ps, L)) / len(L)
        out[k] = dict(n=len(L), accord_modele=round(acc, 3), zones=viterbi(L, Ps, K))
        print(k, out[k]["accord_modele"], out[k]["zones"])
    return out
if __name__ == "__main__":
    if sys.argv[1:] == ["test"]:
        avant = load(ROOT/"work_l4v16/rules_reading_direct_lot21_avant_v17.jsonl")
        print("lot21 AVANT réalignement (zones attendues : 103 à 155 et 174 à 231, décalage -1)"); r = run(avant, ["21"])
        json.dump(dict(cas_test_lot21_avant=r["21"]), open(ROOT/"work_l4v18/detect_shift_v18_test.json", "w"), indent=1)
    else:
        json.dump(run(), open(ROOT/"work_l4v18/detect_shift_v18.json", "w"), indent=1)
