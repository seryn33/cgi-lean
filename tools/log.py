"""L5 : détecteurs LOG (logique) et REF-05.
LOG-01 : plage « articles X à Y » inversée (X après Y dans l'ordre officiel des désignations).
LOG-02 : dérogations croisées (A déroge à B et B déroge à A).
REF-05 : article qui se cite lui-même par son numéro (au lieu de « présent article »).
Écrit data/log_faults.json (candidats, avant lecture)."""
import json, re, pathlib, sys, collections
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from corpus import ROOT
from refs import norm
R = json.load(open(ROOT/"data/refs.json"))
C = {(a["code"], a["stem"]): a for a in json.load(open(ROOT/"data/corpus.json"))["articles"]}
LAT = "bis ter quater quinquies sexies septies octies nonies decies undecies duodecies terdecies quaterdecies quindecies sexdecies septdecies octodecies novodecies vicies unvicies duovicies tervicies quatervicies quinvicies sexvicies septvicies octovicies novovicies tricies".split()
def okey(d):
    """Clé d'ordre officiel : préfixe, numéros, puis suffixes (0 < 0 A < A ; bis < ter < …)."""
    s = norm(d).replace("*", "")
    m = re.match(r"^([LRDA]?)(\d+)(.*)$", s)
    if not m: return None
    pre, n, rest = m.groups(); out = [pre, int(n)]
    for tok in [t for t in re.split(r"-", rest) if t]:
        if tok.isdigit(): out += [(0, int(tok))]
        elif tok.lower() in LAT: out += [(1, LAT.index(tok.lower()))]
        elif re.fullmatch(r"0+", tok): out += [(-1, 0)]
        elif re.fullmatch(r"[A-Z]{1,4}\d*", tok): out += [(2, len(re.sub(r"\d", "", tok)), tok)]
        else: return None
    return out
def cmp(a, b):
    for x, y in zip(a, b):
        if x == y: continue
        try: return -1 if x < y else 1
        except TypeError: return -1 if str(x) < str(y) else 1
    return (len(a) > len(b)) - (len(a) < len(b))
out = []
# LOG-01
prev = None
for r in R:
    if r.get("range_end") and prev and prev["src"] == r["src"] and prev["pos"] == r["pos"] and r.get("tgt_code") == prev.get("tgt_code") and r.get("tgt_code") != "ext":
        a, b = okey(prev["des"]), okey(r["des"])
        if a and b and a[0] == b[0] and cmp(a, b) > 0:
            art = C[(r["src_code"], r["src"])]
            i = art["body"].find(r["words"])
            out.append(dict(kind="LOG-01", code=r["src_code"], stem=r["src"], article=art["title"], quote=r["words"],
                            context=art["body"][max(0, i-150): i+len(r["words"])+100], lo=prev["des"], hi=r["des"]))
    if not r.get("range_end"): prev = r
# LOG-02
der = collections.defaultdict(set)
for a in C.values():
    for m in re.finditer(r"[Pp]ar dérogation (?:aux dispositions )?(?:à l'article|aux articles|au [^,]{0,40}? de l'article|du [^,]{0,30}? de l'article)\s+((?:[LRDA]\.?\s?)?\d+(?:[ \-][A-Za-z0-9]+){0,3})", a["body"]):
        tgt = norm(re.split(r"\s+(?:du|de|et|,)\b", m.group(1))[0])
        if tgt != a["stem"]: der[(a["code"], a["stem"])].add((a["code"], tgt))
for x, ts in der.items():
    for y in ts:
        if x in der.get(y, set()) and x < y:
            out.append(dict(kind="LOG-02", code=x[0], stem=x[1], article=C[x]["title"], other=C[y]["title"] if y in C else y[1],
                            quote=f"{C[x]['title']} déroge à {y[1]} et réciproquement", context=""))
# REF-05
for r in R:
    if r.get("status") == "ok" and r.get("tgt") == r["src"] and r.get("tgt_code") == r["src_code"]:
        art = C[(r["src_code"], r["src"])]; i = r["pos"]
        out.append(dict(kind="REF-05", code=r["src_code"], stem=r["src"], article=art["title"], quote=r["words"], context=art["body"][max(0, i-150): i+200]))
json.dump(out, open(ROOT/"data/log_faults.json", "w"), ensure_ascii=False, indent=0)
print(collections.Counter(o["kind"] for o in out))
for o in out:
    if o["kind"] != "REF-05": print(o["kind"], o["code"], o["article"], "|", o["quote"], "|", o["context"].replace("\n", " ")[:220])
