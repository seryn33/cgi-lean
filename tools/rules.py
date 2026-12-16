"""L1 + L4 : unités (alinéas rattachés à leur subdivision) et règles typées avec citation exacte.
Typage par grammaire de motifs (base « mechanical ») ; précision mesurée par lecture d'un échantillon (data/rules_sample_reading.jsonl).
Écrit data/units.json et data/rules.json."""
import json, re, pathlib, sys, collections, hashlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from corpus import ROOT
from subdiv import parse, PATTERNS
from rules_parallel import grammar, map_distinct

def strip_label(p):
    rest = p.strip()
    for _ in range(4):
        hit = False
        for lvl, rx in PATTERNS:
            m = rx.match(rest)
            if m: rest = rest[m.end():]; hit = True; break
        if not hit: break
    return rest


def table_row(paras, pi, text):
    return "|" in text or (len(text) < 40 and pi > 0 and "|" in paras[pi-1] + (paras[pi+1] if pi + 1 < len(paras) else ""))


def candidate_texts(articles):
    for article in articles:
        paras = [p for p in article["body"].split("\n") if p.strip()]
        for pi, para in enumerate(paras):
            text = para.strip()
            if len(text) >= 25 and not table_row(paras, pi, text):
                yield text


if __name__ == "__main__":
    D = json.load(open(ROOT/"data/corpus.json"))
    # Seule la grammaire est indépendante. L'héritage des introductions, les
    # tableaux et les citations restent traités dans l'ordre du corpus.
    matches = map_distinct(grammar, candidate_texts(D["articles"]), chunksize=64)
    units, rules = [], []; tables = {}
    for a in D["articles"]:
        paras = [p for p in a["body"].split("\n") if p.strip()]
        subs = {s["para"]: s for s in parse(a["body"])}
        path, status = [], "inForce"; intro = None  # règle d'introduction d'une énumération (phrase finissant par « : »)
        for pi, para in enumerate(paras):
            if pi in subs: path = subs[pi]["path"]; status = "repealed" if subs[pi]["repealed"] else "inForce"
            text = para.strip()
            rep = bool(re.match(r"^\(?\s*(abrogée?s?|supprimée?s?|périmée?s?|sans objet)\b", strip_label(text), re.I)) or bool(re.match(r"^\W*(?:[A-Z0-9]{1,5}|[IVXL]+)\.?\s?[-–]?\s?\(?\s*(?:abrogée?s?|supprimée?s?)\)?\.?\s*$", text, re.I))
            u = dict(code=a["code"], stem=a["stem"], article=a["title"], idx=pi, path=path, status="repealed" if (rep or (pi in subs and status == "repealed")) else "inForce",
                     length=len(text), sha=hashlib.sha256(text.encode()).hexdigest()[:16], rules=0)
            u["category"] = None
            is_table = table_row(paras, pi, text)
            if u["status"] == "inForce" and is_table:
                s0 = text.strip()
                if not re.fullmatch(r"[|\s-]*", s0):
                    head = tables.get(a["stem"]) if tables.get(a["stem"]) and tables[a["stem"]]["last"] == pi - 1 else None
                    if head is None: head = tables[a["stem"]] = dict(unit=pi, last=pi)
                    head["last"] = pi
                    st = text.find(s0)
                    rules.append(dict(code=a["code"], stem=a["stem"], article=a["title"], unit=pi, path=path, kind="bareme", kinds=["bareme"], start=st, len=len(s0), quote=s0,
                                      basis="mechanical", role="element", intro_unit=head["unit"]))
                    u["rules"] += 1; u["category"] = "tableau"
                else: u["category"] = "tableau_separateur"
            elif u["status"] == "inForce":
                for s, kinds in matches.get(text, ()):
                    st = text.find(s)
                    assert st >= 0 and text[st:st+len(s)] == s
                    rules.append(dict(code=a["code"], stem=a["stem"], article=a["title"], unit=pi, path=path, kind=kinds[0], kinds=kinds,
                                      start=st, len=len(s), quote=s, basis="mechanical"))
                    u["rules"] += 1
                if u["rules"] == 0 and intro and len(strip_label(text)) >= 8:
                    s = strip_label(text).strip(); st = text.find(s)
                    rules.append(dict(code=a["code"], stem=a["stem"], article=a["title"], unit=pi, path=path, kind=intro["kind"], kinds=[intro["kind"]],
                                      start=st, len=len(s), quote=s, basis="mechanical", role="element", intro_unit=intro["unit"]))
                    u["rules"] += 1; u["category"] = "enumeration"
                if u["rules"] == 0:
                    core = strip_label(text).strip()
                    prev = [r for r in rules[-200:] if r["stem"] == a["stem"] and r["unit"] < pi and r.get("kind") != "bareme"]
                    prevcat = units[-1].get("category") if units and units[-1]["stem"] == a["stem"] else None
                    listy = core != text.strip() or text.lstrip().startswith(("-", "–", "•")) or (prevcat == "enumeration" and len(core) < 300) or (pi > 0 and paras[pi-1].rstrip().endswith(":") and len(core) < 300)
                    if listy and prev and len(core) >= 8:
                        st = text.find(core)
                        rules.append(dict(code=a["code"], stem=a["stem"], article=a["title"], unit=pi, path=path, kind=prev[-1]["kind"], kinds=[prev[-1]["kind"]],
                                          start=st, len=len(core), quote=core, basis="mechanical", role="element", intro_unit=prev[-1].get("intro_unit", prev[-1]["unit"])))
                        u["rules"] += 1; u["category"] = "enumeration"
                    elif len(core) < 8: u["category"] = "etiquette"
                    elif (len(core) < 90 and not re.search(r"[.;]$", core)) or (core.upper() == core and len(core) < 200): u["category"] = "intitule"
                    elif re.search(r"[;,]$", core) or re.match(r"^(?:Soit|Des?|Du|Aux?|Les?|La)\s", core) and len(core) < 300 and prevcat in ("enumeration", "non_type", "element_orphelin"): u["category"] = "element_orphelin"
                    elif re.match(r"^\(?\d+\)", core) or core.startswith(("Voir", "(1)", "Nota", "NOTA", "Conformément")): u["category"] = "note"
                    else: u["category"] = "non_type"
                else: u["category"] = u["category"] or "regle"
                last = [r for r in rules[-3:] if r["stem"] == a["stem"] and r["unit"] == pi and r.get("role") != "element"]
                if last and text.rstrip().endswith(":"): intro = last[-1]
                elif not (text.rstrip().endswith((";", ",", ":")) or (pi + 1 < len(paras) and re.match(r"^\s*(\d+°|[a-z]\)|[a-z]\.|-)", paras[pi+1]))): intro = intro if text.rstrip().endswith(";") else None
            u["typed"] = u["rules"] > 0
            units.append(u)
    (ROOT/"data/units.json").write_text(json.dumps(units, ensure_ascii=False))
    (ROOT/"data/rules.json").write_text(json.dumps(rules, ensure_ascii=False))
    # vérification EF-11 : chaque citation retrouvée mot pour mot dans le texte de l'article
    body = {(a["code"], a["stem"]): a["body"] for a in D["articles"]}
    miss = sum(1 for r in rules if r["quote"] not in body[(r["code"], r["stem"])])
    inf = [u for u in units if u["status"] == "inForce"]
    cat = collections.Counter(u["category"] for u in units if u["status"] == "inForce")
    st = (dict(categories=dict(cat), units=len(units), units_in_force=len(inf), units_typed=sum(u["typed"] for u in inf), units_untyped=sum(not u["typed"] for u in inf),
               rules=len(rules), quotes_not_found=miss, by_kind=dict(collections.Counter(r["kind"] for r in rules)), elements=sum(1 for r in rules if r.get("role") == "element")))
    json.dump(st, open(ROOT/"results/rules_stats.json", "w"), ensure_ascii=False, indent=1); print(st)
    # L4 v6 : typage appris sur la lecture règle par règle, surcharges « lecture », subdivisions non typées portant une règle
    import runpy; runpy.run_path(str(pathlib.Path(__file__).parent/"rules_v6.py"), run_name="__main__")
