"""L7 : trace de chaque instruction dans la version consolidée, pour les articles en écart.
Pour chaque opération : remplacement ou insertion -> les mots nouveaux figurent-ils dans la version consolidée (et plus souvent qu'avant) ?
suppression -> les mots supprimés sont-ils moins fréquents qu'avant ? réécriture -> le début du nouveau texte figure-t-il dans la version consolidée ?
Un article dont toutes les opérations sont tracées a été consolidé conformément ; l'écart vient alors du moteur (portée, occurrence, ligne de tableau)."""
import json, re, pathlib, sys, collections
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from corpus import ROOT
import importlib.util
spec = importlib.util.spec_from_file_location("lfa", ROOT/"tools/lf_apply.py")
src = (ROOT/"tools/lf_apply.py").read_text()
ns = {"__file__": str(ROOT/"tools/lf_apply.py")}
exec(src.split("def versions(")[0].replace("if __name__", "if False"), ns)  # fonctions canon, bclean
canon, bclean = ns["canon"], ns["bclean"]
R = json.load(open(ROOT/"data/lf2026_apply.json"))
I = json.load(open(ROOT/"data/lf2026_instructions.json")); I = I if isinstance(I, list) else I["instructions"]
def sq(s): return re.sub(r"\s+", " ", (s or "").replace("–", "-")).strip()
out = []
for r in R:
    if not r["status"].startswith("écart"): continue
    pre, post = sq(r.get("pre")), sq(r.get("post"))
    ops = [x for x in I if x.get("code") == r["code"] and x.get("article") == r["article"] and x.get("lf") in r["lf"].split("+") and not x.get("other_text")]
    tr = []
    for o in ops:
        op = o["op"]; a = sq(canon(o.get("a"))); b = sq(canon(o.get("b"))) if op in ("replace", "insert") else sq(bclean(o.get("b")))
        if op in ("replace", "insert") and b:
            t = post.count(b) > pre.count(b) or (b in post and op == "replace" and a and post.count(a) < pre.count(a))
        elif op == "delete" and a: t = post.count(a) < pre.count(a)
        elif op in ("rewrite", "part_rewrite", "part_replace", "part_complete", "part_append", "part_insert", "end_rewrite") and b:
            frag = b[:60]; t = frag in post and (post.count(frag) > pre.count(frag) or op == "rewrite")
        elif op in ("part_delete", "end_delete"): t = None
        else: t = None
        tr.append(dict(op=op, raw=o.get("raw", "")[:300], trace=t))
    nt = [x for x in tr if x["trace"] is False]
    cls = "consolidation tracée (écart imputable au moteur)" if tr and not nt and all(x["trace"] for x in tr) else ("instruction sans trace dans la version consolidée (à lire)" if nt else "trace indéterminée")
    out.append(dict(code=r["code"], article=r["article"], lf=r["lf"], status=r["status"], pre_id=r.get("pre_id"), post_id=r.get("post_id"), post_debut=r.get("post_debut"), classe=cls, ops=tr))
json.dump(out, open(ROOT/"data/lf2026_trace.json", "w"), ensure_ascii=False, indent=1)
c = collections.Counter(o["classe"] for o in out); print(dict(c))
for o in out:
    if o["classe"].startswith("instruction sans"):
        for x in o["ops"]:
            if x["trace"] is False: print("--", o["code"], o["article"], "lf", o["lf"], o["post_debut"], "|", x["op"], "|", x["raw"][:230])
