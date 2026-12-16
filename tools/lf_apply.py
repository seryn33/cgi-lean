"""L7 / EF-25, EF-26 : application des instructions encodées (data/lf2026_instructions.json) aux versions LEGI antérieures,
avec localisation des subdivisions (I, A, 1, 1°, a), alinéas et phrases), puis comparaison exacte à la version consolidée.
Texte canonique : espaces normalisés, un alinéa par ligne. Chaque instruction appliquée produit des substitutions
concrètes (position, ancien, nouveau) reprises telles quelles par la couche Lean (tools/gen_lint_lean.py).
Écrit data/lf2026_apply.json et results/lf2026_apply.json."""
from functools import lru_cache
import json, re, pathlib, sys, collections, difflib, os
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from corpus import ROOT
from legi_reader import load_articles
from refs import norm
L = load_articles(ROOT, private_versions=True)
I = json.load(open(ROOT/"data/lf2026_instructions.json"))
def split_compound(I):
    """Instruction composée « Le tableau … est ainsi modifié : - les X et Y lignes sont ainsi rédigées : « … » ; - à la Z colonne de la W ligne, … »
    encodée en une seule opération : on la sépare en une réécriture de lignes et un remplacement dans la cellule visée."""
    out = []
    for i in I:
        m = re.match(r"^(.*?)est ainsi modifié : - (.+?lignes?) sont ainsi rédigées? : « (.+?) » ; - (à la .+)$", i.get("scope") or "")
        if i.get("op") == "replace" and m:
            out.append(dict(i, op="part_rewrite", scope=m.group(2), b="« " + m.group(3) + " »", a=None, compose=True))
            out.append(dict(i, scope=m.group(4), compose=True))
        else: out.append(i)
    return out
I = split_compound(I)
def canon(s):
    s = (s or "").replace("’", "'").replace("İ", "I").replace("\u00a0", " ").replace("\u202f", " ")
    s = re.sub(r"[ \t]+", " ", s); s = re.sub(r" ?\n ?", "\n", s); s = re.sub(r"\n+", "\n", s)
    return s.strip()
def ws(s): return re.sub(r"\s+", " ", canon(s)).strip()
SUF = r"(?:\s(?:bis|ter|quater|quinquies|sexies|septies|octies|nonies|decies|undecies|duodecies|terdecies|quaterdecies|quindecies|[A-Z]{1,2}(?![\wà-üÀ-Ü'’])))*"
MK = [  # (type, rang, regex au début de ligne ou après un marqueur)
 ("roman", 0, re.compile(rf"([IVXL]+{SUF})\s?(?:\.\s?[-–]|\.-|\s[-–]|\.)\s?")),
 ("letter", 1, re.compile(rf"([A-Z]{SUF})\s?(?:\.\s?[-–]|\.-|\.)\s?")),
 ("arabic", 2, re.compile(rf"(\d+{SUF})\s?(?:\.\s?[-–]|\.-|\.(?=\s?[A-ZÀ-ÜÉ«])|\s[-–])\s?")),
 ("degree", 3, re.compile(rf"(\d+°{SUF})\s?(?:[-–]\s?)?")),
 ("lettre", 4, re.compile(rf"([a-z](?:\s(?:bis|ter|quater|quinquies|sexies|septies|octies))?)\)\s?")),
]
RANK = {t: r for t, r, _ in MK}
def markers(T):
    out = []
    for m in re.finditer(r"(?:^|\n)", T):
        p = m.end(); depth = 0
        while p < len(T) and depth < 4:
            hit = None
            for t, r, rx in MK:
                mm = rx.match(T, p)
                if mm and mm.end() > p: hit = (t, mm); break
            if not hit: break
            t, mm = hit
            lab = re.sub(r"\s+", " ", mm.group(1)).strip()
            types = [t] + (["letter"] if t == "roman" and re.fullmatch(r"[IVXL]", lab) else [])
            out.append(dict(pos=p, line=m.end(), types=types, label=lab, cstart=mm.end()))
            p = mm.end(); depth += 1
    return out
ORD = {"premier": 1, "première": 1, "deuxième": 2, "second": 2, "seconde": 2, "troisième": 3, "quatrième": 4, "cinquième": 5, "sixième": 6, "septième": 7,
       "huitième": 8, "neuvième": 9, "dixième": 10, "onzième": 11, "douzième": 12, "treizième": 13, "quatorzième": 14, "quinzième": 15, "seizième": 16}
DESIG = re.compile(rf"\b(?:le|la|les|du|au|aux|des|un|une|l'|à la|à l')\s?(?:même\s)?(\d+°{SUF}|[IVXL]+{SUF}|[A-Z](?:\s(?:bis|ter|quater))?|\d+(?:\s(?:bis|ter|quater|quinquies))?|[a-z](?:\s(?:bis|ter|quater|quinquies))?)(?=[\s,;:)]|$)")
def dtype(lab):
    if "°" in lab: return ["degree"]
    if re.fullmatch(r"[IVXL]+(\s.*)?", lab): return ["roman", "letter"] if re.fullmatch(r"[IVXL](\s.*)?", lab) else ["roman"]
    if re.fullmatch(r"[A-Z](\s.*)?", lab): return ["letter"]
    if re.fullmatch(r"\d+(\s.*)?", lab): return ["arabic"]
    return ["lettre"]
def find_block(T, M, types, lab, win):
    ws_, we = win
    cand = [m for m in M if ws_ <= m["pos"] < we and m["label"] == lab and set(m["types"]) & set(types)]
    if len(cand) != 1:
        if not cand: return None
        cand = cand[:1]  # premier dans l'ordre du texte
    m = cand[0]; t = [x for x in m["types"] if x in types][0]; r = RANK[t]
    nxt = [x for x in M if m["pos"] < x["pos"] < we and x["line"] != m["line"] and min(RANK[y] for y in x["types"]) <= r]
    e = (nxt[0]["line"] - 1) if nxt else we
    return (m["line"] if m["line"] < m["pos"] or True else m["pos"], e)
CUR_RAW = [""]  # texte LEGI brut de la version de départ (structure des lignes de tableau)
ORDL = {"première": 1, "deuxième": 2, "seconde": 2, "troisième": 3, "quatrième": 4, "cinquième": 5, "sixième": 6, "septième": 7, "huitième": 8,
        "neuvième": 9, "dixième": 10, "onzième": 11, "douzième": 12, "dernière": -1, "avant-dernière": -2}
def table_rows(raw, cells=False):
    """Lignes de tableau du texte LEGI brut. Les cellules et les lignes du tableau sont séparées par des suites de lignes vides de
    longueurs différentes selon les versions (cellules contiguës et lignes séparées par 2 lignes vides, ou cellules séparées par 2 et
    lignes par 4) : on retient le seuil r qui donne le tableau le plus long (au moins 3 lignes de 2 cellules courtes ou plus).
    Renvoie la liste des tableaux, chacun liste de lignes en texte canonique (ou listes de cellules si cells=True)."""
    toks = []; run = 0
    for ln in (raw or "").replace("\r", "").split("\n"):
        if not ln.strip(): run += 1; continue
        toks.append((run, ln)); run = 0
    best = []
    for r in sorted({t[0] for t in toks if t[0] > 0}):
        groups = []
        for rb, ln in toks:
            if not groups or rb >= r: groups.append([])
            groups[-1].append((rb, ln))
        tables = []; cur = []; prev = None
        for g in groups:
            if len(g) >= 2 and all(len(canon(x[1])) <= 120 for x in g):
                # ligne de titre fusionnée (une seule cellule) juste avant l'en-tête : elle compte comme une ligne du tableau
                if not cur and prev and len(prev) == 1 and r > 1 and prev[0][0] >= r and len(canon(prev[0][1])) <= 120 \
                        and not canon(prev[0][1]).startswith("(") and not canon(prev[0][1]).endswith((":", ".", ";")): cur.append(prev)
                cur.append(g)
            else:
                if len(cur) >= 3: tables.append(cur)
                cur = []
            prev = g
        if len(cur) >= 3: tables.append(cur)
        if sum(len(t) for t in tables) > sum(len(t) for t in best): best = tables
    def cellsplit(g):
        rs = sorted({x[0] for x in g[1:]}); cut = rs[-1] if rs and rs[-1] > 0 else None
        out = []
        for i, (rb, ln) in enumerate(g):
            if i == 0 or (cut is not None and rb >= cut) or (cut is None and not ln.startswith(("\t", " "))): out.append([])
            out[-1].append(ln)
        return [canon("\n".join(c)) for c in out]
    if cells: return [[cellsplit(g) for g in t] for t in best]
    return [[canon("\n".join(x[1] for x in g)) for g in t] for t in best]
NBW = {"deux": 2, "trois": 3, "quatre": 4, "cinq": 5}
def resolve_rows(T, sc):
    """Portée « la troisième ligne », « les troisième et quatrième lignes », « la dernière ligne » d'un tableau (sans colonne) :
    renvoie (début, fin) dans T des lignes visées, la ligne d'en-tête comptant pour la première ; None si ambigu."""
    m = re.match(r"^\s*(?:(?:La|la|Les|les|A la|à la|Avant la|avant la|Après la|après la)\s)?((?:(?:première|deuxième|seconde|troisième|quatrième|cinquième|sixième|septième|huitième|neuvième|dixième|onzième|douzième|avant-dernière|dernière)(?:\s(?:et|à)\s|,\s)?)+)\s?lignes?\b(.*)$", sc)
    mn = re.match(r"^\s*(?:Les|les)\s(deux|trois|quatre|cinq)\s(premières|dernières)\slignes\b", sc)
    if mn and not re.search(r"\bcolonnes?\b", sc):
        tabs = [t for t in table_rows(CUR_RAW[0]) if T.find("\n".join(t)) >= 0]
        if len(tabs) != 1: return None
        rows = tabs[0]; base = T.find("\n".join(rows)); n = NBW[mn.group(1)]
        if n > len(rows): return None
        sel = range(n) if mn.group(2) == "premières" else range(len(rows) - n, len(rows))
        st = base + sum(len(r) + 1 for r in rows[:sel[0]]); en = st + len("\n".join(rows[sel[0]:sel[-1] + 1]))
        return (st, en)
    if not m or re.search(r"\bcolonnes?\b", sc): return None
    ords = re.findall(r"avant-dernière|dernière|première|deuxième|seconde|troisième|quatrième|cinquième|sixième|septième|huitième|neuvième|dixième|onzième|douzième", m.group(1))
    tabs = [t for t in table_rows(CUR_RAW[0]) if T.find("\n".join(t)) >= 0]
    if len(tabs) != 1: return None
    rows = tabs[0]; base = T.find("\n".join(rows)); pos = []; p = base
    for r in rows: pos.append((p, p + len(r))); p += len(r) + 1
    idx = [ORDL[o] - 1 if ORDL[o] > 0 else len(rows) + ORDL[o] for o in ords]
    if not idx or any(not (0 <= i < len(rows)) for i in idx): return None
    if " à " in m.group(1) or len(idx) == 1 or idx == list(range(min(idx), max(idx) + 1)):
        return (pos[min(idx)][0], pos[max(idx)][1])
    ROWSETS[0] = [pos[i] for i in sorted(idx)]  # lignes non consécutives : portées multiples
    return (pos[min(idx)][0], pos[max(idx)][1])
ROWSETS = [None]
ORDC = r"(première|deuxième|seconde|troisième|quatrième|cinquième|sixième|septième|huitième|dernière|avant-dernière)"
def resolve_cell(T, sc):
    """« à la quatrième colonne de la dernière ligne », « à la dernière ligne de la seconde colonne » : portée de la cellule."""
    mc = re.search(ORDC + r"\scolonne", sc); mr = re.search(ORDC + r"\sligne", sc)
    if not (mc and mr): return None
    tabs = table_rows(CUR_RAW[0], cells=True)
    if len(tabs) != 1: return None
    rows = tabs[0]
    ri = ORDL[mr.group(1)]; ri = ri - 1 if ri > 0 else len(rows) + ri
    if not 0 <= ri < len(rows): return None
    cs = rows[ri]; rt = "\n".join(cs)
    if T.count(rt) != 1: return None  # la ligne visée doit figurer telle quelle, une seule fois, dans le texte courant
    p = T.find(rt)
    ci = ORDL[mc.group(1)]; ci = ci - 1 if ci > 0 else len(cs) + ci
    if not 0 <= ci < len(cs): return None
    p += sum(len(c) + 1 for c in cs[:ci])
    return (p, p + len(cs[ci]))
def resolve(T, scope, parent=None):
    """Renvoie (début, fin, qualité) de la portée dans T, ou None. Portée vide ou « l'article » : tout le texte."""
    sc = (scope or "").replace("’", "'")
    sc = re.sub(r"^\s*(?:(?:[IVXL]+|[A-Z])\.\s?[-–]\s|\d+°\s|[a-z]\)\s|-\s)", "", sc)
    if parent and re.search(r"code|livre|article", parent): parent = None
    sc = re.sub(r"\s(?:de|à) l'article\s.*$", "", sc); sc = re.sub(r"\sdu (?:code|livre)\s.*$", "", sc)
    LAB = r"(\d+°(?:\s(?:bis|ter|quater))?|[IVXL]+(?:\s(?:bis|ter|quater))?|[A-Z](?:\s(?:bis|ter))?|\d+(?:\s(?:bis|ter))?|[a-z](?:\s(?:bis|ter))?)"
    rg = re.match(rf"^\s*(?:Les|les)\s{LAB}\s(à|et)\s(?:les?\s|la\s)?{LAB}(?=[\s,;:]|$)(.*)$", sc)
    if rg and not re.search(r"alinéa|phrase|ligne|colonne", rg.group(4)):
        w1 = resolve(T, "le " + rg.group(1) + rg.group(4), parent); w2 = resolve(T, "le " + rg.group(3) + rg.group(4), parent)
        if w1 and w2 and w1[0] <= w2[0] and (rg.group(2) == "à" or w2[0] - w1[1] <= 2):
            return (w1[0], w2[1])
        return None
    if re.search(r"\blignes?\b", sc) and not re.search(r"\bcolonnes?\b", sc):
        return resolve_rows(T, sc)
    if re.search(r"\bligne\b", sc) and re.search(r"\bcolonne\b", sc) and not re.search(r"alinéa\W.*\b(?:ligne|colonne)|deux fois", sc.split("tableau")[0]):
        w = resolve_cell(T, sc)
        if w: return w
    tm = re.match(r"^\s*(?:Le|le)\stableau\b(.*)$", sc)
    if tm and not re.search(r"\b(?:ligne|colonne)s?\b", sc):
        rest = re.sub(r"\b(?:du|de l')\s?(?:premier|second|deuxième|troisième|quatrième|dernier)\salinéa\b", "", tm.group(1)).strip()
        w0 = resolve(T, rest, parent) if DESIG.search(" " + rest) else ((0, len(T)) if not parent else resolve(T, "", parent))
        if not w0: return None
        lines = []; p = w0[0]
        for ln in T[w0[0]:w0[1]].split("\n"):
            lines.append((p, p + len(ln), ln)); p += len(ln) + 1
        runs = []; cur = []
        for a, b, ln in lines:
            cell = len(ln) <= 90 and not re.search(r"[.;:]$", ln.strip()) and not re.match(r"^(?:[IVXL]+\.|\d+°|[a-z]\)|\d+\.)\s", ln) and ln.strip()
            if cell or (not cur and re.match(r"^\(En .*\)$", ln.strip())): cur.append((a, b))
            else:
                if len(cur) >= 4: runs.append(cur)
                cur = []
        if len(cur) >= 4: runs.append(cur)
        if len(runs) != 1: return None  # tableau introuvable ou ambigu : on refuse
        return (runs[0][0][0], runs[0][-1][1])
    M = markers(T); win = (0, len(T))
    chain = [m.group(1) for m in DESIG.finditer(" " + sc)]
    chain = [c for c in chain if not re.fullmatch(r"\d{3,}", c)]
    def walk(ch, win):
        for lab in reversed(ch):
            b = find_block(T, M, dtype(lab), lab, win)
            if not b: return None
            win = b
        return win
    if not chain and not re.search(r"alinéa|phrase", sc) and not re.match(r"\s*(?:L'article|Le présent article|l'article)?\s*$", sc): return None
    w = walk(chain, win) if chain else win
    if w is None and parent:
        pch = [m.group(1) for m in DESIG.finditer(" " + parent)]
        pw = walk(pch, win)
        if pw: w = walk(chain, pw)
    if w is None: return None
    if not chain and parent and not re.search(r"article|intitulé", sc):
        pch = [m.group(1) for m in DESIG.finditer(" " + parent)]
        pw = walk(pch, win)
        if pw: w = pw
    # alinéa
    am = re.search(r"\b(premier|première|deuxième|second|seconde|troisième|quatrième|cinquième|sixième|septième|huitième|neuvième|dixième|onzième|douzième|treizième|quatorzième|quinzième|seizième|dernier|avant-dernier)\s(alinéa)", sc)
    if am:
        lines = []; p = w[0]
        for ln in T[w[0]:w[1]].split("\n"):
            lines.append((p, p + len(ln))); p += len(ln) + 1
        o = am.group(1)
        idx = -1 if o == "dernier" else (-2 if o == "avant-dernier" else ORD[o] - 1)
        if not (-len(lines) <= idx < len(lines)): return None
        w = lines[idx]
    pm = re.search(r"\b(première|seconde|deuxième|troisième|quatrième|dernière|avant-dernière)\sphrase", sc)
    if pm and re.search(r"phrase.*\bet\b.*phrase", sc): pm = None  # deux phrases visées : on garde le bloc entier
    if pm:
        seg = T[w[0]:w[1]]; spans = []; st = 0
        for m in re.finditer(r"(?<=[.;])\s(?=[A-ZÀ-ÜÉ«])", seg): spans.append((st, m.start())); st = m.end()
        spans.append((st, len(seg)))
        o = pm.group(1); idx = -1 if o == "dernière" else (-2 if o == "avant-dernière" else ORD[o] - 1)
        if not (-len(spans) <= idx < len(spans)): return None
        w = (w[0] + spans[idx][0], w[0] + spans[idx][1])
    if re.search(r"\b(tableau|ligne|colonne|début|intitulé)\b", sc): return None
    return w
def bclean(b):
    b = (b or "").replace("İ", "I").strip()
    b = re.sub(r"^«\s?", "", b); b = re.sub(r"\s?»\s?[;.]?\s*$", "", b)
    m = re.search(r"»\s?[;.]?\s?(?:[A-Z]{1,2}|[IVXL]+|\d+°|[a-z]\))\s?(?:\.|-|–)\s", b)
    if m: b = b[:m.start()]
    m = re.search(r"»\s?[;.]\s?(?!«)(?:\d+°|[a-z]\)|[IVXL]+\.|[A-Z]\.)\s?", b)
    if m: b = b[:m.start()]
    b = re.sub(r"\s[IVXL]+\.$", "", b.strip())
    parts = [p.strip() for p in re.split(r"\s?»?\s?«\s?", b) if p.strip()]
    return canon("\n".join(parts).replace("»", "").strip())
def occ_list(T, a, w, raw, plural):
    pat = (r"(?<![\w])" if a[:1].isalnum() else "") + re.escape(a) + (r"(?![\w])" if a[-1:].isalnum() else "")
    idx = [w[0] + m.start() for m in re.finditer(pat, T[w[0]:w[1]])]
    if not idx: return []
    om = re.search(r"\b(première|deuxième|seconde|troisième|quatrième|dernière)\soccurrence", raw or "")
    if re.search(r"\b(deux|trois|quatre)\soccurrences\b", raw or "") or plural: return idx
    if om:
        o = om.group(1); k = -1 if o == "dernière" else ORD[o] - 1
        return [idx[k]] if -len(idx) <= k < len(idx) else []
    return idx[:1]
PLURAL = re.compile(r"\bet (?:au|à la|aux|à l')\b|\bdeux (?:premiers|derniers)\b|\b(?:deux|trois|quatre) fois\b|\bpartout\b|\baux (?:deux|trois|quatre)\b|\bdes deux\b|\bet [a-z0-9° ]{1,12} alinéas\b|\bet (?:au|à la) (?:fin|première|seconde|dernière)|\bpartout où\b")
def apply_op(T, o):
    """Renvoie (nouveau texte, substitutions, message)."""
    op = o["op"]; raw = o.get("raw", ""); a = canon(o.get("a")); b = canon(o.get("b")) if op in ("replace", "insert") else o.get("b")
    subs = []
    def sub(k, old, new, kind):
        nonlocal T
        assert T[k:k+len(old)] == old
        subs.append((kind, k, old, new)); T = T[:k] + new + T[k+len(old):]
    if op == "rewrite":
        nb = bclean(o.get("b")); nb = re.sub(r"^Art\.\s.{1,40}?\.\s?[-–]\s", "", nb)
        if not nb: return None, [], "texte vide"
        sub(0, T, nb, "remplacement"); return T, subs, "ok (réécriture intégrale)"
    head = raw.split("«")[0] if raw else ""
    if op in ("replace", "delete", "insert"):
        w = resolve(T, o.get("scope") or "", o.get("parent")) if (o.get("scope") or "").strip() else None
        wq = "portée résolue" if w else "texte entier"
        w = w or (0, len(T))
        ks = occ_list(T, a, w, raw, bool(PLURAL.search(head)))
        if not ks and w != (0, len(T)):
            ks = occ_list(T, a, (0, len(T)), raw, bool(PLURAL.search(head))); wq = "texte entier (portée sans le mot)"
        if not ks: return None, [], "mot introuvable"
        for k in sorted(ks, reverse=True):
            if op == "replace":
                if a[:1] in ",;." and b[:1].isalnum() and k > 0 and T[k-1] != " ": sub(k, a, " " + b, "remplacement")
                elif b[:1] in ",;." and a[:1].isalnum() and k > 0 and T[k-1] == " ": sub(k-1, " " + a, b, "remplacement")
                else: sub(k, a, b, "remplacement")
            elif op == "delete":
                if k > 0 and T[k-1] == " ": sub(k-1, " " + a, "", "suppression")
                elif T[k+len(a):k+len(a)+1] == " " and (k == 0 or T[k-1] == "\n"):
                    c = T[k+len(a)+1:k+len(a)+2]
                    if c.islower(): sub(k, a + " " + c, c.upper(), "suppression")
                    else: sub(k, a + " ", "", "suppression")
                else: sub(k, a, "", "suppression")
            else: sub(k, a, a + (b if b[:1] in (",", ".") else " " + b), "insertion")
        return T, subs, f"ok ({len(ks)} occurrence(s), {wq})"
    if op in ("end_rewrite", "end_delete"):
        w = resolve(T, o.get("scope"), o.get("parent"))
        if not w: return None, [], "portée non résolue"
        ks = occ_list(T, a, w, raw, False)
        if not ks: return None, [], "mot introuvable dans la portée"
        k = ks[0] + len(a); end = w[1]
        if op == "end_rewrite": sub(k, T[k:end], " " + bclean(o.get("b")) if not bclean(o.get("b"))[:1] in (",", ".") else bclean(o.get("b")), "remplacement")
        else:
            tail = T[k:end]; keep = tail[-1] if tail[-1:] in (".", ";") else ""
            sub(k, tail, keep, "suppression")
        return T, subs, "ok"
    if op.startswith("part_"):
        scope = re.sub(r"^(?:(?:[IVXL]+|[A-Z])\.\s?[-–]\s|\d+°\s|[a-z]\)\s|-\s)", "", o.get("scope") or "")
        nb = bclean(o.get("b"))
        what = (re.search(r"(?:complétée?s?|ajoutée?s?|insérée?s?|remplacée?s?)\spar\s([^«:]{1,60}?)\sainsi|(?:Il est|Est|Sont)\s(?:ajoutée?s?|insérée?s?)\s([^«:]{1,60}?)\sainsi", raw) or [None])
        wtxt = (what.group(1) or what.group(2) or "") if what and hasattr(what, "group") else ""
        sep = " " if re.search(r"phrase|mots", wtxt) else "\n"
        if op in ("part_complete", "part_append"):
            if op == "part_append" or re.match(r"\s*(?:L'article|Le présent article|Il est)", scope):
                w = resolve(T, "", o.get("parent")) if o.get("parent") and op == "part_append" else (0, len(T))
            else: w = resolve(T, scope, o.get("parent"))
            if not w: return None, [], "portée non résolue"
            sub(w[1], "", sep + nb, "insertion") if False else None
            # insertion à la fin de la portée : substitution du dernier caractère de la portée (certificat non vide)
            k = w[1] - 1
            if k < 0: return None, [], "portée vide"
            sub(k, T[k], T[k] + sep + nb, "insertion"); return T, subs, "ok"
        if op == "part_insert":
            sc2 = re.sub(r"^(?:Après|Avant)\s", "", scope, flags=re.I)
            w = resolve(T, sc2, o.get("parent"))
            if not w: return None, [], "portée non résolue"
            if scope.lower().startswith("avant"):
                sub(w[0], T[w[0]], nb + sep + T[w[0]], "insertion")
            else:
                k = w[1] - 1; sub(k, T[k], T[k] + sep + nb, "insertion")
            return T, subs, "ok"
        ROWSETS[0] = None
        w = resolve(T, scope, o.get("parent"))
        if not w: return None, [], "portée non résolue"
        if op in ("part_rewrite", "part_replace") and ROWSETS[0]:
            # lignes non consécutives : le texte de remplacement est découpé au début de chaque ligne nouvelle, repéré par le libellé
            # de la première cellule de chaque ligne visée (le libellé doit figurer dans le nouveau texte, sinon refus)
            spans = ROWSETS[0]; labs = [T[s0:e0].split("\n")[0] for s0, e0 in spans]; cuts = []
            for lb in labs:
                k = nb.find(lb, cuts[-1] + 1 if cuts else 0)
                if k < 0: return None, [], "lignes non consécutives : libellé introuvable dans le texte nouveau"
                cuts.append(k)
            if cuts[0] != 0: return None, [], "lignes non consécutives : texte nouveau mal découpé"
            parts = [nb[c:(cuts[i+1] if i + 1 < len(cuts) else len(nb))].strip() for i, c in enumerate(cuts)]
            for (s0, e0), pt in sorted(zip(spans, parts), reverse=True): sub(s0, T[s0:e0], pt, "remplacement")
            return T, subs, "ok (lignes non consécutives)"
        if op in ("part_rewrite", "part_replace"):
            if "(le reste sans changement)" in nb: return None, [], "réécriture partielle « le reste sans changement »"
            sub(w[0], T[w[0]:w[1]], nb, "remplacement"); return T, subs, "ok"
        if op == "part_delete":
            s0, e0 = w
            if s0 > 0 and T[s0-1] == "\n": sub(s0-1, T[s0-1:e0], "", "suppression")
            elif e0 < len(T) and T[e0:e0+1] == "\n": sub(s0, T[s0:e0+1], "", "suppression")
            else: sub(s0, T[s0:e0], "", "suppression")
            return T, subs, "ok"
    return None, [], "opération non applicable"
def versions(code, art, lfnum):
    vs = L.get(code, {}).get(norm(art), [])
    posts = [v for v in vs if any(l.get("numtexte") == "2026-103" and l["sens"] == "cible" and l.get("num") == lfnum for l in v["liens"])]
    if not posts:  # repli : lien inscrit dans l'autre sens (« source ») sur la version issue de la LF
        posts = [v for v in vs if any(l.get("numtexte") == "2026-103" and l["sens"] == "source" and l.get("num") == lfnum for l in v["liens"])]
        for v in posts: v["_lien_source"] = True
    if not posts: return None, None, vs
    posts = sorted(posts, key=lambda v: (v["debut"] < "2026-01-01", v["debut"]))  # d'abord les versions issues de 2026
    post = posts[0]; pre = [v for v in vs if v["fin"] == post["debut"] and v["etat"] != "MODIFIE_MORT_NE" and v is not post]
    return (pre[-1] if pre else None), post, vs
def all_pairs(code, art, lfs):
    vs = L.get(code, {}).get(norm(art), [])
    out = []
    for post in [v for v in vs if any(l.get("numtexte") == "2026-103" and l["sens"] == "cible" and l.get("num") in lfs for l in v["liens"])]:
        pre = [v for v in vs if v["fin"] == post["debut"] and v["etat"] != "MODIFIE_MORT_NE" and v is not post]
        if pre: out.append((pre[-1], post))
    return out
def squash(s): return re.sub(r"\s+", "", s.replace("–", "-").replace("—", "-"))
APPLY = ("replace", "delete", "insert", "rewrite", "end_rewrite", "end_delete", "part_complete", "part_append", "part_insert", "part_rewrite", "part_replace", "part_delete")
g0 = collections.defaultdict(list)
for i in I:
    if i["article"] and not i.get("other_text") and not i.get("lecture_seule"): g0[(i["code"], i["article"], i["lf"])].append(i)
groups = collections.OrderedDict(); found = {}
for (code, art, lf), ops in g0.items():
    pre, post, vs = versions(code, art, lf)
    key = (code, art, post["id"]) if post else (code, art, "lf" + lf)
    if key not in groups: groups[key] = ([], []); found[key] = (pre, post, vs)
    groups[key][0].extend(ops); groups[key][1].append(lf)
rows = []
for key, (ops, lfs) in groups.items():
    code, art = key[0], key[1]; pre, post, vs = found[key]
    r = dict(code=code, article=art, lf="+".join(lfs), ops=dict(collections.Counter(o["op"] for o in ops)), n_ops=len(ops))
    if not post and vs and any(o["op"] in APPLY for o in ops):
        # aucune version liée à la LF : on essaie les couples de versions consécutives en vigueur à partir de 2026 ;
        # retenu seulement si le résultat est identique (au sens « squash ») à la version suivante
        for po in [v for v in vs if v["debut"] >= "2026-01-01"]:
            pr = [v for v in vs if v["fin"] == po["debut"] and v["etat"] != "MODIFIE_MORT_NE" and v is not po]
            if not pr: continue
            T = canon(pr[-1]["texte"]); CUR_RAW[0] = pr[-1]["texte"]; ok = 0
            for o in ops:
                if o["op"] not in APPLY: continue
                try: nt, sb, msg = apply_op(T, o)
                except Exception: nt = None
                if nt is not None: T = nt; ok += 1
            if ok and squash(T) == squash(canon(po["texte"])) and T != canon(pr[-1]["texte"]):
                r.update(post_id=po["id"], post_debut=po["debut"], pre_id=pr[-1]["id"], status="identique, version non liée à la LF dans LEGI", n_failed=0)
                break
        if r.get("status"): rows.append(r); continue
    if not post:
        r["status"] = "version LEGI non trouvée" if vs else "article absent de LEGI"; rows.append(r); continue
    r.update(post_id=post["id"], post_debut=post["debut"], pre_id=pre["id"] if pre else None, lien_source=bool(post.get("_lien_source")))
    if all(o["op"] == "repeal" for o in ops):
        r["status"] = "abrogation constatée" if post["etat"] in ("ABROGE", "ABROGE_DIFF") or not post["texte"].strip() else "abrogation non constatée"; rows.append(r); continue
    if any(o["op"] == "create" for o in ops) and not pre: r["status"] = "création constatée"; rows.append(r); continue
    if not pre:
        alt = [x for x in all_pairs(code, art, lfs)]
        if alt: pre, post = alt[0]; r.update(post_id=post["id"], post_debut=post["debut"], pre_id=pre["id"])
    if not pre and any(o["op"] == "rewrite" and "rétabli" in (o.get("raw") or "") for o in ops) and any(v["debut"] < post["debut"] and v["etat"] == "ABROGE" for v in vs):
        r["status"] = "rétablissement constaté"; rows.append(r); continue
    if not pre: r["status"] = "version antérieure non trouvée"; rows.append(r); continue
    def run(pre):
        T = canon(pre["texte"]); CUR_RAW[0] = pre["texte"]; allsubs = []; log = []
        for o in ops:
            if o["op"] not in APPLY: log.append(f"{o['op']} : non applicable"); continue
            try: res = apply_op(T, o)
            except Exception as ex: res = (None, [], f"erreur {ex}")
            nt, sb, msg = res
            log.append(f"{o['op']} : {msg}")
            if nt is not None: T = nt; allsubs += sb
        return T, allsubs, log
    best = None
    for pr, po in [(pre, post)] + [x for x in all_pairs(code, art, lfs) if x[1]["id"] != post["id"]]:
        T, allsubs, log = run(pr); want = canon(po["texte"])
        score = (T == want, squash(T) == squash(want), -abs(len(T) - len(want)))
        if best is None or score > best[0]: best = (score, pr, po, T, allsubs, log)
    staged = 0
    if not best[0][1]:
        # Entrée en vigueur échelonnée : une même disposition de la LF peut produire plusieurs versions LEGI.
        # On cherche, pour chaque couple de versions, le sous-ensemble ordonné d'instructions (choix glouton, dans l'ordre de la LF)
        # qui rapproche le texte de la version visée ; résultat retenu seulement s'il est exact au sens « squash ».
        # Le texte courant est réutilisé après chaque décision. Cache local à cette cible.
        @lru_cache(maxsize=16)
        def dist(a, b): return 1 - difflib.SequenceMatcher(None, a.split(), b.split(), autojunk=False).ratio()
        for pr, po in [(best[1], best[2])] + [x for x in all_pairs(code, art, lfs) if x[1]["id"] != best[2]["id"]]:
            want2 = canon(po["texte"]); T = canon(pr["texte"]); CUR_RAW[0] = pr["texte"]; sb_all = []; lg = []; skipped = 0
            for o in ops:
                if o["op"] not in APPLY: lg.append(f"{o['op']} : non applicable"); continue
                try: nt, sb, msg = apply_op(T, o)
                except Exception as ex: nt, sb, msg = None, [], f"erreur {ex}"
                if nt is not None and dist(nt, want2) < dist(T, want2): T = nt; sb_all += sb; lg.append(f"{o['op']} : {msg}")
                elif nt is not None: lg.append(f"{o['op']} : ok (différée, autre version)"); skipped += 1
                else: lg.append(f"{o['op']} : {msg}")
            if squash(T) == squash(want2) and skipped:
                best = ((T == want2, True, 0), pr, po, T, sb_all, lg); staged = skipped; break
    _, pre, post, T, allsubs, log = best; want = canon(post["texte"])
    r["deferred_ops"] = staged
    r.update(post_id=post["id"], post_debut=post["debut"], pre_id=pre["id"])
    r["apply_log"] = log
    failed = sum(1 for x in log if not re.search(r": ok", x))
    table_ok = any(re.match(r"\s*(?:Le|le)\stableau", o.get("scope") or "") or re.search(r"\blignes?\b", o.get("scope") or "") for o in ops) and any(": ok" in x for x in log)
    if staged and squash(T) == squash(want): r["status"] = "identique, entrée en vigueur échelonnée"
    elif table_ok and T != want and squash(T) == squash(want): r["status"] = "identique au découpage des cellules de tableau près"
    elif T == want: r["status"] = "identique"
    elif ws(T) == ws(want): r["status"] = "identique aux espaces et alinéas près"
    elif squash(T) == squash(want): r["status"] = "identique à la typographie près (corrections DILA)"
    else:
        r["status"] = "écart" if failed == 0 else "écart (instructions non appliquées)"
        k = next((j for j, (x, y) in enumerate(zip(T, want)) if x != y), min(len(T), len(want)))
        r["diff_at"] = k; r["got"] = T[max(0, k-100):k+140]; r["want"] = want[max(0, k-100):k+140]
    r["n_failed"] = failed
    r["pre"] = canon(pre["texte"]); r["post"] = want
    r["subs"] = [list(s) for s in allsubs]
    r["whole_rewrite"] = any(o["op"] == "rewrite" for o in ops)
    rows.append(r)
json.dump(rows, open(ROOT/"data/lf2026_apply.json", "w"), ensure_ascii=False, indent=0)
inscope = [i for i in I if not i.get("other_text")]
S = dict(instructions_total=len(I), instructions_other_texts=len(I) - len(inscope), instructions_in_scope=len(inscope),
         instructions_by_op=dict(collections.Counter(i["op"] for i in inscope)),
         instructions_without_target=sum(1 for i in inscope if not i["article"]), unencoded=sum(1 for i in inscope if i["op"] == "unencoded"), read_l7=sum(1 for i in I if i.get("lecture_l7")), read_only_l7=sum(1 for i in I if i.get("lecture_seule")), out_of_scope_l7=sum(1 for i in I if i.get("hors_champ_l7")),
         targets=len(rows), status=dict(collections.Counter(r["status"] for r in rows)),
         ops_applied=sum(sum(1 for x in r.get("apply_log", []) if ": ok" in x) for r in rows),
         ops_failed=sum(r.get("n_failed", 0) for r in rows))
json.dump(S, open(ROOT/"results/lf2026_apply.json", "w"), ensure_ascii=False, indent=1)
print(json.dumps(S, ensure_ascii=False))
