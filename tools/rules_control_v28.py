"""L4 v28 : contrôle aveugle v28 à lecteur séparé, sur les lots 38 à 75 RELUS règle par règle (relecture manuelle du 09/12/2026, CGI et annexe IV), après les corrections v27 et la relecture des restes v27.
  draw    : tire 60 règles (graine 330421, tirée au hasard le 09/12/2026 par secrets.randbelow et jamais utilisée) parmi les lots 38 à 75, hors les règles des contrôles v12 à v27 (14 dossiers), stratifié :
            45 du CGI (lots 38 à 71 et parties CGI, au plus 2 par article et 2 par lot),
            15 de l'annexe IV (code an4, lots 72 à 75, au plus 3 par article) ;
            écrit work_l4v28/controle_aveugle/ (pages sans type, ordre mélangé, citation entière, contexte de liste v28, guide complet, consignes)
            et, À PART, work_l4v28/correspondance_rang_regle.json (rang -> code, stem, unit, start, article, lot ; sans aucun type).
            Les trois défauts de page résiduels de l'analyse v27 sont corrigés (contexte_v28) : (1) chapeau à plus de 6 alinéas : la recherche remonte jusqu'à 25 alinéas tant que
            les alinéas franchis sont des éléments (marque, ou fin par « ; » ou « , ») ; (2) chapeau supérieur faux : un alinéa sans marque terminé par « : » n'est un chapeau supérieur
            que s'il ouvre une liste du niveau cherché ou d'un niveau supérieur (l'alinéa suivant a une marque de rang <= celui de la liste) ; (3) alinéa sans aucun contexte : l'alinéa précédent est montré.
            Aucun type ni indice de type n'est affiché.
  measure : lit work_l4v28/controle_aveugle/etiquettes_lecteur.txt (ancrage article@mots), refuse toute ancre fausse,
            compare aux lectures relues ; écrit results/rules_control_v28.json (refuse d'écraser ; vérifie empreintes).
  Le contrôle doit être lu par un lecteur séparé qui n'a jamais vu les étiquettes ; ce script ne type rien."""
import json, sys, pathlib, random, re, collections, hashlib
if __package__:
    from .rules_archives_l4 import chemin
else:
    from rules_archives_l4 import chemin

ROOT = pathlib.Path(__file__).resolve().parent.parent; W = chemin(ROOT, "work_l4v28"); A = W/"controle_aveugle"
CODES = dict(TX="taux", EX="exoneration", AS="assiette", RD="redevable", FG="fait_generateur", OB="obligation", DL="delai", PR="procedure", SA="sanction",
             DF="definition", RV="renvoi", RT="renvoi_texte", CD="condition", EF="effet", NR=None)
LOTS = tuple(f"{i}" for i in range(38, 76)); SEED = 330421
LBL = re.compile(r"^\s*(?:[IVXL]+\.|[A-Z]\.|\d+°|\d+\.|[a-z]\)|[ivx]+\)|-|–)")
import importlib.util as _iu
_src = open(ROOT/"tools/rules_direct.py").read(); _ns = {"__file__": str(ROOT/"tools/rules_direct.py"), "__name__": "rd"}
exec(compile(_src[:_src.find("\nif __name__")] if "\nif __name__" in _src else _src, "rules_direct", "exec"), _ns)
chapeau = _ns["chapeau"]
marque = _ns["marque"]
RANK = {"rom": 0, "maj": 1, "num": 2, "deg": 3, "min": 4, "rmin": 5, "tir": 6}
MAXL = 260
def chapeau_v26(ps, u):
    """Chapeau de liste SANS limite de distance (défaut de page relevé par l'analyse v25, results/rules_control_v25_analyse.json). Renvoie (texte, distance en alinéas).
    1. alinéa précédent terminé par « : » ; 2. élément de tableau de nomenclature (alinéa précédent « | ») : chapeau = dernier alinéa de division (I., 1., A., 1°) long hors tableau ;
    3. élément à marque de liste : dernier alinéa précédent terminé par « : » de marque supérieure ou sans marque, sans limite, en sautant les frères et les sous-éléments,
       rompu par un alinéa sans marque non terminé par « : » ou par une division de niveau supérieur. Ne regarde aucun type."""
    if not isinstance(u, int) or not 0 <= u < len(ps): return "", 0
    if u > 0 and ps[u - 1].rstrip().endswith(":"): return ps[u - 1].strip(), 1
    if u >= 2 and ps[u - 1].strip() == "|":
        for j in range(u - 2, -1, -1):
            p = ps[j].strip()
            if marque(p) in ("rom", "maj", "num", "deg") and len(p) > 60 and "|" not in p: return p, u - j
        return "", 0
    m = marque(ps[u])
    if m is None or m in ("rom", "maj"): return "", 0
    for j in range(u - 1, -1, -1):
        p = ps[j].strip(); mj = marque(p)
        if mj == m: continue
        if p.endswith(":") and (mj is None or RANK[mj] < RANK[m]): return p, u - j
        if mj is None or RANK[mj] < RANK[m]: break
    return "", 0
def remonter(ps, j0, m, limite=400):
    """v28 : plus proche alinéa AVANT j0 terminé par « : », de marque supérieure à m, en sautant les frères, les sous-éléments et les alinéas sans marque intercalés.
    Défaut 2 de l'analyse v27 (chapeau supérieur faux : « Aux fins du présent d : ») : un alinéa SANS marque terminé par « : » n'est retenu que s'il ouvre une liste du niveau m ou d'un niveau
    supérieur, c'est-à-dire si l'alinéa qui le suit a une marque de rang <= celui de m ; il ne ferme plus la remontée dans le cas contraire (il est sauté).
    S'arrête sur une division de rang supérieur non terminée par « : »."""
    for j in range(j0 - 1, max(-1, j0 - 1 - limite), -1):
        p = ps[j].strip(); mj = marque(p)
        if mj == m: continue
        if p.endswith(":"):
            if mj is not None and (m is None or RANK[mj] < RANK[m]): return j
            if mj is None:
                nxt = marque(ps[j + 1]) if j + 1 < len(ps) else None
                if m is None or (nxt is not None and RANK[nxt] <= RANK[m]): return j
                continue
        if mj is not None and m is not None and RANK[mj] < RANK[m]: break
    return None
def contexte_v28(ps, u):
    """v28 (v27 + trois corrections) : renvoie (chapeaux supérieurs [textes, du plus haut au plus bas], chapeau le plus proche (texte), indice du chapeau, alinéa précédent montré (bool)).
    Ne regarde aucun type.
    1. alinéa précédent terminé par « : » : c'est le chapeau (même s'il est lui-même un élément de liste : il n'est plus filtré) ;
    2. élément de tableau de nomenclature : comme v26 ;
    3. élément à marque : remontée v27 (alinéas sans marque intercalés sautés) ;
    4. élément sans marque (défaut 3 : annexe IV 35 « Lors de toute modification … ») dont l'alinéa précédent ressemble à un élément (marque, ou fin par « ; » ou « , ») :
       plus proche alinéa terminé par « : » dans les 6 alinéas qui précèdent, sans tenir compte des marques ; l'alinéa précédent est montré.
    Puis, si le chapeau est lui-même un élément de liste (défaut 1, liste dans une liste), on ajoute le ou les chapeaux supérieurs (3 niveaux au plus)."""
    if not isinstance(u, int) or not 0 <= u < len(ps): return [], "", None, False
    jc = None; prev_ok = False
    if u > 0 and ps[u - 1].rstrip().endswith(":"): jc = u - 1
    elif u >= 2 and ps[u - 1].strip() == "|":
        for j in range(u - 2, -1, -1):
            p = ps[j].strip()
            if marque(p) in ("rom", "maj", "num", "deg") and len(p) > 60 and "|" not in p: jc = j; break
    else:
        m = marque(ps[u])
        if m is not None and m not in ("rom", "maj"): jc = remonter(ps, u, m)
        elif m is None and u > 0:
            pv = ps[u - 1].strip()
            if marque(pv) is not None or pv.endswith((";", ",")):
                prev_ok = True
                for j in range(u - 1, max(-1, u - 26), -1):   # v28 : jusqu'à 25 alinéas (6 avant)
                    pj = ps[j].rstrip()
                    if u - j > 6 and not ps[u].rstrip().endswith((";", ",")): break   # au-delà de 6 : seul un élément qui finit par « ; » ou « , » est rattaché
                    if pj.endswith(":"): jc = j; break
                    if u - j > 6 and not (marque(pj) is not None or pj.endswith((";", ","))): break   # au-delà de 6 : seule une suite d'éléments est franchie
    if jc is None: return [], "", None, prev_ok
    sup = []; j = jc
    for _ in range(3):
        mj = marque(ps[j])
        if mj is None or mj in ("rom", "maj"): break
        k = remonter(ps, j, mj)
        if k is None: break
        sup.insert(0, ps[k].strip()); j = k
    return sup, ps[jc].strip(), jc, prev_ok
def resume(ch):
    """Résume sur une ligne un chapeau long : début et fin du texte du chapeau, sans rien ajouter (aucun mot du préparateur)."""
    ch = re.sub(r"\s+", " ", ch).strip()
    if len(ch) <= MAXL: return ch
    h = ch[:130].rsplit(" ", 1)[0]; t = ch[-150:].split(" ", 1)[-1]
    return h + " […] " + t
def debut_phrase(ps, u, start, quote):
    """Quand la citation est un fragment (elle commence après le début de l'alinéa : après « ; », après un point, etc.), montre ce qui la précède dans l'alinéa
    (début de la phrase), résumé sur une ligne : au plus 300 caractères, coupés au mot."""
    if not isinstance(u, int) or not 0 <= u < len(ps) or not isinstance(start, int) or start <= 0: return ""
    avant = re.sub(r"\s+", " ", ps[u][:start]).strip()
    if len(avant) < 8 or LBL.fullmatch(avant + " ") or re.fullmatch(r"[IVXL\dA-Za-z°.)\- –]{1,8}", avant): return ""
    return avant if len(avant) <= 300 else "… " + avant[-300:].split(" ", 1)[-1]
PRIOR = tuple(sorted(p.parent.name for p in chemin(ROOT, "work_l4v28").parent.glob("work_l4v*/correspondance_rang_regle.json") if p.parent.name != "work_l4v28"))  # contrôles v12 à v27 (14 dossiers)
def first():
    seen = set()
    for f in PRIOR:
        p = ROOT/f/"correspondance_rang_regle.json"
        if p.exists():
            seen |= {(r["code"], r["stem"], r["unit"], r["start"]) for r in json.load(open(p))["regles"]}
    out = []
    for lot in LOTS:
        path = ROOT/f"data/rules_reading_direct_lot{lot}.jsonl"
        if not path.exists(): continue
        out += [d for d in (json.loads(l) for l in open(path)) if (d["code"], d["stem"], d["unit"], d["start"]) not in seen]
    return out
def num(stem):
    m = re.match(r"(\d+)", stem); return int(m.group(1)) if m else 0
def grp(o):
    return "annexe_IV" if o["code"] == "an4" else "CGI"
QUOTA = {"CGI": (45, 2), "annexe_IV": (15, 3)}
def draw():
    assert len(PRIOR) == 14, PRIOR
    F = first(); lot_of = {}
    for lot in LOTS:
        p = ROOT/f"data/rules_reading_direct_lot{lot}.jsonl"
        if p.exists():
            for d in (json.loads(l) for l in open(p)): lot_of[(d["code"], d["stem"], d["unit"], d["start"])] = lot
    perlot = collections.Counter(); order = list(range(len(F))); random.Random(SEED).shuffle(order)
    per = collections.Counter(); pick = []; nb = collections.Counter()
    for i in order:
        g = grp(F[i]); q, cap = QUOTA[g]
        lk = lot_of[(F[i]["code"], F[i]["stem"], F[i]["unit"], F[i]["start"])]
        if nb[g] < q and per[F[i]["article"]] < cap and (g != "CGI" or perlot[lk] < 2):
            pick.append(i); per[F[i]["article"]] += 1; nb[g] += 1; perlot[lk] += 1
        if len(pick) == 60: break
    assert len(pick) == 60, (nb, len(pick))
    random.Random(SEED + 1).shuffle(pick)
    D = json.load(open(ROOT/"data/corpus.json")); paras = {(a["code"], a["stem"]): [p for p in a["body"].split("\n") if p.strip()] for a in D["articles"]}
    key_to_lot = {}
    for lot in LOTS:
        path = ROOT/f"data/rules_reading_direct_lot{lot}.jsonl"
        if not path.exists(): continue
        for d in (json.loads(l) for l in open(path)):
            key_to_lot[(d["code"], d["stem"], d["unit"], d["start"])] = lot
    corr = []; lines = []; ctx_stats = collections.Counter(); nouveaux = []
    for j, i in enumerate(pick):
        o = F[i]; ps = paras.get((o["code"], o["stem"]), []); u = o["unit"]
        prev = ps[u - 1].strip() if isinstance(u, int) and 0 < u <= len(ps) and LBL.match(o["quote"]) else ""
        corr.append(dict(rang=j, code=o["code"], stem=o["stem"], article=o["article"], unit=u, start=o["start"], groupe=grp(o), lot=key_to_lot[(o["code"], o["stem"], o["unit"], o["start"])]))
        sup, ch, jc, prev_ok = contexte_v28(ps, u); ch26, _ = chapeau_v26(ps, u); ch26 = ch26 if ch26 and ch26 != prev and ch26 not in o["quote"] else ""
        if ch in o["quote"]: sup, ch, jc = [], "", None
        if not prev and prev_ok and u > 0: prev = ps[u - 1].strip()
        if not prev and not ch and not sup and isinstance(u, int) and u > 0 and u <= len(ps): prev = resume(ps[u - 1]); ctx_stats["precedent_sans_contexte"] += 1   # défaut 3 : alinéa sans aucun contexte
        ch_aff = ch if ch and ch != prev else ""
        deb = debut_phrase(ps, u, o["start"], o["quote"])
        nouveau = bool((sup or ch_aff or (prev_ok and prev)) and (sup or ch_aff != ch26 or (prev_ok and prev)))
        ctx_stats["chapeau"] += bool(ch_aff); ctx_stats["chapeau_superieur"] += bool(sup); ctx_stats["sans_marque_contexte"] += bool(prev_ok and prev); ctx_stats["chapeau_change_vs_v26"] += bool(ch_aff and ch_aff != ch26); ctx_stats["resume"] += bool(ch_aff and len(ch_aff) > MAXL); ctx_stats["debut_phrase"] += bool(deb); ctx_stats["contexte_nouveau"] += nouveau
        if nouveau: nouveaux.append(j)
        lines.append(f"{j}|{o['article']}|" + "".join(f"[chapeau supérieur : {resume(x)}] " for x in sup) + (f"[chapeau de liste : {resume(ch_aff)}] " if ch_aff else "") + (f"[alinéa précédent : {prev}] " if prev else "") + (f"[début de la phrase : {deb}] " if deb else "") + o["quote"].replace("\n", " "))
    W.mkdir(exist_ok=True); A.mkdir(exist_ok=True)
    emp = {lot: hashlib.sha256(open(ROOT/f"data/rules_reading_direct_lot{lot}.jsonl", "rb").read()).hexdigest() for lot in LOTS if (ROOT/f"data/rules_reading_direct_lot{lot}.jsonl").exists()}
    json.dump(dict(graine=SEED, lots=list(LOTS), composition=dict(collections.Counter(c["groupe"] for c in corr)), articles=len({c["article"] for c in corr}), empreintes=emp, note="aucun type ici ; ne pas transmettre au lecteur", regles=corr), open(W/"correspondance_rang_regle.json", "w"), ensure_ascii=False, indent=1)
    for p in range(0, 60, 20): open(A/f"pages_p{p//20:02d}.txt", "w").write("\n".join(lines[p:p+20]) + "\n")
    g = open(ROOT/"data/rules_reading_guide_v2.txt").read() + "\n\n" + open(ROOT/"data/rules_reading_guide_v4.txt").read() + "\n\n" + open(ROOT/"data/rules_reading_guide_v5.txt").read()
    open(A/"GUIDE_v2_v3_v4_v5.txt", "w").write(g)
    open(A/"CONSIGNES.txt", "w").write(
        "Contrôle aveugle v28 : 60 règles du CGI et de l'annexe IV, ordre mélangé, sans aucun type.\n"
        "Lire GUIDE_v2_v3_v4_v5.txt en entier (guide v2, précisions v3, v4, v4.1, v5, v5.1 et v5.2, tous les rappels v17 à v27, dont ceux de l'analyse v25, des restes v25, des corrections v26, des restes v26, des corrections v27 et des restes v27), puis typer chaque ligne de pages_p00.txt à pages_p02.txt (format « rang|article|citation »).\n"
        "Le texte entre crochets est du contexte, seule la suite (après le dernier crochet) est à typer : « [chapeau supérieur : …] » (chapeau de la liste qui contient la liste de la citation, quand la citation est dans une liste dans une liste) et « [chapeau de liste : …] » (chapeau de la liste dont la citation est un élément, même éloigné, même si des alinéas sans marque s'intercalent ; résumé sur une ligne par son début et sa fin quand il est long, « […] » marquant la coupure), « [alinéa précédent : …] », « [début de la phrase : …] » (ce qui précède la citation dans le même alinéa quand elle n'en est qu'un fragment).\n"
        "Écrire etiquettes_lecteur.txt : 6 lignes, une par paquet de 10 rangs, avec ancrage : « 0 article@mots / article@mots / article@mots: XX XX … » (10 codes), « 10 …: … », … « 50 …: … ».\n"
        "Ancrage : les trois ancres désignent les rangs N, N+5 et N+9 du paquet ; « article » est recopié exactement de la 2e colonne de la page, « mots » sont les premiers mots (4 à 8) de la citation à typer de ce rang (après les crochets), recopiés exactement et sans deux-points ni séquence « / » isolée. Une ancre fausse fait rejeter la ligne entière (protection contre les décalages).\n"
        "Codes : TX taux, EX exonération, AS assiette, RD redevable, FG fait générateur, OB obligation, DL délai, PR procédure, SA sanction, DF définition,\n"
        "RV renvoi, RT renvoi à un autre texte, CD condition, EF effet, NR pas de règle.\n"
        "Ambiguïté réelle après application du guide : « XX~YY », XX étant le choix principal. Une seule étiquette principale par règle.\n"
        "Ne rien consulter d'autre que ce dossier (en particulier aucun fichier data/rules_reading_direct_*, work_l4v9/*_labels.txt, ni work_l4v12 à work_l4v28 hors work_l4v28/controle_aveugle/, ni work_l4v23/relecture/, ni la correspondance).\n")
    print("rangs au contexte nouveau", nouveaux); print("contexte", dict(ctx_stats), "exclues", len(PRIOR), "dossiers", "tirées", len(corr), "composition", dict(collections.Counter(c["groupe"] for c in corr)), "articles", len({c["article"] for c in corr}), "pages", sorted(x.name for x in A.iterdir()))
def wilson(k, n, z=1.96):
    p = k / n; d = 1 + z*z/n; c = p + z*z/(2*n); m = z * ((p*(1-p)/n + z*z/(4*n*n)) ** .5); return [round((c - m) / d, 3), round((c + m) / d, 3)]
def measure():
    out = ROOT/"results/rules_control_v28.json"; assert not out.exists() or "--force" in sys.argv, "résultat déjà écrit : --force pour écraser"
    C = json.load(open(W/"correspondance_rang_regle.json"))
    chg = [lot for lot in C["empreintes"] if hashlib.sha256(open(ROOT/f"data/rules_reading_direct_lot{lot}.jsonl", "rb").read()).hexdigest() != C["empreintes"][lot]]
    corr = C["regles"]; F = {(o["code"], o["stem"], o["unit"], o["start"]): o for o in first()}; lab = {}
    Q = {d["rang"]: (d["article"], re.sub(r"\s+", " ", F[(d["code"], d["stem"], d["unit"], d["start"])]["quote"])) for d in corr}
    for ln in open(A/"etiquettes_lecteur.txt"):
        ln = ln.strip()
        if not ln or ln.startswith("#"): continue
        head, rest = ln.rsplit(":", 1); st, _, anc = head.strip().partition(" "); st = int(st); toks = rest.split(); assert st % 10 == 0 and len(toks) == 10, (st, len(toks))
        ancs = [x.strip() for x in anc.split(" / ")]; assert len(ancs) == 3, ("ancrage manquant", st)
        for off, x in zip((0, 5, 9), ancs):
            art, _, mots = x.partition("@"); qa, qq = Q[st + off]
            assert art.strip() == qa, ("article faux", st + off, art, qa)
            assert re.sub(r"\s+", " ", mots.strip()) in qq[:len(mots) + 40], ("mots faux", st + off, mots)
        for j, t in enumerate(toks):
            a, _, b = t.partition("~"); assert a in CODES and (not b or b in CODES), t; lab[st + j] = (a, b or None)
    rows = []
    for d in corr:
        o = F[(d["code"], d["stem"], d["unit"], d["start"])]; a, b = lab[d["rang"]]
        rows.append(dict(rang=d["rang"], article=d["article"], groupe=d["groupe"], premiere=o["read_kind"] if o["carries_rule"] else None, seconde=CODES[a], alternative=CODES[b] if b else None, ambigu=bool(b)))
    n = len(rows); acc = sum(r["premiere"] == r["seconde"] for r in rows); na = [r for r in rows if not r["ambigu"]]; am = [r for r in rows if r["ambigu"]]
    res = dict(n=n, accord_global=dict(k=acc, n=n, taux=round(acc / n, 3), ic95=wilson(acc, n)), non_ambigus=dict(k=sum(r["premiere"] == r["seconde"] for r in na), n=len(na)), accord_compatible=dict(k=sum(r["premiere"] in (r["seconde"], r["alternative"]) for r in rows), n=n, taux=round(sum(r["premiere"] in (r["seconde"], r["alternative"]) for r in rows) / n, 3), ic95=wilson(sum(r["premiere"] in (r["seconde"], r["alternative"]) for r in rows), n)),
               ambigus=dict(n=len(am), strict=sum(r["premiere"] == r["seconde"] for r in am), compatible=sum(r["premiere"] in (r["seconde"], r["alternative"]) for r in am)),
               desaccords=[r for r in rows if r["premiere"] != r["seconde"]], par_groupe={g: dict(k=sum(r["premiere"] == r["seconde"] for r in rows if r["groupe"] == g), compatible=sum(r["premiere"] in (r["seconde"], r["alternative"]) for r in rows if r["groupe"] == g), n=sum(r["groupe"] == g for r in rows)) for g in QUOTA},
               comparaison=dict(v12=0.667, v13=0.817, v14=0.8, v15=0.683, v16=0.833, v17=0.733, v18=0.933, v19=0.817, v22=0.783, v23=0.383, v24=0.617, v25=0.700, v26=0.733, v27=0.733),
               limite="lecteur séparé n'ayant jamais vu les premières étiquettes", premieres_lectures_modifiees_depuis_tirage=chg)
    json.dump(res, open(out, "w"), ensure_ascii=False, indent=1); print({k: v for k, v in res.items() if k != "desaccords"})
if __name__ == "__main__":
    {"draw": draw, "measure": measure}[sys.argv[1]]()
