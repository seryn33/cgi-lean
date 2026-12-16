"""ENF-08 : confronte france-law (e43e5b33f9, 7 déc. 2026) à l'archive LEGI officielle (DILA, 8 nov. 2026).
Écrit data/legi_check.json et data/legi_evidence.json (preuve officielle par défaut REF-01/HIE-01/TXT-02)."""
import json, pathlib, sys, collections
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from corpus import ROOT
from legi_reader import load_articles, en_vigueur, source_active
from refs import norm
L = load_articles(ROOT)
D = json.load(open(ROOT/"data/corpus.json"))
C = D["articles"]
DATE = D.get("fraicheur", "")[:10]
F = json.load(open(ROOT/"data/faults.json"))
def now_live(v): return en_vigueur(v, DATE)
def key(d): return norm(d.replace("İ", "I"))
def legi_url(i): return f"https://www.legifrance.gouv.fr/codes/article_lc/{i}"
# 1. couverture
fl = {(a["code"], key(a["title"])) for a in C if a["status"] == "inForce"}
live = {(c, k) for c in L for k, vs in L[c].items() if any(now_live(v) for v in vs)}
future = {(c, k) for c in L for k, vs in L[c].items() if any(v["etat"] == "VIGUEUR_DIFF" for v in vs)} - live
only_fl = sorted(fl - live); only_legi = sorted(live - fl); future_only = sorted(future - fl)
# 2. preuves pour les renvois
def status(code, tgt):
    vs = L.get(code, {}).get(key(tgt))
    if not vs: return dict(legi="absent", detail="Aucune version de cet article dans LEGI pour ce code (jamais créé sous ce numéro, ou numéro mal écrit).")
    last = vs[-1]
    if DATE:
        passees = [v for v in vs if v["debut"] <= DATE and v["etat"] != "MODIFIE_MORT_NE"]
        if not passees:
            return dict(legi="differe", id=last["id"], debut=last["debut"])
        last = passees[-1]
    if any(now_live(v) for v in vs):
        v = [v for v in vs if now_live(v)][-1]
        return dict(legi="en_vigueur", etat=v["etat"], id=v["id"], url=legi_url(v["id"]), debut=v["debut"])
    acts = [l for l in last["liens"] if l["type"] in ("ABROGATION", "TRANSFERT", "DEPLACEMENT", "TRANSFERE", "ABROGE")]
    if DATE:
        return dict(legi="mort", etat=last["etat"], id=last["id"], url=legi_url(last["id"]),
                    fin=last["fin"], textes=[l for l in acts if l["sens"] == "cible"])
    return dict(legi="mort", etat=last["etat"], id=last["id"], url=legi_url(last["id"]), fin=last["fin"],
                textes=[f'{l["nature"] or ""} n° {l["num"] or "?"} du {l["date"] or "?"} ({l["type"]})' for l in acts][:3])
ev = {}
for f in F:
    if f["kind"] in ("REF-01", "HIE-01"):
        s = status(f["target_code"], f["target"])
        src = L.get(f["code"], {}).get(key(f["article"]))
        live_src = [v for v in (src or []) if source_active(v, DATE)]
        if live_src:
            s["source_id"] = live_src[-1]["id"]; s["source_url"] = legi_url(live_src[-1]["id"])
            s["quote_in_official_text"] = (f["quote"] if DATE else f["quote"].split()[-1]) in live_src[-1]["texte"] if f["quote"] else None
        else: s["source_id"] = None
        ev[f["id"]] = s
    if f["kind"] == "TXT-02":
        src = [v for v in L.get(f["code"], {}).get(key(f["article"]), []) if source_active(v, DATE)]
        t = src[-1]["texte"] if src else ""
        ev[f["id"]] = dict(legi="en_vigueur" if src else "absent", id=src[-1]["id"] if src else None,
                           i_dot_in_official="İ" in t, url=legi_url(src[-1]["id"]) if src else None)
json.dump(ev, open(ROOT/"data/legi_evidence.json", "w"), ensure_ascii=False, indent=1)
res = dict(legi_dump="Freemium_legi_global_20261108-140000.tar.gz", france_law="e43e5b33f9",
    fl_in_force=len(fl), legi_live=len(live), only_france_law=len(only_fl), only_legi=len(only_legi),
    only_france_law_list=only_fl, legi_future_only=len(future_only), only_legi_list=only_legi,
    evidence=collections.Counter(f'{e.get("legi")}' for e in ev.values()),
    by_kind={k: dict(collections.Counter(ev[f["id"]]["legi"] for f in F if f["kind"] == k)) for k in ("REF-01", "HIE-01", "TXT-02")},
    txt02_i_in_official=sum(1 for f in F if f["kind"] == "TXT-02" and ev[f["id"]].get("i_dot_in_official")),
    src_not_live=sum(1 for f in F if f["kind"] in ("REF-01", "HIE-01") and not ev[f["id"]]["source_id"]),
    quote_absent_official=sum(1 for f in F if f["kind"] in ("REF-01", "HIE-01") and ev[f["id"]].get("quote_in_official_text") is False))
if DATE:
    res["legi_dump"] = D["fraicheur"]
    del res["france_law"]
    for k in ("fl_in_force", "only_france_law", "only_france_law_list"):
        res[k.replace("france_law", "corpus").replace("fl_", "corpus_")] = res.pop(k)
json.dump(res, open(ROOT/"data/legi_check.json", "w"), ensure_ascii=False, indent=1)
print({k: v for k, v in res.items() if not k.endswith("_list")})
print("FL seul:", only_fl[:25]); print("LEGI seul:", only_legi[:25])
