"""L4 (partie mécanique) : paramètres chiffrés typés (taux, montants, durées, dates) avec citation exacte.
La lecture sémantique des règles (obligation, condition, exonération…) n'est pas faite ici : chaque
subdivision porte read=false tant qu'une lecture confirmée ne l'a pas typée."""
import json, re, pathlib, sys, collections
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from corpus import ROOT
D = json.load(open(ROOT/"data/corpus.json")); S = json.load(open(ROOT/"data/subdivs.json"))
NUM = r"(\d{1,3}(?:[ \u00a0\u202f]\d{3})+|\d+)(?:,(\d+))?"
PATS = [("taux", re.compile(NUM + r"\s?%")), ("montant", re.compile(NUM + r"\s?(?:€|euros?\b)")),
        ("duree_ans", re.compile(NUM + r"\s(?:ans?|années?)\b")), ("duree_mois", re.compile(NUM + r"\smois\b")),
        ("duree_jours", re.compile(NUM + r"\sjours?\b"))]
ROLE = [("abattement", r"abattement"), ("plafond", r"plafon|ne peut excéder|dans la limite"), ("seuil", r"seuil|n'excède pas|inférieur|supérieur|excédant"),
        ("taux_impot", r"\btaux\b"), ("reduction", r"réduction d'impôt|crédit d'impôt"), ("exoneration", r"exonér"), ("delai", r"délai|dans les \d+|avant le"),
        ("amende", r"amende|majoration|intérêt de retard")]
WORDNUM = {"un":1,"deux":2,"trois":3,"quatre":4,"cinq":5,"six":6,"sept":7,"huit":8,"neuf":9,"dix":10,"quinze":15,"trente":30}
# Chaque motif exige un chiffre ou l'une des unités de durée écrite après un espace.
CANDIDATE = re.compile(r"\d|\s(?:ans|années?|mois|jours?)\b")
def sentences(par):
    pos = 0
    for m in re.finditer(r"(?<=[.;:])\s+(?=[A-ZÀ-Ý0-9«(])|$", par):
        yield pos, par[pos:m.start() + (1 if m.start() < len(par) else 0)].strip(); pos = m.end()
out = []; read_false = 0
for a in D["articles"]:
    paras = [p for p in a["body"].split("\n") if p.strip()]
    subs = S[f"{a['code']}:{a['stem']}"]; path_at = {}
    cur = []
    for i in range(len(paras)):
        for x in subs:
            if x["para"] == i: cur = x["path"]
        path_at[i] = cur
    for i, par in enumerate(paras):
        for _, sent in sentences(par):
            if not CANDIDATE.search(sent): continue
            params = []
            for m in re.finditer(r"\b(" + "|".join(WORDNUM) + r")\s(ans|années?|mois|jours?)\b", sent):
                k = {"a": "duree_ans", "m": "duree_mois", "j": "duree_jours"}[m.group(2)[0]]
                params.append(dict(kind=k, num=WORDNUM[m.group(1)], den=1, text=m.group(0)))
            for kind, rx in PATS:
                for m in rx.finditer(sent):
                    ent = int(re.sub(r"\D", "", m.group(1))); frac = m.group(2) or ""
                    num = ent * 10**len(frac) + (int(frac) if frac else 0); den = 10**len(frac)
                    params.append(dict(kind=kind, num=num, den=den, text=m.group(0)))
            if not params: continue
            roles = [r for r, rx in ROLE if re.search(rx, sent, re.I)]
            assert sent in a["body"]
            out.append(dict(code=a["code"], stem=a["stem"], article=a["title"] or a["stem"], subdiv="/".join(path_at[i]),
                            quote=sent, params=params, roles=roles, read=False))
json.dump(out, open(ROOT/"data/norms.json", "w"), ensure_ascii=False)
c = collections.Counter(p["kind"] for n in out for p in n["params"])
print(len(out), "phrases chiffrées typées ;", sum(len(n["params"]) for n in out), "paramètres", dict(c))
print("articles avec au moins un paramètre :", len({(n["code"], n["stem"]) for n in out}))
