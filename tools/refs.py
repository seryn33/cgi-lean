"""L2 : extraction des renvois d'article (grammaire des citations fiscales françaises)."""
import json, re, pathlib, collections
from corpus import ROOT, LATIN
D = json.load(open(ROOT / "data" / "corpus.json"))
ARTS = D["articles"]

def norm(s):
    s = s.replace("*", "").replace("\u00a0", " ")
    s = re.sub(r"^([LRDA])\s*\.\s*", r"\1", s.strip())
    s = re.sub(r"[\s\-]+", "-", s)
    return s
# index : code -> forme normalisée -> stem
IDX = collections.defaultdict(dict)
for a in ARTS:
    for f in {norm(a["stem"]), norm(a["title"] or a["stem"])}:
        IDX[a["code"]].setdefault(f, a["stem"])
        IDX[a["code"]].setdefault(f.replace("-", ""), a["stem"])  # 143-A-1 / 143-A1
def lookup(code, des):
    n = norm(des)
    return IDX[code].get(n) or IDX[code].get(n.replace("-", ""))

TOK = r"(?:0+|[A-Z]{1,4}\d*|" + LATIN + r")"
DES = r"(?:[LRDA]\*?\s?\.?\s?)?\d+(?:-\d+)*(?:[ \-]" + TOK + r"(?:-\d+)*)*"
LIST = rf"{DES}(?:(?:\s*,\s*|\s+et\s+|\s+ou\s+|\s+à\s+){DES})*"
REF = re.compile(rf"\b(?P<w>articles?|art\.)\s+(?P<list>{LIST})(?![\w])")
EXTERNAL = re.compile(r"^\s*,?\s*(?:de la|du|de l'|des|de ladite|dudit|de cette|de ce)\s*(?:même\s+)?(?:et suivants\s+(?:du|de la|de l')\s*)?(?:loi|plan comptable|instruction|statut|annexe à|décret|ordonnance|directive|règlement|traité|convention|arrêté|décision|accord|protocole|constitution|annexe\s+[IVX]*\s*(?:à la|au règlement|du règlement|de la directive|à la directive)|code\s+(?!général des impôts)(?!des impositions sur les biens)(?:de |des |du |civil|pénal|rural|monétaire|général de|général des collectivités|forestier|minier|électoral)|livre\s+(?!des procédures fiscales))", re.I)
QUAL = [
 (re.compile(r"^\s*,?\s*(?:du|de ce)\s+présent\s+code", re.I), "self"),
 (re.compile(r"^\s*,?\s*de\s+la\s+présente\s+annexe", re.I), "self"),
 (re.compile(r"^\s*,?\s*(?:du|dudit)\s+(?:code\s+général\s+des\s+impôts|CGI\b)", re.I), "cgi"),
 (re.compile(r"^\s*,?\s*de\s+(?:la\s+même|ladite|cette)\s+annexe", re.I), "meme"),
 (re.compile(r"^\s*,?\s*de\s+ce\s+code", re.I), "meme"),
 (re.compile(r"^\s*,?\s*(?:du|dudit)\s+(?:même\s+)?code\s+précité", re.I), "precite"),
 (re.compile(r"^\s*,?\s*(?:du\s+même\s+code|dudit\s+code)", re.I), "meme"),
 (re.compile(r"^\s*,?\s*de\s+l'annexe\s+(IV|III|II|I|1|2|3|4)\b(?!\s*(?:du|de la|à la|au)\s+(?:règlement|directive|traité|convention|décision|accord))", re.I), "annexe"),
 (re.compile(r"^\s*,?\s*du\s+livre\s+des\s+procédures\s+fiscales", re.I), "lpf"),
 (re.compile(r"^\s*,?\s*du\s+code\s+des\s+impositions\s+sur\s+les\s+biens\s+et\s+services", re.I), "cibs"),
]
ANX = {"I": "an1", "II": "an2", "III": "an3", "IV": "an4", "1": "an1", "2": "an2", "3": "an3", "4": "an4"}
SPLIT = re.compile(r"\s*,\s*|\s+et\s+|\s+ou\s+|\s+(à)\s+")

CODE_NAMED = re.compile(r"(présent code|présente annexe|code général des impôts|livre des procédures fiscales|code des impositions sur les biens et services|annexe (?:IV|III|II|I)\b|code [a-zé][a-zé' ]{2,40}|loi n°|décret n°|ordonnance n°|règlement \(|directive)", re.I)
def last_named(a, body, pos):
    last = None
    for m in CODE_NAMED.finditer(body, 0, pos):
        t = m.group(1).lower()
        if t in ("présent code",): last = a["code"]
        elif t == "présente annexe": last = a["code"]
        elif t == "code général des impôts": last = "cgi"
        elif t == "livre des procédures fiscales": last = "lpf"
        elif t.startswith("code des impositions sur les biens"): last = "cibs"
        elif t.startswith("annexe"): last = ANX[m.group(1).split()[1].upper()]
        else: last = "ext"
    return last
HIST = re.compile(r"dans (?:sa|leur) (?:rédaction|version)|tel(?:le)?s? qu'(?:il|elle)s? (?:étai|était|existai)|en vigueur (?:avant|jusqu'au|au \d)|antérieure? à|abrogé", re.I)
def extract(a):
    out = []; prev_code = None
    # « İ » (U+0130) remplacé par « I » de même longueur pour la résolution ; le défaut TXT-02 est relevé à part
    body = a["body"].replace("\u0130", "I")
    for m in REF.finditer(body):
        after = body[m.end(): m.end() + 120]
        inc = re.match(r"\s*,\s*[^,;.()]{1,40}?,", after)
        before = body[max(0, m.start() - 40): m.start()]
        pre = re.search(r"(?:annexe\s+(IV|III|II|I)|livre des procédures fiscales)\s*,\s*$", before, re.I)
        code = None; how = "implicite"
        sent_end = re.search(r"[.;](?:\s|$)", body[m.end():])
        sentence_after = body[m.end(): m.end() + (sent_end.start() if sent_end else 300)]
        if re.search(r"(?:loi|décret|ordonnance|arrêté)\s+n°\s*[\d\-]+[^,()]{0,40},\s*$", before, re.I):
            code = "ext"; how = "externe"
        elif pre:
            code = ANX[pre.group(1).upper()] if pre.group(1) else "lpf"; how = "note"
        elif EXTERNAL.match(after) or (inc and EXTERNAL.match(after[inc.end()-1:])):
            code = "ext"; how = "externe"
        else:
            for rx, q in QUAL:
                mm = rx.match(after) or (inc and rx.match(after[inc.end()-1:]))
                if mm:
                    how = q
                    if q == "self": code = a["code"]
                    elif q == "cgi": code = "cgi"
                    elif q in ("precite", "meme"):
                        code = last_named(a, body, m.start()) or ("cgi" if a["code"].startswith("an") else None)
                        if code == "ext": how = "externe"
                    elif q == "annexe": code = ANX[mm.group(1).upper()]
                    else: code = q
                    break
            else:
                code = a["code"]
        if code is None: how = "ambigu"
        if re.search(r"même\s+$", body[max(0, m.start()-8): m.start()]):
            prevs = [x for x in out if norm(x["des"]) == norm(m.group("list").split(",")[0])]
            code = prevs[-1]["tgt_code"] if prevs else (last_named(a, body, m.start()) or a["code"]); how = "meme_article"
            if code == "ext": how = "externe"
        prev_code = code
        parts = [p for p in SPLIT.split(m.group("list")) if p]
        if len(parts) > 1 and re.match(r"\s+(?:de l'|du |de la |des )", after) and re.fullmatch(r"\d+", parts[-1].strip()):
            parts = parts[:-1]
            if parts and parts[-1] in ("à",): parts = parts[:-1]
        items = []; rng = False
        for p in parts:
            if p == "à": rng = True; continue
            items.append((p.strip(), rng)); rng = False
        for des, is_range_end in items:
            r = dict(src_code=a["code"], src=a["stem"], words=a["body"][m.start(): m.end()], des=des, how=how,
                     nonlatin=bool(re.search(r"[^\x00-\x7f]", des)),
                     tgt_code=code, range_end=is_range_end, pos=m.start())
            if code in (None, "ext"):
                r["status"] = "external" if code == "ext" else "ambiguous"
            else:
                st = lookup(code, des)
                # désignation la plus longue qui existe (ex. « article 57 II » -> 57)
                # En mode XML, une CITATION exacte exclut de confondre la
                # lettre d'un article abrogé avec une subdivision (ex. 220 N).
                if not st and [code, norm(des)] not in a.get("citations", ()):
                    toks = norm(des).split("-")
                    for k in range(len(toks) - 1, 0, -1):
                        cand = "-".join(toks[:k]); s2 = lookup(code, cand)
                        if s2 and re.fullmatch(r"[IVX]+|[A-Z]", toks[k]):
                            st = s2; r["trimmed"] = "-".join(toks[k:]); break
                if st: r["tgt"] = st; r["status"] = "ok"
                elif how == "implicite" and a["code"] != "cgi" and lookup("cgi", des):
                    r["status"] = "ambiguous"; r["note"] = "absent du code source, présent au CGI"
                elif re.match(r"^[LRDA]", norm(des)) and a["code"] in ("cgi","an1","an2","an3","an4") and how == "implicite":
                    r["status"] = "ambiguous"; r["note"] = "désignation L/R/D/A sans code nommé"
                else:
                    r["tgt"] = norm(des); r["status"] = "missing"
                    if how == "implicite":
                        para = body[m.end(): body.find("\n", m.end()) if body.find("\n", m.end()) > 0 else len(body)]
                        scope = para if re.match(r"^[LRDA]", norm(des)) else sentence_after
                        oth = [x for x in CODE_NAMED.finditer(scope) if x.group(1).lower() not in ("présent code", "présente annexe")]
                        if oth:
                            r["status"] = "ambiguous"; r["note"] = "code nommé plus loin dans la phrase"
                    if HIST.search(body[m.start(): m.end() + 160]) or HIST.search(body[max(0, m.start()-80): m.start()]):
                        r["historical"] = True
            out.append(r)
    return out

if __name__ == "__main__":
    allr = []
    for a in ARTS: allr += extract(a)
    (ROOT / "data" / "refs.json").write_text(json.dumps(allr, ensure_ascii=False))
    c = collections.Counter((r["src_code"], r["status"]) for r in allr)
    print(len(allr), sorted(c.items()))
    print(collections.Counter(r["how"] for r in allr))
