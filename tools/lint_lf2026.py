"""L7 : lint rétroactif de la loi de finances pour 2026 (loi n° 2026-103 du 19 février 2026, JORFTEXT000053508155).
Source : versions LEGI (archive du 8 novembre 2026) créées ou modifiées par cette loi, avec la version antérieure.
Écrit results/lint_lf2026.json et data/lint_lf2026_findings.json."""
import json, pathlib, sys, re, collections
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from corpus import ROOT
from legi_reader import load_articles
from refs import extract, norm
L = load_articles(ROOT)
LF, LFDATE = "2026-103", "2026-02-19"
CODES = list(L)
MOIS = "janvier février mars avril mai juin juillet août septembre octobre novembre décembre".split()
def valid_at(code, des, day):
    vs = L.get(code, {}).get(norm(des.replace("İ", "I")), [])
    ok = [v for v in vs if v["etat"] != "MODIFIE_MORT_NE" and v["debut"] <= day < v["fin"]]
    return ok, vs
def url(i): return f"https://www.legifrance.gouv.fr/codes/article_lc/{i}"
touched = []
for code in CODES:
    for k, vs in L[code].items():
        for i, v in enumerate(vs):
            ls = [l for l in v["liens"] if l.get("numtexte") == LF and l["sens"] == "cible" and l["type"] in ("MODIFIE", "CREATION", "ABROGATION", "TRANSFERT")]
            if ls:
                prev = [p for p in vs if p["fin"] == v["debut"] and p["etat"] != "MODIFIE_MORT_NE" and p is not v]
                touched.append(dict(code=code, key=k, v=v, prev=prev[-1] if prev else None, types=sorted({l["type"] for l in ls}), lf_art=sorted({l["num"] for l in ls})))
findings = []
def add(kind, t, msg, quote, new, **kw):
    findings.append(dict(kind=kind, code=t["code"], article=t["v"]["num"], version_debut=t["v"]["debut"], legi_id=t["v"]["id"], url=url(t["v"]["id"]),
                         lf_articles=t["lf_art"], introduced_by_lf=new, message=msg, quote=quote, **kw))
stats = collections.Counter()
for t in touched:
    v, p = t["v"], t["prev"]; day = v["debut"]; body = v["texte"]
    stats["versions"] += 1; stats["created" if "CREATION" in t["types"] and not p else "modified"] += 1
    if day < "2026-02-21": stats["effet_avant_publication"] += 1
    if not body.strip(): continue
    pre = p["texte"] if p else ""
    # 1. renvois vers un article sans version valide à la date d'effet
    art = dict(code=t["code"], title=v["num"], stem=t["key"], path="", body=body)
    for r in extract(art):
        if r.get("status") in ("external",) or r.get("tgt_code") in (None, "ext") or r.get("historical"): continue
        if re.search(r"\d,\d", r["words"]) or r["des"].startswith("0"): continue
        pos = body.find(r["words"]); after = body[pos:pos + 260] if pos >= 0 else ""
        if re.search(r"dans (sa|leur) rédaction|en vigueur (avant|au|jusqu)|antérieure? à", after): stats["ref_historique"] += 1; continue
        ok, vs = valid_at(r["tgt_code"], r["des"], day)
        if ok: continue
        if not vs:
            other = [c for c in CODES if c != r["tgt_code"] and valid_at(c, r["des"], day)[0]]
            # numéro jamais attesté : retenu seulement s'il a la forme d'un article de ce code (pas de L/R/D/A au CGI, pas de chiffres romains)
            if other or re.fullmatch(r"\d{1,2}", r["des"]) or re.match(r"[LRDA]", norm(r["des"])) or re.search(r"\b[IVX]+$", r["des"]): continue
        stats["ref_dead"] += 1
        add("LNT-REF", t, f"Renvoi à {r['tgt_code'].upper()} {r['des']} qui n'a aucune version en vigueur au {day} dans LEGI" + (f" (dernier état : {vs[-1]['etat']})" if vs else " (numéro jamais attesté)"),
            r["words"], r["words"] not in pre, target=r["des"], target_code=r["tgt_code"])
    # 2. dates « jusqu'au » déjà échues au vote de la loi
    for m in re.finditer(r"jusqu'au (\d{1,2})(?:er)? (" + "|".join(MOIS) + r") (\d{4})", body):
        d = f"{m.group(3)}-{MOIS.index(m.group(2))+1:02d}-{int(m.group(1)):02d}"
        if d < LFDATE:
            s = body[max(0, m.start()-160): m.end()+40]
            if re.search(r"(réalisé|intervenu|acquis|conclu|versé|perçu|engagé|déposé|délivré|souscrit|ouvert|achevé|commencé|exercices? clos|signé|émis|payé|constaté|imposition|au titre)", s, re.I):
                stats["date_condition_licite"] += 1; continue
            stats["tmp_spent"] += 1
            add("LNT-TMP", t, f"Échéance « {m.group(0)} » déjà passée au vote de la loi, maintenue dans la version issue de la loi", s.replace("\n", " "), m.group(0) not in pre, date=d)
    # 3. coquilles typographiques introduites
    for rx, lab in [(r"\b(de|la|le|les|des|du|à|et|ou) \1\b", "mot répété"), (r"İ", "lettre İ (U+0130)"), (r"\barticle article\b", "mot répété"), (r"\(\s*\)", "parenthèses vides"), (r" ,", "espace avant virgule")]:
        for m in re.finditer(rx, body):
            q = body[max(0, m.start()-60): m.end()+60].replace("\n", " ")
            new = body[max(0, m.start()-30): m.end()+30] not in pre
            stats["typo"] += 1; add("LNT-TXT", t, f"Coquille : {lab}", q, new)
    # 4. continuité temporelle (trou entre la version antérieure et la nouvelle)
    vs_all = sorted([x for x in L[t["code"]][t["key"]] if x["etat"] != "MODIFIE_MORT_NE"], key=lambda x: x["debut"])
    for a, b in zip(vs_all, vs_all[1:]):
        if a["fin"] < b["debut"] and (b is v or a is p) and a["etat"] not in ("ABROGE", "TRANSFERE", "PERIME"):
            gap = (__import__("datetime").date.fromisoformat(b["debut"]) - __import__("datetime").date.fromisoformat(a["fin"])).days
            stats["gaps"] += 1
            add("LNT-GAP", t, f"Période sans version entre le {a['fin']} et le {b['debut']} ({gap} jours)", "", True, gap_days=gap)
seen = set(); ded = []
for f in findings:
    k = (f["kind"], f["code"], f["article"], f.get("target") or f["quote"][-80:])
    if k in seen: continue
    seen.add(k); ded.append(f)
findings = ded
res = dict(loi="Loi n° 2026-103 du 19 février 2026 de finances pour 2026", jorf="JORFTEXT000053508155", source="LEGI Freemium global 2026-11-08",
           by_code=dict(collections.Counter(t["code"] for t in touched)), lf_articles_touching_codes=len({a for t in touched for a in t["lf_art"]}),
           stats=dict(stats), placeholder_dates=sum(1 for t in touched if t["v"]["debut"] >= "2100"),
           findings_total=len(findings), findings_by_kind=dict(collections.Counter(f["kind"] for f in findings)),
           introduced_by_lf=dict(collections.Counter(f["kind"] for f in findings if f["introduced_by_lf"])))
json.dump(findings, open(ROOT/"data/lint_lf2026_findings.json", "w"), ensure_ascii=False, indent=1)
json.dump(res, open(ROOT/"results/lint_lf2026.json", "w"), ensure_ascii=False, indent=1)
print(json.dumps(res, ensure_ascii=False, indent=1))
for f in findings: print(f["kind"], f["code"], f["article"], f["version_debut"], "NEW" if f["introduced_by_lf"] else "old", "|", f["message"][:110], "|", f["quote"][:150])
