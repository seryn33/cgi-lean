"""L4 v9 : typage par lecture directe (un modèle de langage lit chaque règle et applique le guide v2 et ses précisions v3,
data/rules_reading_guide_v2.txt), type prédit masqué, paquets de 10 contrôlés. Protocole : work_l4v9/PROTOCOLE.txt.
  freeze                 : fige la méthode (empreintes du guide, de ce script et du protocole) et la population des règles principales
                           encore typées par apprentissage et jamais lues (work_l4v9/freeze.json).
  draw SEED N NAME       : tire N règles de la population figée (échantillon à l'aveugle) ; pages de production (NAME_pNN.txt), clés avec
                           les types v8 (data/rules.json au tirage), v7 (modèle c474944 archivé), v6 (modèle archivé) et v5.
  ref NAME               : pages de référence de l'échantillon (ordre mélangé, citation entière, alinéa précédent entier) : NAME_ref_pNN.txt.
  batch NAME N           : lot de production : les N premières règles (ordre du corpus) de la population figée ni lues ni tirées.
  ingest NAME OUT [ref]  : lit work_l4v9/NAME_labels.txt (ou NAME_ref_labels.txt), lignes « rang: E1 … E10 », paquets de 10 contrôlés ; écrit OUT."""
import json, sys, pathlib, random, re, glob, hashlib
if __package__:
    from .rules_archives_l4 import chemin
else:
    from rules_archives_l4 import chemin

ROOT = pathlib.Path(__file__).resolve().parent.parent; W = chemin(ROOT, "work_l4v9"); T = ROOT/"tools"
sys.path.insert(0, str(T))
CODES = dict(TX="taux", EX="exoneration", AS="assiette", RD="redevable", FG="fait_generateur", OB="obligation", DL="delai", PR="procedure", SA="sanction",
             DF="definition", RV="renvoi", RT="renvoi_texte", CD="condition", EF="effet", NR=None)
LBL = re.compile(r"^\s*(?:[IVXL]+\.|[A-Z]\.|\d+°|\d+\.|[a-z]\)|[ivx]+\)|-|–|\*)")
MAIN = ("cgi", "an1", "an2", "an3", "an4")
def key(r): return (r["code"], r["stem"], r["unit"], r["start"])
def sha(p): return hashlib.sha256(open(p, "rb").read()).hexdigest()
def seen():
    s = set()
    for f in glob.glob(str(ROOT/"data/rules_sample_reading*.jsonl")) + [str(ROOT/"data/rules_reading_dev.jsonl"), str(ROOT/"data/rules_reading_nontype.jsonl")] + glob.glob(str(ROOT/"data/rules_reading_v7*.jsonl")):
        for l in open(f):
            d = json.loads(l); s.add((d["code"], d["article"], d["quote"][:80]))
    for f in glob.glob(str(chemin(ROOT, "work_l4v7/*_keys.json"))):
        for d in json.load(open(f)): s.add((d["code"], d["article"], d["quote"][:80]))
    return s
def load():
    R = json.load(open(ROOT/"data/rules.json")); D = json.load(open(ROOT/"data/corpus.json"))
    paras = {(a["code"], a["stem"]): [p for p in a["body"].split("\n") if p.strip()] for a in D["articles"]}
    return R, paras
def freeze():
    R, _ = load(); S = seen()
    pop = [list(key(r)) for r in R if r["code"] in MAIN and r.get("role") != "element" and r["kind"] != "bareme" and r.get("basis") == "apprentissage"
           and (r["code"], r["article"], r["quote"][:80]) not in S]
    json.dump(dict(guide_sha256=sha(ROOT/"data/rules_reading_guide_v2.txt"), script_sha256=sha(__file__), protocole_sha256=sha(W/"PROTOCOLE.txt"),
                   population=len(pop), keys=pop), open(W/"freeze.json", "w"), ensure_ascii=False)
    print("population figée", len(pop))
def frozen():
    F = json.load(open(W/"freeze.json")); return F, [tuple(k) for k in F["keys"]]
def marque(p):
    """v14 : classe de la marque de liste d'un alinéa (romain, lettre majuscule, chiffre, degré, lettre minuscule, tiret), None sinon."""
    p = p.strip()
    for cl, rx in (("rom", r"[IVXL]+\.?\s*[-–.]"), ("maj", r"[A-Z]\.\s*[-–]?"), ("deg", r"\d+°"), ("num", r"\d+\.?\s"), ("rmin", r"[ivx]+\)"), ("min", r"[a-z]\)|[a-z]\.\s|[a-z]\s"), ("tir", r"[-–]")):
        if re.match(rx, p): return cl
    return None
def chapeau(ps, u, back=8):
    """v14 : chapeau de liste en contexte = dernier alinéa terminé par « : » dans les 8 précédents, retenu seulement si la règle suit directement le chapeau,
    ou si elle porte une marque de liste et que les alinéas intermédiaires sont des éléments de liste sans division de niveau supérieur (I., A., 1.) d'une autre marque."""
    if not isinstance(u, int) or not 0 <= u < len(ps): return ""
    m = marque(ps[u])
    for j in range(u - 1, max(-1, u - 1 - back), -1):
        if ps[j].rstrip().endswith(":"):
            if j == u - 1: return ps[j].strip()
            if m is None or m in ("rom", "maj"): return ""  # une division I., II., A. n'est pas un élément de la liste d'un autre alinéa
            if marque(ps[j]) == m: return ""  # v14.1 : un alinéa « 1° … : » de même marque est un frère de la règle « 2° », pas son chapeau
            mid = [marque(ps[k]) for k in range(j + 1, u)]
            # rompu par un alinéa hors liste ou par une division de niveau supérieur (I., A., 1.) d'une autre marque que la règle
            return "" if any(c is None or (c in ("rom", "maj", "num") and c != m) for c in mid) else ps[j].strip()
    return ""
def entry(r, paras, k):
    ps = paras.get((r["code"], r["stem"]), []); u = r["unit"]
    prev = ps[u - 1].strip() if LBL.match(r["quote"]) and isinstance(u, int) and 0 < u <= len(ps) else ""
    chap = chapeau(ps, u)
    return dict(rang=k, code=r["code"], stem=r["stem"], article=r["article"], unit=u, start=r["start"], quote=r["quote"], prev=prev,
                chapeau=chap if chap and chap != prev and chap not in r["quote"] else "",
                kind_v8=r["kind"], kind_v5=r.get("kind_v5"), origin=r.get("origin"))
def prod_line(d):
    q = d["quote"].replace("\n", " "); q = q if len(q) <= 320 else q[:260] + " … " + q[-55:]
    pv = d["prev"][:110]
    ch = d.get("chapeau", "")[:160]
    return f"{d['rang']}|{d['article']}|" + (f"[chapeau de liste : {ch}] " if ch else "") + (f"[intro: {pv}] " if pv else "") + q
def pages(name, keys, line, size=50, suffix=""):
    for p in range(0, len(keys), size):
        with open(W/f"{name}{suffix}_p{p//size:02d}.txt", "w") as f:
            for d in keys[p:p+size]: f.write(line(d) + "\n")
def draw(seed, n, name):
    from rules_ml_common import Model
    from rules_v5_krx import KRX
    R, paras = load(); F, pop = frozen(); idx = {key(r): i for i, r in enumerate(R)}
    M7 = Model(chemin(ROOT, "work_l4v9/rules_model_v7.json"), "rules_prio_v7_c474944"); M6 = Model(chemin(ROOT, "work_l4v7/rules_model_v6.json"))
    pick = random.Random(seed).sample(pop, n); keys = []
    for k, kk in enumerate(pick):
        r = R[idx[kk]]; assert r.get("basis") == "apprentissage"
        d = entry(r, paras, k); d["kind_v7"] = M7.predict(r["quote"], KRX); d["kind_v6"] = M6.predict(r["quote"], KRX); keys.append(d)
    json.dump(dict(seed=seed, population=len(pop), keys=keys), open(W/f"{name}_meta.json", "w"), ensure_ascii=False)
    json.dump(keys, open(W/f"{name}_keys.json", "w"), ensure_ascii=False)
    pages(name, keys, prod_line); print(name, "population", len(pop), "tirées", n)
def ref(name):
    keys = json.load(open(W/f"{name}_keys.json")); order = list(range(len(keys))); random.Random(len(keys) * 7919 + 1).shuffle(order)
    rk = [dict(keys[i], rang=j, rang_prod=i) for j, i in enumerate(order)]
    json.dump(rk, open(W/f"{name}_ref_keys.json", "w"), ensure_ascii=False)
    pages(name, rk, lambda d: f"{d['rang']}|{d['article']}|" + (f"[alinéa précédent : {d['prev']}] " if d["prev"] else "") + d["quote"].replace("\n", " "), 25, "_ref")
    print(name, "référence", len(rk))
def done():
    s = set()
    for f in glob.glob(str(ROOT/"data/rules_reading_direct*.jsonl")):
        for l in open(f): d = json.loads(l); s.add((d["code"], d["stem"], d["unit"], d["start"]))
    for f in glob.glob(str(W/"*_keys.json")):
        for d in json.load(open(f)): s.add((d["code"], d["stem"], d["unit"], d["start"]))
    return s
def batch(name, n, code=None):
    # v18 : code facultatif (ex. cgi) pour lire en priorité le code lui-même
    R, paras = load(); F, pop = frozen(); idx = {key(r): i for i, r in enumerate(R)}; dn = done()
    todo = sorted((kk for kk in pop if kk not in dn and (code is None or kk[0] == code)), key=lambda kk: idx[kk])[:n]
    keys = [entry(R[idx[kk]], paras, k) for k, kk in enumerate(todo)]
    json.dump(keys, open(W/f"{name}_keys.json", "w"), ensure_ascii=False); pages(name, keys, prod_line, 30)
    print(name, "lot", len(keys), "reste après ce lot", len([kk for kk in pop if kk not in dn]) - len(keys))
def ingest(name, out, refmode=False):
    kf = W/(f"{name}_ref_keys.json" if refmode else f"{name}_keys.json"); keys = json.load(open(kf)); lab = {}
    for ln in open(W/(f"{name}_ref_labels.txt" if refmode else f"{name}_labels.txt")):
        ln = ln.strip()
        if not ln or ln.startswith("#"): continue
        head, rest = ln.split(":", 1); hp = head.split(None, 1); st = int(hp[0]); toks = rest.split()
        anchors = [a.strip() for a in hp[1].split("/")] if len(hp) > 1 else []
        if re.match(r"lot(0[89]|[1-9]\d)", name) and not refmode:
            # v10 : ancrage obligatoire, articles des rangs 0, 5 et 9 du paquet (détecte les décalages internes quand l'article change)
            assert len(anchors) == 3, ("ancrage manquant", st)
        m23 = re.match(r"lot(\d+)$", name)
        if m23 and int(m23.group(1)) >= 23 and not refmode:
            # v17 : ancrage par article ET premiers mots de la règle, recopiés de la vue par le lecteur (l'article seul, quand il se répète, ne détecte pas un saut de rang)
            assert all("@" in a for a in anchors), ("ancrage sans mots", st)
        for a, off in zip(anchors, (0, 5, 9)):
            art, _, mots = a.partition("@")
            if st + off < len(keys):
                assert art.strip() == keys[st + off]["article"], ("ancrage faux", st + off, art, keys[st + off]["article"])
                if mots.strip():
                    q = re.sub(r"^[\s\-–IVXLA-Z0-9.°)(]*?(?=[A-Za-zÀ-ÿ'«])", "", keys[st + off]["quote"]).lower()
                    w = mots.strip().lower()
                    assert w in keys[st + off]["quote"].lower()[:len(w) + 40], ("ancrage mots faux", st + off, mots, keys[st + off]["quote"][:60])
        assert st % 10 == 0, ("rang de départ", st)
        assert len(toks) == 10 or st + len(toks) == len(keys), ("paquet incomplet", st, len(toks))
        for j, t in enumerate(toks):
            prim, _, sec = t.partition("/")
            assert prim in CODES and (not sec or sec in CODES), ("code inconnu", st + j, t)
            assert st + j not in lab, ("rang en double", st + j); lab[st + j] = (prim, sec)
    with open(out, "w") as f:
        for d in keys:
            if d["rang"] not in lab: continue
            prim, sec = lab[d["rang"]]
            o = dict(n=d["rang"], code=d["code"], stem=d["stem"], article=d["article"], unit=d["unit"], start=d["start"], quote=d["quote"],
                     carries_rule=prim != "NR", read_kind=CODES[prim], also=CODES.get(sec) if sec else None, predicted_v8=d["kind_v8"],
                     predicted_v5=d["kind_v5"], origin=d["origin"],
                     reader="Modèle de langage, " + ("lecture de référence (citation entière, ordre mélangé)" if refmode else "lecture directe de production") + (", guide v2, précisions v3, v4/v4.1 et v5, chapeau de liste en contexte, type prédit masqué" if re.match(r"lot(1[5-9]|[2-9]\d)", name) else ", guide v2 et précisions v3, type prédit masqué"))
            for k in ("kind_v7", "kind_v6", "rang_prod"):
                if k in d: o[k] = d[k]
            f.write(json.dumps(o, ensure_ascii=False) + "\n")
    print(name, "étiquettes", len(lab), "/", len(keys))
if __name__ == "__main__":
    a = sys.argv
    if a[1] == "freeze": freeze()
    elif a[1] == "draw": draw(int(a[2]), int(a[3]), a[4])
    elif a[1] == "ref": ref(a[2])
    elif a[1] == "batch": batch(a[2], int(a[3]), a[4] if len(a) > 4 else None)
    else: ingest(a[2], a[3], len(a) > 4 and a[4] == "ref")
