"""L4 v7 : précision stricte du typage mesurée sur un échantillon neuf de 200 règles principales du CGI et de ses annexes (graine 8191),
tiré après le gel du guide v2 et des règles de priorité, parmi les règles typées par apprentissage jamais lues ni échantillonnées, lu à l'aveugle
(type masqué) au guide v2 strict. Compare sur ce même échantillon : v7 (priorités + modèle actuel), v6 (classifieur précédent, type porté par
data/rules.json au moment du tirage) et grammaire v5. Mesure stricte = type principal lu ; mesure non stricte (rapportée à part) = principal ou
secondaire lu. La mesure graine 2027 est déclarée invalide (décalage d'une étiquette à partir du rang 159, results/rules_diag_v7.json).
Écrit results/rules_precision.json."""
from functools import cache
import json, pathlib, math, sys, collections
sys.path.insert(0, str(pathlib.Path(__file__).parent))
if __package__:
    from .rules_archives_l4 import chemin
else:
    from rules_archives_l4 import chemin

ROOT = pathlib.Path(__file__).resolve().parent.parent
from rules_ml_common import Model
from rules_v5_krx import KRX
S = [json.loads(l) for l in open(ROOT/"data/rules_reading_v7_blind.jsonl")]
M = Model(ROOT/"data/rules_model.json")
M6 = Model(chemin(ROOT, "work_l4v7/rules_model_v6.json"))
S2 = [json.loads(l) for l in open(ROOT/"data/rules_reading_v7_blind2.jsonl")] if (ROOT/"data/rules_reading_v7_blind2.jsonl").exists() else []
def ic(k, n):
    p = k / n; z = 1.96; d = 1 + z * z / n; c = (p + z * z / (2 * n)) / d; h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return [round(c - h, 3), round(c + h, 3)]
def score(pred, S=S):
    st = sum(pred(o) == o["read_kind"] for o in S); ns = sum(pred(o) in (o["read_kind"], o["also"]) for o in S); n = len(S)
    R = [o for o in S if o["carries_rule"]]; sr = sum(pred(o) == o["read_kind"] for o in R)
    return dict(correct=st, sample=n, precision=round(st / n, 3), ic95_wilson=ic(st, n), non_stricte=dict(correct=ns, precision=round(ns / n, 3)),
                hors_sans_regle=dict(correct=sr, sample=len(R), precision=round(sr / len(R), 3)))
# Même prédiction dans les scores stricts, sources et confusions.
@cache
def predict(model, quote):
    return model.predict(quote, KRX)

@cache
def source(quote):
    return M.source(quote)

def v7(o):
    return predict(M, o["quote"])
res8 = None
if S2:
    res8 = dict(population=json.load(open(chemin(ROOT, "work_l4v7/blind2_meta.json")))["population"],
                v8=score(v7, S2), v7_meme_echantillon=score(lambda o: o["predicted_v6"], S2), v6_meme_echantillon=score(lambda o: predict(M6, o["quote"]), S2),
                v5_meme_echantillon=score(lambda o: o["predicted_v5"], S2), lues_sans_regle=sum(1 for o in S2 if not o["carries_rule"]),
                par_source_v8={s_: dict(n=sum(source(o["quote"]) == s_ for o in S2), correct=sum(source(o["quote"]) == s_ and v7(o) == o["read_kind"] for o in S2)) for s_ in ("priorite_guide_v2", "modele")},
                confusions_v8=[[a, b, n] for (a, b), n in collections.Counter((o["read_kind"], v7(o)) for o in S2 if v7(o) != o["read_kind"]).most_common(8)],
                protocole="guide v2 + précisions v3, priorités et modèle v8 figés (commit 81ef125) avant le tirage ; lecture à l'aveugle ; paquets de 10 ; une unité lue sans règle compte comme une erreur dans la mesure stricte principale. "
                          "v7 = type porté par data/rules.json au tirage (modèle du commit c474944) ; v6 = modèle v6 archivé work_l4v7/rules_model_v6.json (reproduit 200/200 les prédictions v6 de la graine 8191).")
res7 = score(v7); src = collections.Counter(source(o["quote"]) for o in S)
res7["par_source"] = {s: dict(n=sum(source(o["quote"]) == s for o in S), correct=sum(source(o["quote"]) == s and v7(o) == o["read_kind"] for o in S)) for s in src}
R = json.load(open(ROOT/"data/rules.json"))
main = [r for r in R if r["code"] in ("cgi", "an1", "an2", "an3", "an4") and r.get("role") != "element" and r["kind"] != "bareme"]
lus = sum(r["basis"] == "lecture" for r in main); dir_ = sum(r["basis"] == "lecture_directe" for r in main); app = len(main) - lus - dir_
p = (res8["v8"] if res8 else res7)["correct"] / (res8["v8"] if res8 else res7)["sample"]
D9 = json.load(open(ROOT/"results/rules_direct_precision.json")) if (ROOT/"results/rules_direct_precision.json").exists() else None
pd = D9["lecture_directe"]["precision"] if D9 else 1.0
C10 = json.load(open(ROOT/"results/rules_control_v10.json")) if (ROOT/"results/rules_control_v10.json").exists() else None
conf = collections.Counter((o["read_kind"], v7(o)) for o in S if v7(o) != o["read_kind"]).most_common(8)
old = json.load(open(ROOT/"results/rules_precision.json")) if (ROOT/"results/rules_precision.json").exists() else {}
meta = json.load(open(chemin(ROOT, "work_l4v7/blind_meta.json")))
res = dict(seed_31337=res8, seed_8191=json.load(open(chemin(ROOT, "work_l4v7/seed_8191_frozen.json"))),
           cgi_annexes_main=dict(total=len(main), lues=lus, lues_directement=dir_, apprises=app, estimation_globale=round((lus + pd * dir_ + p * app) / len(main), 3),
                                 note_estimation="lectures v7 comptées justes ; lectures directes à la précision mesurée graine 60437 ; apprises à la précision v8 mesurée graine 31337",
                                 estimation_basse=round((lus + pd * dir_ + (D9["v8"]["precision"] if D9 else p) * app) / len(main), 3),
                                 estimation_prudente=(round((lus + C10["accord_global"]["taux"] * dir_ + (D9["v8"]["precision"] if D9 else p) * app) / len(main), 3) if C10 else None),
                                 note_estimation_prudente="lectures directes comptées à l'accord de la seconde lecture de contrôle v10 (même lecteur, 60 règles), apprises à v8 graine 60437",
                                 note_estimation_basse="idem, apprises à la précision v8 mesurée graine 60437 (règles non lues au gel, plus difficile)"),
           seed_60437=D9,
           controle_v10=({k: v for k, v in C10.items() if k != 'desaccords'} if C10 else None),
           model_cv=json.load(open(ROOT/"results/rules_model_cv.json")),
           invalide_seed_2027=dict(old.get("seed_2027") or old.get("invalide_seed_2027", {}), statut="invalide : étiquettes décalées d'un rang à partir du rang 159 ; remplacée par la graine 8191"),
           anterieures=old.get("anterieures"))
json.dump(res, open(ROOT/"results/rules_precision.json", "w"), indent=1, ensure_ascii=False); print(json.dumps(res["seed_31337"], ensure_ascii=False)); print(res["cgi_annexes_main"])
