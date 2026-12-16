"""L3 : défauts (taxonomie du PRD, section 7). Écrit data/faults.json."""
import json, csv, re, pathlib, sys, collections, datetime
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from corpus import ROOT, FL, CODES
from refs import norm
D = json.load(open(ROOT/"data/corpus.json")); R = json.load(open(ROOT/"data/refs.json")); S = json.load(open(ROOT/"data/subdivs.json"))
ART = {(a["code"], a["stem"]): a for a in D["articles"]}
FOLDER = {c[0]: c[1] for c in CODES}; LABEL = {c[0]: c[2] for c in CODES}
DATE = D.get("fraicheur", "")[:10]
COMMIT = D.get("france_law_commit")
D0 = datetime.date.fromisoformat(DATE) if DATE else datetime.date(2026, 12, 7)
def url(a):
    if DATE:
        return f"https://www.legifrance.gouv.fr/codes/article_lc/{a['source_id']}/{DATE}"
    return f"https://github.com/lexifina/france-law/blob/{COMMIT}/{a['path']}"
F = []
def add(kind, a, basis, quote, **kw):
    assert quote is None or quote in a["body"] or quote in a.get("nota",""), (kind, a["stem"], quote[:60])
    F.append(dict(id=f"{kind}-{len([x for x in F if x['kind']==kind])+1:04d}", kind=kind, family=kind.split("-")[0],
                  code=a["code"], article=a["title"] or a["stem"], stem=a["stem"], path=a["path"], url=url(a),
                  basis=basis, quote=quote, **kw))
def ctx(body, pos, n=220):
    s = max(0, body.rfind("\n", 0, pos) + 1); e = body.find("\n", pos); e = len(body) if e < 0 else e
    seg = body[s:e]
    if len(seg) > n:
        rel = pos - s; seg = body[max(s, pos - n//2): min(e, pos + n//2)]
    return seg

# --- Lexifina : renvois vers dispositions supprimées (preuve d'abrogation et texte responsable)
flags = [] if DATE else list(csv.DictReader(open(FL/"vulnerabilities/data/flags.csv")))
reviewed = {} if DATE else {(r["path"], r["category"], r["reference"]): r for r in csv.DictReader(open(FL/"vulnerabilities/data/reviewed.csv"))}
deleted_ev = collections.defaultdict(list)
for f in flags:
    if f["category"] == "References to deleted provisions":
        m = re.match(r"(\S+) \(removed by (.+)\)", f["reference"])
        if m: deleted_ev[(f["path"], m.group(1).lower())].append(dict(removed_by=m.group(2), date=f["date"]))

# --- REF-01 / HIE-01 (prouvés sur la structure lue)
for r in R:
    if r["status"] != "missing": continue
    a = ART[(r["src_code"], r["src"])]; body = a["body"]
    para = ctx(body, r["pos"], 400)
    in_note = bool(re.match(r"^\s*\(\d\)", para)) or r["how"] == "note"
    if r.get("historical"): screen, strength = "intentionnel_historique", None
    elif in_note: screen, strength = "candidat", "coquille"
    else: screen, strength = "candidat", "forte"
    kind = "HIE-01" if (r["src_code"].startswith("an") and r["tgt_code"] == "cgi") else "REF-01"
    ev = deleted_ev.get((a["path"], norm(r["des"]).replace("-", "").lower()), [])
    add(kind, a, "proved", r["words"], target_code=r["tgt_code"], target=r["des"], context=para,
        lean_theorem=None, in_editor_note=in_note, screen=screen, strength=strength,
        lexifina_deletion=ev, title=f"Renvoi à l'article {r['des']} ({LABEL[r['tgt_code']]}), absent du droit en vigueur")

# --- TXT-02 : caractère étranger dans une désignation (ex. « İ » turc au lieu de « I »)
for a in D["articles"]:
    for m in re.finditer(r"\b\d+(?:\s[a-z]+ies|\sbis|\ster)?\s(İ)(?![\w])", a["body"]):
        add("TXT-02", a, "mechanical", m.group(0), context=ctx(a["body"], m.start()), screen="candidat", strength="coquille",
            title="Lettre « İ » (I pointé turc, U+0130) au lieu de « I » dans une désignation d'article")

# --- MNT-02 : montants en francs
for a in D["articles"]:
    for m in re.finditer(r"\d[\d\s.,]*\s*francs?\b(?!\s*(?:CFP|CFA|pacifique|suisses?))", a["body"]):
        add("MNT-02", a, "mechanical", m.group(0).strip(), context=ctx(a["body"], m.start()), screen="candidat", strength="forte",
            title="Montant exprimé en francs, monnaie disparue")

# --- TMP-01 : « jusqu'au <date> » passée à D0, rédigée au présent
MOIS = dict(janvier=1, février=2, mars=3, avril=4, mai=5, juin=6, juillet=7, août=8, septembre=9, octobre=10, novembre=11, décembre=12)
for a in D["articles"]:
    if a["code"] not in ("cgi", "an1", "an2", "an3", "an4"): continue
    for m in re.finditer(r"jusqu'au (\d{1,2})(?:er)? (" + "|".join(MOIS) + r") (\d{4})", a["body"]):
        dt = datetime.date(int(m.group(3)), MOIS[m.group(2)], int(m.group(1)))
        if dt < D0:
            add("TMP-01", a, "mechanical", m.group(0), context=ctx(a["body"], m.start()), date=str(dt), screen="candidat", strength=None,
                title=f"Échéance passée ({dt.strftime('%d/%m/%Y')}) dans le texte en vigueur")

# --- NUM-01 / NUM-02 sur les subdivisions lues
ROMANS = ["I","II","III","IV","V","VI","VII","VIII","IX","X","XI","XII","XIII","XIV","XV","XVI","XVII","XVIII","XIX","XX"]
for k, subs in S.items():
    code, stem = k.split(":", 1); a = ART[(code, stem)]
    c = collections.Counter(tuple(x["path"]) for x in subs)
    for p, n in c.items():
        if n > 1 and len(p) <= 2:
            add("NUM-01", a, "mechanical", None, subdiv="/".join(p), occurrences=n, screen="candidat", strength="coquille",
                title=f"Subdivision « {' du '.join(reversed(p))} » présente {n} fois (découpage automatique)")
    # trous dans la suite des chiffres romains de premier niveau
    top = [x["path"][0] for x in subs if len(x["path"]) == 1 and x["levels"][0] == 1 and x["path"][0] in ROMANS]
    if top:
        idx = [ROMANS.index(t) for t in dict.fromkeys(top)]
        if idx == sorted(idx):
            missing = [ROMANS[i] for i in range(idx[0], idx[-1]) if i not in idx]
            if missing and idx[0] == 0:
                add("NUM-02", a, "mechanical", None, gap=missing, screen="candidat", strength="coquille",
                    title=f"Suite I, II… interrompue : {', '.join(missing)} absent(s), sans mention d'abrogation")

# --- Signalements Lexifina repris (base mechanical, source déclarée)
CAT = {"Repeal gaps": "TMP-03", "Same-day conflicts": "TMP-05", "Retroactive or pre-publication dates": "TMP-04",
       "Empty periods": "TMP-02", "Stale amounts": "MNT-01", "References to deleted provisions": "REF-LX",
       "References to repealed placeholders": "REF-02", "Dead fines": "LOG-SX", "Duplicate numbering": "NUM-01",
       "Dead currencies": "MNT-02", "Editor notes": "EDT-01", "Lapsed time limits": "TMP-01"}
LX = []
for f in flags:
    code = next((c[0] for c in CODES if f["path"].startswith(f"codes/{c[1]}/")), None)
    if not code: continue
    rv = reviewed.get((f["path"], f["category"], f["reference"]))
    LX.append(dict(id=f"LX-{len(LX)+1:05d}", kind=CAT.get(f["category"], f["category"]), code=code, path=f["path"],
                   category=f["category_fr"], date=f["date"], reference=f["reference"], summary=f["summary"][:400],
                   lexifina_review=(rv or {}).get("review", ""), lexifina_survives=(rv or {}).get("survives_rebuttal", ""),
                   lexifina_note=(rv or {}).get("review_note", "")[:400], basis="mechanical", source="lexifina/france-law vulnerabilities (MIT), commit 1c0156f"))
json.dump(F, open(ROOT/"data/faults.json", "w"), ensure_ascii=False, indent=0)
json.dump(LX, open(ROOT/"data/lexifina_flags.json", "w"), ensure_ascii=False, indent=0)
print(len(F), "défauts propres", dict(collections.Counter((f["kind"], f["basis"], f.get("screen")) for f in F)))
print(len(LX), "signalements Lexifina repris", dict(collections.Counter(x["kind"] for x in LX)))
