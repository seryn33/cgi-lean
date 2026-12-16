"""L4 v6 (08/12/2026). Après rules.py (grammaire v5) :
1) chaque règle principale est retypée par le séparateur linéaire appris sur 1 500 règles lues une à une (data/rules_model.json) : basis « apprentissage » ;
2) les règles lues une à une (data/rules_reading_dev.jsonl, data/rules_reading_nontype.jsonl) prennent le type lu : basis « lecture » (trace : kind_v5, read_by) ;
3) les éléments d'énumération héritent du type de leur règle d'introduction ;
4) les subdivisions en vigueur restées « non_type » reçoivent une règle (citation = texte sans étiquette) typée par le modèle, sauf lecture contraire.
v7 (08/12/2026) : le modèle est le typage v7 (priorités du guide v2 puis séparateur mots + caractères, tools/rules_ml_train.py) ; les 1 200 + 200
règles lues au guide v2 (data/rules_reading_v7_train.jsonl, data/rules_reading_v7_blind.jsonl) prennent le type lu (basis « lecture », read_by),
les rares unités lues sans règle gardent le type du modèle avec basis « lecture_sans_regle ».
Réécrit data/rules.json, data/units.json, results/rules_stats.json."""
import json, sys, pathlib, collections, re
sys.path.insert(0, str(pathlib.Path(__file__).parent))
ROOT = pathlib.Path(__file__).resolve().parent.parent
from rules_parallel import map_distinct, predict
from subdiv import PATTERNS
def strip_label(p):
    rest = p.strip()
    for _ in range(4):
        hit = False
        for lvl, rx in PATTERNS:
            m = rx.match(rest)
            if m: rest = rest[m.end():]; hit = True; break
        if not hit: break
    return rest


if __name__ == "__main__":
    D = json.load(open(ROOT/"data/corpus.json")); body = {(a["code"], a["stem"]): a["body"] for a in D["articles"]}
    paras = {k: [p for p in v.split("\n") if p.strip()] for k, v in body.items()}
    rules = json.load(open(ROOT/"data/rules.json")); units = json.load(open(ROOT/"data/units.json"))
    def rd(p): return [json.loads(l) for l in open(p)] if p.exists() else []
    dev = {(d["code"], d["stem"], d["unit"], d["start"]): d for d in rd(ROOT/"data/rules_reading_dev.jsonl")}
    ntr = {(d["code"], d["stem"], d["unit"]): d for d in rd(ROOT/"data/rules_reading_nontype.jsonl")}
    v7 = {}
    for f in ("rules_reading_v7_train.jsonl", "rules_reading_v7_blind.jsonl", "rules_reading_v7_blind2.jsonl"):
        for d in rd(ROOT/"data"/f): d["_f"] = f; v7[(d["code"], d["stem"], d["unit"], d["start"])] = d
    # L4 v9 : lectures directes (lots de production et référence de la graine 60437 ; la lecture A de l'échantillon sert seulement à la mesure)
    import glob as _glob
    dr = {}
    for f in sorted(_glob.glob(str(ROOT/"data/rules_reading_direct_*.jsonl"))):
        if f.endswith("_blind3.jsonl"): continue
        source = pathlib.Path(f)
        for pos, d in enumerate(rd(source)):
            k = d["code"], d["stem"], d["unit"], d["start"]
            d["_f"] = source.name
            if source.name == "rules_reading_direct_v30.jsonl":
                # n est le rang dans le lot initial, répété entre lots.
                # Conserver la lecture source et indexer la révision par ligne.
                old = dr.get(k)
                if (not old or "_revision" in old or not old["carries_rule"]
                        or not d["carries_rule"] or d["read_kind"] == old["read_kind"]
                        or any(d[x] != old[x] for x in ("n", "article", "quote"))):
                    raise ValueError(f"Révision directe v30 incohérente {k}")
                d["_f"] = old["_f"]
                d["_revision"] = f"{source.name}#{pos}"
            dr[k] = d
    # 4) subdivisions non typées
    added = 0; nt_no_rule = 0
    for u in units:
        if u["status"] != "inForce" or u.get("category") != "non_type": continue
        text = paras[(u["code"], u["stem"])][u["idx"]].strip(); core = strip_label(text).strip()
        r = ntr.get((u["code"], u["stem"], u["idx"]))
        if r is not None and not r["carries_rule"]: u["category"] = "non_type_lu_sans_regle"; nt_no_rule += 1; continue
        full = paras[(u["code"], u["stem"])][u["idx"]]; st = full.find(core)
        rules.append(dict(code=u["code"], stem=u["stem"], article=u["article"], unit=u["idx"], path=u["path"], kind=None, kinds=[], start=st, len=len(core), quote=core,
                          basis="apprentissage", origin="non_type"))
        u["rules"] += 1; u["typed"] = True; u["category"] = "regle_non_type_v6"; added += 1
    # 1) 2) règles principales
    nb = collections.Counter()
    main_rules = [r for r in rules if r.get("role") != "element" and r["kind"] != "bareme"]
    pending = []
    for r in main_rules:
        r["kind_v5"] = r["kind"]
        key = (r["code"], r["stem"], r["unit"], r["start"])
        if key in v7:
            d = v7[key]; r["read_by"] = "%s#%d" % (d["_f"], d["n"])
            if d["carries_rule"]: r["kind"] = d["read_kind"]; r["basis"] = "lecture"; r["kind_also"] = d.get("also")
            else: pending.append(r); r["basis"] = "lecture_sans_regle"
        elif key in dr:
            d = dr[key]; r["read_by"] = "%s#%d" % (d["_f"], d["n"])
            if "_revision" in d:
                r["revision"] = d["_revision"]
            if d["carries_rule"]: r["kind"] = d["read_kind"]; r["basis"] = "lecture_directe"; r["kind_also"] = d.get("also")
            else: pending.append(r); r["basis"] = "lecture_sans_regle"
        elif key in dev: r["kind"] = dev[key]["read_kind"]; r["basis"] = "lecture"; r["read_by"] = "rules_reading_dev.jsonl#%d" % dev[key]["n"]
        elif r.get("origin") == "non_type" and (r["code"], r["stem"], r["unit"]) in ntr:
            d = ntr[(r["code"], r["stem"], r["unit"])]; r["kind"] = d["read_kind"]; r["basis"] = "lecture"; r["read_by"] = "rules_reading_nontype.jsonl#%d" % d["n"]
        else: pending.append(r); r["basis"] = "apprentissage"

    # Seules les citations sans type lu passent au modèle. Restituer les résultats
    # dans l'ordre initial avant de transmettre les types aux éléments.
    predictions = map_distinct(predict, (r["quote"] for r in pending), chunksize=32)
    for r in pending:
        r["kind"], source = predictions[r["quote"]]
        if r["basis"] == "apprentissage": r["typed_by"] = source
    # E1b. Les lectures directes sont déjà superposées par dr. Pour les
    # autres sources, garder la provenance et contrôler le type de départ
    # avant de propager les changements aux éléments de liste.
    supplement = ROOT / "data/rules_reading_v30_autres.jsonl"
    from rules_direct import CODES
    CODES_V30 = set(CODES.values()) - {None}
    ajouts = {}
    for d in rd(supplement):
        k = d["code"], d["stem"], d["unit"], d["start"]
        if k in ajouts:
            raise ValueError(f"Clé en double dans {supplement.name} {k}")
        ajouts[k] = d
    for r in main_rules:
        k = r["code"], r["stem"], r["unit"], r["start"]
        if k in ajouts:
            d = ajouts.pop(k)
            if (k in dr
                    or r["kind"] != d["avant"] or r["quote"] != d["quote"]
                    or d["read_kind"] not in CODES_V30 or d["read_kind"] == r["kind"]):
                raise ValueError(f"Révision v30 incohérente {k}")
            r["kind"] = d["read_kind"]
            r["revision"] = f"{supplement.name}#{d['n']}"
            if r.get("kind_also") == r["kind"]:
                r["kind_also"] = None
        r["kinds"] = [r["kind"]] + [k for k in r.get("kinds", []) if k != r["kind"]]
        nb[r["basis"]] += 1
    if ajouts:
        raise ValueError(f"Révision sans règle {next(iter(ajouts))}")
    # 3) éléments
    lastmain = {}
    for r in rules:
        if r.get("role") != "element" and r["kind"] != "bareme": lastmain[(r["code"], r["stem"], r["unit"])] = r["kind"]
    for r in rules:
        if r.get("role") == "element" and r["kind"] != "bareme":
            k = lastmain.get((r["code"], r["stem"], r.get("intro_unit")))
            if k: r["kind_v5"] = r["kind"]; r["kind"] = k; r["kinds"] = [k]
    rules.sort(key=lambda r: (r["code"], r["stem"], r["unit"], r["start"]))
    miss = sum(1 for r in rules if r["quote"] not in body[(r["code"], r["stem"])])
    (ROOT/"data/units.json").write_text(json.dumps(units, ensure_ascii=False)); (ROOT/"data/rules.json").write_text(json.dumps(rules, ensure_ascii=False))
    inf = [u for u in units if u["status"] == "inForce"]
    st = json.load(open(ROOT/"results/rules_stats.json"))
    st.update(categories=dict(collections.Counter(u["category"] for u in inf)), units_typed=sum(u["typed"] for u in inf), units_untyped=sum(not u["typed"] for u in inf),
              rules=len(rules), quotes_not_found=miss, by_kind=dict(collections.Counter(r["kind"] for r in rules)), elements=sum(1 for r in rules if r.get("role") == "element"),
              v6=dict(main_by_basis=dict(nb), v7_lectures_appliquees=sum(1 for r in rules if str(r.get("read_by", "")).startswith("rules_reading_v7")), non_type_added=added, non_type_read_no_rule=nt_no_rule, retyped_vs_v5=sum(1 for r in rules if r.get("kind_v5") and r["kind_v5"] != r["kind"]),
                      model_cv=json.load(open(ROOT/"results/rules_model_cv.json"))))
    json.dump(st, open(ROOT/"results/rules_stats.json", "w"), ensure_ascii=False, indent=1); print("v6", st["v6"], "untyped", st["units_untyped"], "miss", miss)
