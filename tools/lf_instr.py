"""L7 / EF-24 à EF-26 : langage d'instructions modificatives, encodage de la loi n° 2026-103 (texte JORF, DILA),
application aux versions LEGI antérieures, comparaison aux versions LEGI issues de la loi.
Écrit data/lf2026_instructions.json et results/lf2026_apply.json."""
import json, re, pathlib, sys, collections
import xml.etree.ElementTree as ET
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from corpus import ROOT
from jorf_base import parse_jorf_base

JB = parse_jorf_base()
from refs import norm
L = json.load(open(ROOT/"data/legi_articles.json"))
LF = "JORFTEXT000053508155"
arts = []
for p in JB.rglob("JORFARTI*.xml"):
    r = ET.parse(p).getroot(); tx = r.find(".//CONTEXTE/TEXTE")
    if tx is None or tx.get("cid") != LF: continue
    arts.append((r.findtext(".//META_ARTICLE/NUM") or "", "".join(r.find(".//BLOC_TEXTUEL/CONTENU").itertext())))
CODEHDR = [(r"code général des impôts", "cgi"), (r"livre des procédures fiscales", "lpf"), (r"code des impositions sur les biens et services", "cibs"),
           (r"annexe II au code général des impôts", "an2"), (r"annexe III au code général des impôts", "an3"), (r"annexe IV au code général des impôts", "an4")]
NOUN = r"(?:mots?|montants?|taux|dates?|années?|références?|nombres?|chiffres?|pourcentages?|signes?|termes?|lettres?|valeurs?|mentions?|ratios?|durées?|seuils?)"
DES = r"(?:[LRDA]\*?\.?\s?)?\d+(?:-\d+)*(?:\s(?:[A-Z]{1,3}|bis|ter|quater|quinquies|sexies|septies|octies|nonies|[a-z]*decies|[a-z]*vicies|0\s?[A-Z]{1,2})|-0\s?[A-Z]{1,2}(?![\wà-ü]))*"
ART = r"(?:le|la|les|l')\s?(?:(?:première|seconde|deuxième|dernière|même|deux|trois|quatre)\s)?(?:occurrences? du |occurrences? des )?"
OPS = [
 ("end_rewrite", re.compile(rf"[Aa]près\s(?:la\s(?:première|deuxième|seconde|dernière|troisième)\soccurrence\sd[ue]s?\s|{ART}){NOUN}\s?:\s?«\s?(?P<a>[^»]*?)\s?»,\s(?:la\s)?fin\sd(?:e\sla|u|es|e\sl')\s?(?P<scope>[^«:]{{1,140}}?)\s(?:est|sont)\sainsi\srédigée?s?\s?:\s?«\s?(?P<b>[^»]*?)\s?»", re.I)),
 ("replace", re.compile(rf"{ART}{NOUN}\s?:\s?«\s?(?P<a>[^»]*?)\s?»\s(?:est|sont)\s(?:remplacée?s?)\spar\s(?:le|la|les|l')\s?{NOUN}\s?:\s?«\s?(?P<b>[^»]*?)\s?»", re.I)),
 ("end_delete", re.compile(rf"[Aa]près\s(?:la\s(?:première|deuxième|seconde|dernière|troisième)\soccurrence\sd[ue]s?\s|{ART}){NOUN}\s?:\s?«\s?(?P<a>[^»]*?)\s?»,\s(?:la\s)?fin\sd(?:e\sla|u|es|e\sl')\s?(?P<scope>[^«:]{{1,140}}?)\s(?:est|sont)\ssupprimée?s?", re.I)),
 ("delete", re.compile(rf"{ART}{NOUN}\s?:\s?«\s?(?P<a>[^»]*?)\s?»\s(?:est|sont)\ssupprimée?s?", re.I)),
 ("part_rewrite", re.compile(r"^(?:(?:[IVXL]+|[A-Z])\.\s?[-–]\s|\d+°\s|[a-z]\)\s|-\s)?(?P<scope>(?:Le|La|Les|L')\s?[^«:]{1,120}?)\s(?:est|sont)\sainsi\srédigée?s?\s?:\s?(?P<b>«.*)$", re.S)),
 ("part_append", re.compile(r"(?P<scope>(?:Il est|Est|Sont)\s(?:ajoutée?s?|insérée?s?))\s(?P<what>[^«:]{1,80}?)\s?:\s?(?P<b>«.*)$", re.S)),
 ("part_replace", re.compile(r"(?P<scope>(?:L[ae]s?|L')\s?[^«:]{1,120}?)\s(?:est|sont)\sremplacée?s?\spar\s(?P<what>[^«:]{1,80}?)\s?:\s?(?P<b>«.*)$", re.S)),
 ("part_complete", re.compile(r"(?P<scope>[^«:]{0,120}?)\s(?:est|sont)\scomplétée?s?\spar\s(?P<what>[^«:]{1,80}?)\s?:\s?(?P<b>«.*)$", re.S)),
 ("part_insert", re.compile(r"(?P<scope>(?:Après|Avant)\s[^«,]{1,120}),?\s(?:il est|sont|est)\sinsérée?s?\s(?P<what>[^«:]{1,80}?)\s?:\s?(?P<b>«.*)$", re.S | re.I)),
 ("part_delete", re.compile(r"^(?:(?:[IVXL]+|[A-Z])\.\s?[-–]\s|\d+°\s|[a-z]\)\s|-\s)?(?P<scope>(?:Le|La|Les|L')\s?[^«:]{1,120}?)\s(?:est|sont)\s(?:supprimée?s?|abrogée?s?)", re.S)),
 ("insert", re.compile(rf"après\s{ART}{NOUN}\s?:\s?«\s?(?P<a>[^»]*?)\s?»,?\s(?:il est |sont |est )?insérée?s?\s(?:le|la|les|l')\s?{NOUN}\s?:\s?«\s?(?P<b>[^»]*?)\s?»", re.I)),
]
ART_CTX = re.compile(rf"(?:[Ll]'article|[àaÀA] l'article|de l'article|[Ll]es articles)\s({DES})(?![\w])")
WHOLE = re.compile(rf"[Ll]'article ({DES}) est ainsi (?:rédigé|rétabli)\s?:")
ABRO = re.compile(rf"[Ll]'article ({DES})(?: du code (?:général des impôts|des impositions sur les biens et services))? est abrogé")
ABRO2 = re.compile(rf"[Ll]es articles ({DES}) et ({DES}) sont abrogés")
INSERTED = re.compile(rf"il est inséré un article ({DES}) ainsi rédigé")
ins = []
for num, t in arts:
    t2 = re.sub(r"\s+", " ", t).replace("İ", "I")
    qmask = []; dq = 0
    for ch in t2:
        if ch == "«": dq = 1
        elif ch == "»": dq = 0
        qmask.append(dq)
    inq = lambda k: k < len(qmask) and qmask[k] == 1
    # découpe par en-têtes de code
    hdr = [(m.start(), c, None) for pat, c in CODEHDR for m in re.finditer(rf"(?:Le|Le présent|La)?\s?{pat}\s(?:est ainsi modifiée?|est complétée?)", t2)
           if not re.search(r"(?:article|annexe)\s[^.;:«»]{1,40}?\s(?:du|de l'|au)\s?$", t2[max(0, m.start()-70):m.start()])]
    def sent_start(k):
        w = t2[max(0, k-250):k]
        cands = [w.rfind(x) for x in (". ", "; ", ": ", "» ", ".")]
        b = max(cands)
        return k - len(w) + b + (2 if b >= 0 and w[b:b+2] in (". ", "; ", ": ", "» ") else 1) if b >= 0 else max(0, k-250) if k > 250 else 0
    hdr += [(sent_start(m.start()), c, m.group(1)) for pat, c in CODEHDR[:3] for m in re.finditer(rf"(?:[Ll]'article|[Àà] l'article|[Aa]u [^.«]{{0,60}}? de l'article)\s({DES})\sdu\s{pat}", t2)
            if not inq(m.start())]
    # en-têtes d'autres textes (code général des collectivités territoriales, code des douanes, lois…) : ferment la portée courante
    taken = {h[0] for h in hdr}
    hdr += [(m.start(), None, None) for m in re.finditer(r"(?:Le|La|L')\s?(?:code|loi|livre|ordonnance|(?:chapitre|titre|section|sous-section) [^«:;]{1,60}?du code|article [^«:;]{1,40}? (?:du code|de la loi|de l'ordonnance))(?! général des impôts| des impositions sur les biens| des procédures fiscales)[^.:«]{0,160}? est ainsi modifiée?", t2) if m.start() not in taken and not any(abs(m.start() - t) < 3 for t in taken)]
    hdr = [h for h in hdr if not inq(h[0]) and not inq(min(len(t2) - 1, h[0] + 5))]
    hdr.sort()
    # garder un en-tête direct seulement s'il n'est pas déjà dans une liste « Le code … est ainsi modifié »
    spans = [(s, hdr[i+1][0] if i + 1 < len(hdr) else len(t2), c, a0) for i, (s, c, a0) in enumerate(hdr)]
    for s, e, code, a0 in spans:
        if code is None: continue
        seg = t2[s:e]
        # découpe en items (1°, 2°, a), b)…) en gardant l'article courant
        cuts = [0]; depth = 0
        for k, ch in enumerate(seg):
            if ch == "«": depth = 1  # JORF : « ouvre chaque alinéa cité, un seul » ferme la citation
            elif ch == "»": depth = 0
            elif depth == 0 and re.match(r"(?:\d+°|[a-z]\)|[ivx]+\))\s", seg[k:k+6]) and (k == 0 or seg[:k].rstrip()[-1:] in (";", ":", ".", "»")):
                cuts.append(k)
            elif depth == 0 and k > 0 and re.match(r"(?:[IVXL]+|[A-Z])\.\s?[-–]\s", seg[k:k+8]) and seg[:k].rstrip()[-1:] in (";", ".", "»") and not seg[k-1].isalnum():
                cuts.append(k)
        items = [seg[a:b] for a, b in zip(cuts, cuts[1:] + [len(seg)])]
        cur = a0; parent = None; sec_other = False
        for it in items:
            if re.match(r"(?:[IVXL]+|[A-Z])\.\s?[-–]\s", it) and it is not items[0]:
                parent = None
                if re.match(r"[IVXL]+\.", it): cur = None  # nouvelle section romaine : l'article doit être redésigné ; une lettre (A., B.) garde l'article du chapeau
                o2 = re.sub(r"«[^»]*»", "« »", it)
                sec_other = bool(re.search(r"de la loi n°|du code (?!général des impôts|des impositions sur les biens)|[Ll]e code (?!général des impôts|des impositions sur les biens)|de l'ordonnance|du livre (?!des procédures fiscales)|du décret", o2[:250]))
            # le contenu cité entre guillemets ne doit pas servir à lire l'article courant
            outside = re.sub(r"«[^»]*»", "« »", it)
            m = WHOLE.search(outside)
            if m:
                cur = m.group(1)
                body = it[it.find(":", it.find(m.group(1))) + 1:]
                ins.append(dict(lf=num, code=code, article=cur, op="rewrite", b=body.strip().strip(";").strip(), raw=it[:300])); continue
            m = ABRO.search(outside)
            if m: ins.append(dict(lf=num, code=code, article=m.group(1), op="repeal", raw=it[:300])); continue
            m = ABRO2.search(outside)
            if m:
                for g in (1, 2): ins.append(dict(lf=num, code=code, article=m.group(g), op="repeal", raw=it[:300]))
                continue
            m = INSERTED.search(outside)
            if m: ins.append(dict(lf=num, code=code, article=m.group(1), op="create", raw=it[:300])); continue
            ctx = ART_CTX.findall(outside)
            prev_cur = cur
            foreign_ctx = False
            if ctx:
                if not re.search(r"du code (?!général des impôts|des impositions sur les biens)|de la loi|du livre (?!des procédures fiscales)|de l'ordonnance|du décret", outside[outside.find(ctx[-1]):outside.find(ctx[-1])+60]): cur = ctx[-1]
                else:
                    _p = outside.find(ctx[-1]) + len(ctx[-1])
                    if re.match(r"\s?(?:du code (?!général des impôts|des impositions sur les biens)|de la loi n°|du livre (?!des procédures fiscales)|de l'ordonnance|du décret)", outside[_p:_p+40]):
                        cur = None; foreign_ctx = True  # article d'un autre texte désigné directement : ne pas garder l'article courant
            if cur != prev_cur: parent = None
            label = re.match(r"^\s*(?:(?:[IVXL]+|[A-Z])\.\s?[-–]\s)?(?:\d+°|[a-z]\)|[ivx]+\))?\s?", it).end()
            pm = re.match(r"\s*(?:-\s)?(?:Le|La|Les|L')\s?([^«:]{1,90}?)\s(?:de l'article [^«:]{1,40}?\s)?(?:du code [^«:]{1,60}?\s)?(?:est|sont)\sainsi\smodifiée?s?\s?:", it[label:])
            if pm and not re.match(r"article|code|livre", pm.group(1)): parent = pm.group(1)
            elif re.match(r"\s*(?:-\s)?L'article [^«:]{1,60}?est ainsi modifié", it[label:]): parent = None
            other = (cur is None) and (foreign_ctx or sec_other or bool(re.search(r"de la loi n°|du code (?!général des impôts|des impositions sur les biens)|de l'ordonnance|du livre (?!des procédures fiscales)|du décret", outside)))
            found = False
            for op, rx in OPS:
                if found and op.startswith("part_"): continue
                for mm in (rx.finditer(it) if not op.startswith("part_") else [x for x in [rx.search(it)] if x]):
                    if op.startswith("part_") and any(r2.search(it) for o2, r2 in OPS if not o2.startswith("part_")): break
                    found = True
                    if op.startswith("part_"):
                        ins.append(dict(lf=num, code=code, article=cur, op=op, scope=mm.group("scope").strip(), b=(mm.groupdict().get("b") or "")[:4000], raw=it[:300], parent=parent, other_text=other)); break
                    ins.append(dict(lf=num, code=code, article=cur, op=op, a=mm.group("a"), b=mm.groupdict().get("b"), scope=(mm.groupdict().get("scope") or it[label:mm.start()]).strip(" ,;:"), raw=it[:300], parent=parent, other_text=other))
            if not found and re.search(r"(remplac|supprim|insér|complét|rédigé|abrogé|rétabli)", outside):
                ins.append(dict(lf=num, code=code, article=cur, op="unencoded", raw=it[:400], parent=parent, other_text=other))
CRE = re.compile(rf"(?:par|ajouté|inséré|insérée|rétabli)\s(?:un|une|des)\s(?:article|section|sous-section|paragraphe|chapitre)s?\s?({DES})?")
for i in ins:
    if i["op"].startswith("part_"):
        head = (i.get("raw") or "").split("«")[0]
        mc = CRE.search(head)
        if mc:
            ma = re.search(rf"articles?\s({DES})", head[mc.start():])
            i["op"] = "create"; i["created_in"] = i.get("article")
            mb = re.search(rf"Art\.\s({DES})", i.get("b") or "")
            i["article"] = ma.group(1) if ma else (mb.group(1) if mb else None)
for i in ins:
    a = i.get("article") or ""
    if (i["code"] in ("cgi", "an2", "an3", "an4") and re.match(r"[LRD]\*?\.", a)) or (i["code"] in ("cibs", "lpf") and a and not re.match(r"[LRDA]\*?\.?\s?\d", a)) or (i["code"] == "cibs" and re.match(r"L\.\s?\d{4}-", a)):
        i["other_text"] = True; i["foreign_designation"] = a
from lf_l7_reading import patch as _l7_patch
ins = _l7_patch(ins)
json.dump(ins, open(ROOT/"data/lf2026_instructions.json", "w"), ensure_ascii=False, indent=0)
c = collections.Counter((i["code"], i["op"]) for i in ins)
print(len(arts), "articles JORF ;", len(ins), "instructions ;", sorted(c.items()))
