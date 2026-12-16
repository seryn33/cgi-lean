"""Tri des défauts : preuve officielle LEGI (ENF-08) + lecture 1 (Modèle de langage). Écrit data/verdicts.jsonl et data/faults_verdicts.json.
Statuts : confirme_officiel, confirme_lecture1, incertain, a_relire, rejete. Seconde lecture : en attente (relecture humaine)."""
import json, pathlib, sys, re, collections
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from corpus import ROOT
from legi_reader import load_articles, en_vigueur, source_active
from refs import norm
L = load_articles(ROOT); E = json.load(open(ROOT/"data/legi_evidence.json"))
F = json.load(open(ROOT/"data/faults.json"))
DATE = json.load(open(ROOT/"data/corpus.json")).get("fraicheur", "")[:10]
READ = {}
for line in open(ROOT/"data/verdicts_lecture1.jsonl"):
    v = json.loads(line); READ[v["id"]] = v
def now_live(v): return en_vigueur(v, DATE)
DEAD = ("ABROGE", "TRANSFERE", "PERIME", "DISJOINT", "ANNULE")
LBL = dict(ABROGE="abrogé", ABROGE_DIFF="abrogé (effet différé)", TRANSFERE="transféré", PERIME="périmé", DISJOINT="disjoint", ANNULE="annulé")
def key(d): return norm(d.replace("İ", "I"))
def url(i): return f"https://www.legifrance.gouv.fr/codes/article_lc/{i}"
def death_evidence(d):
    return f"{d['etat']} {d['fin']} {url(d['id'])}"
def death(vs):
    if any(now_live(v) for v in vs): return None
    d = [v for v in vs if v["etat"] in DEAD and (not DATE or v["fin"] <= DATE)]
    return max(d, key=lambda v: v["debut"]) if d else None
def _old_death(vs):
    vs = [v for v in vs if v["etat"] != "MODIFIE_MORT_NE"]
    nd = [v for v in vs if v["etat"] not in ("VIGUEUR_DIFF", "ABROGE_DIFF")]; last = nd[-1] if nd else None
    return last if last and last["etat"] in DEAD else None
def effet(v):
    return v["fin"] if DATE else v["debut"]
def fr(d): return f"{d[8:10]}/{d[5:7]}/{d[:4]}"
EXT = re.compile(r"\b(code (?!général des impôts)[a-zé' ]+|décret|ordonnance|règlement|loi n°|convention|directive|livre des procédures fiscales|code de la défense)", re.I)
# Lecture 1 des renvois absents de LEGI partout (32 cas lus un par un le 8 décembre 2026)
ABSENT_READ = {
 "REF-01-0059": ("confirme_officiel", "« I bis de l'article 1594 » : aucun article 1594 (sans suffixe) dans l'historique LEGI du CGI ; seuls 1594-0 G, 1594 F quinquies, etc. existent."),
 "REF-01-0060": ("confirme_officiel", "Aucun article 1666 dans l'historique LEGI du CGI."),
 "REF-01-0061": ("confirme_officiel", "Aucun article 1898 dans l'historique LEGI du CGI."),
 "REF-01-0148": ("confirme_officiel", "« article 334 G quater » n'existe pas dans l'annexe III ; l'article voisin 344 G quater est en vigueur : coquille probable 334 pour 344."),
}
V = []; out = []
for f in F:
    f = dict(f); v = None; ev = E.get(f["id"])
    if f["kind"] in ("REF-01", "HIE-01") and re.search(r"\b\d,\d{3}\b", f.get("quote") or ""):
        v = ("rejete", "Artefact d'extraction : un coefficient décimal (« 1,011 ») lu comme une désignation d'article.")
    elif f["kind"] in ("REF-01", "HIE-01"):
        tc, tk = f["target_code"], key(f["target"]); vs = L.get(tc, {}).get(tk, [])
        sv = L.get(f["code"], {}).get(key(f["article"]), [])
        if sv and not any(now_live(x) for x in sv):
            v = ("rejete", f"L'article source {f['code'].upper()} {f['article']} n'est plus en vigueur dans LEGI : article périmé conservé par france-law.")
        elif vs:
            if any(now_live(x) for x in vs):
                v = ("rejete", f"Cible en vigueur dans LEGI ({tc.upper()} {f['target']}) : absence propre à france-law.")
            else:
                d = death(vs)
                if d:
                    fut = [x for x in vs if x["etat"] == "VIGUEUR_DIFF"]
                    when = f"avant la consolidation LEGI (état au {fr(effet(d))})" if effet(d) <= "1979-07-01" else f"depuis le {fr(effet(d))}"
                    v = ("confirme_officiel", f"LEGI : {tc.upper()} {f['target']} {LBL[d['etat']]} {when}" + (f" ; seule une version future au {fr(fut[-1]['debut'])} existe" if fut else "") + ".")
                    f["legi_evidence"] = death_evidence(d)
                else:
                    v = ("incertain", f"Cible seulement en vigueur différée dans LEGI (au {fr(vs[-1]['debut'])}) : renvoi anticipé, à relire.")
        else:
            other = {c: L[c][tk] for c in L if c != tc and tk in L[c]}
            live = [c for c, x in other.items() if any(now_live(y) for y in x)]
            if live:
                v = ("rejete", f"Renvoi à code implicite : l'article {f['target']} est en vigueur dans {', '.join(c.upper() for c in live)} (LEGI). Résolution du code à améliorer.")
            elif other and not re.fullmatch(r"\d{1,2}", f["target"]) and death(next(iter(other.values()))):
                c, x = next(iter(other.items())); d = death(x)
                v = ("confirme_officiel", f"Absent de {tc.upper()} ; dans {c.upper()} (code visé implicitement) l'article est {LBL.get(d['etat'], d['etat']) if d else 'sans version en vigueur'}" + (f" depuis le {fr(effet(d))}" if d else "") + ".")
                if d: f["legi_evidence"] = death_evidence(d)
            elif f["id"] in ABSENT_READ: v = ABSENT_READ[f["id"]]
            elif f.get("in_editor_note"): v = ("rejete", "Note d'éditeur hors texte officiel, cible introuvable : hors périmètre.")
            else: v = ("rejete", "Renvoi externe mal attribué (autre code, décret, ordonnance ou nombre non désignatif) ; aucun article de ce numéro dans les 7 codes LEGI.")
        ctxt = f.get("context") or ""; pos = ctxt.find(f["target"].split()[0]); after = ctxt[pos:pos + 220] if pos >= 0 else ctxt
        if v[0].startswith("confirme") and (f.get("screen") == "intentionnel_historique" or re.search(r"dans (sa|leur) rédaction|en vigueur (avant|au|jusqu)|code rural ancien", after)):
            v = ("rejete", "Renvoi historique intentionnel (« dans sa rédaction… », « en vigueur avant… ») : la cible abrogée est voulue. " + v[1])
        elif v[0].startswith("confirme"):
            f["strength"] = "note" if f.get("in_editor_note") else ("transitoire" if re.search(r"antérieur|avant le|acquis sous le régime|au titre de l'année 20[01]", ctxt, re.I) else f.get("strength"))
    elif f["kind"] == "TXT-02":
        if ev and ev.get("i_dot_in_official"):
            v = ("confirme_officiel", "Le texte officiel LEGI contient lui aussi la lettre « İ » (U+0130)."); f["basis"] = "official"
            f["legi_evidence"] = ev["url"]
        else: v = ("rejete", "Le texte officiel LEGI ne contient pas « İ » : artefact de france-law.")
    elif f["id"] in READ:
        r = READ[f["id"]]; v = (r["verdict"], r["reason"])
        if v[0] == "confirme_lecture1":
            src = [x for x in L.get(f["code"], {}).get(key(f["article"]), []) if source_active(x, DATE)]
            if src and re.search(r"31 décembre 202[14]", src[-1]["texte"]):
                v = ("confirme_officiel", r["reason"] + " Formule présente à l'identique dans la version LEGI en vigueur."); f["legi_evidence"] = url(src[-1]["id"])
            f["basis"] = "reading" if f["basis"] == "mechanical" else f["basis"]
        if v[0] == "rejete_detecteur": v = ("rejete", v[1])
    else:
        v = ("a_relire", "Non lu en lecture 1 (priorité basse).")
    if DATE and f["kind"] in ("REF-01", "HIE-01") and v[0].startswith("confirme"):
        if re.search(r"transféré[e]? sous l['’]article", f.get("context", ""), re.I):
            v = ("rejete", "Mention de transfert, hors renvois applicables.")
    if DATE and "france-law" in v[1]:
        v = (v[0], v[1].replace("france-law", "l’extraction"))
    f["screen"], f["verdict_reason"] = v
    f["second_reading"] = "en attente (relecture humaine)" if v[0].startswith("confirme") or v[0] == "incertain" else None
    V.append(dict(id=f["id"], kind=f["kind"], verdict=v[0], reason=v[1], reader=("Contrôle LEGI " + DATE) if DATE else "Modèle de langage, lecture 1 + LEGI 08/11/2026", legi_evidence=f.get("legi_evidence")))
    out.append(f)
with open(ROOT/"data/verdicts.jsonl", "w") as fh:
    for x in V: fh.write(json.dumps(x, ensure_ascii=False) + "\n")
json.dump(out, open(ROOT/"data/faults_verdicts.json", "w"), ensure_ascii=False, indent=0)
c = collections.Counter((f["kind"], f["screen"]) for f in out)
for k in sorted(c): print(k, c[k])
print("total", len(out), collections.Counter(f["screen"] for f in out))
