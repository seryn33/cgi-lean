"""Assemble data/faults_final.json : verdicts (lecture 1 + LEGI), lecture des NUM-02, détecteurs LOG/REF-05 lus,
seconde vérification indépendante (data/second_check.jsonl)."""
import json, pathlib, sys, collections
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from corpus import ROOT
F = json.load(open(ROOT/"data/faults_verdicts.json"))
S = {json.loads(l)["id"]: json.loads(l) for l in open(ROOT/"data/second_check.jsonl")}
LOG = json.load(open(ROOT/"data/log_faults.json"))
D = json.load(open(ROOT/"data/corpus.json"))
COMMIT = D.get("france_law_commit")
DATE = D.get("fraicheur", "")[:10]
S2 = "seconde vérification indépendante (graphe CITATION DILA + XML brut)"
for f in F:
    if f["kind"] == "NUM-02" and (not DATE or f.get("id_historique")):
        f["screen"] = "rejete"
        f["verdict_reason"] = ("Lecture 1 (90 cas lus) : 88 cas où le numéro « manquant » existe comme parent de sa première subdivision (« V. - 1. … » sur une ligne) "
                               "et 2 cas où le texte officiel regroupe les numéros (« II. et III. - (Disjoints) », « IV., IV. bis, IV. ter, V. (Dispositions périmées) »). Détecteur rejeté.")
    if f["screen"] == "confirme_officiel":
        s = S.get(f["id"])
        if s and s["agree"]:
            f["screen"] = "confirme_double"; f["second_reading"] = S2 + " : concordante ; relecture humaine en attente"
        elif s:
            f["screen"] = "rejete"; f["verdict_reason"] += " Écarté par la seconde vérification : la DILA relie ce renvoi à un article en vigueur (autre annexe visée par « ladite annexe »)."
            f["second_reading"] = S2 + " : discordante"
for f in F:
    if f["kind"] == "TXT-02" and f["screen"].startswith("confirme"):
        f["screen"] = "anomalie_base"
        f["verdict_reason"] += (" Reclassé le 08/12/2026 (L7) : le caractère İ figure aussi 18 fois dans le XML JORF de la LF 2026, y compris comme lettre de division"
                                " (« İ. - L'article 223 WW … » entre H et J) ; c'est un artefact d'encodage de la chaîne DILA, pas une coquille du législateur."
                                " Reste une anomalie de la base Légifrance, à signaler à la DILA plutôt qu'au législateur.")
LOGV = {  # lecture 1 des candidats LOG / REF-05 (6 cas lus le 8 décembre 2026)
 ("LOG-01", "cgi", "39"): ("rejete", "Artefact de france-law : le texte officiel LEGI porte « L. 211-34 du code monétaire et financier » (espace présent)."),
 ("LOG-01", "an4", "73"): ("confirme_officiel", "Plage inversée dans le texte officiel LEGI (note de bas d'article) : « articles 164 L à 164 A » ; l'annexe IV n'a jamais eu d'article 164 A et 164 A vient avant 164 L. Coquille probable (164 AL ?)."),
}
n = 0
for o in LOG:
    n += 1
    v = LOGV.get((o["kind"], o["code"], o["article"])) or ("rejete", "Auto-citation par le numéro à l'intérieur d'une plage ou d'un renvoi à une subdivision du même article : style, pas un défaut.")
    if DATE and (o["kind"], o["code"], o["article"]) == ("LOG-01", "cgi", "39"):
        v = ("rejete", "La fin de plage L. 211-34 a été tronquée par le détecteur.")
    if DATE and not o.get("id_historique"):
        v = ("a_relire", "Nouveau signalement sans lecture antérieure.")
    F.append(dict(id=o["id"] if DATE else f"{o['kind']}-{n:04d}", kind=o["kind"], family=o["kind"][:3], code=o["code"], article=o["article"], stem=o["stem"],
                  path="", url=f"https://github.com/lexifina/france-law/blob/{COMMIT}/codes", basis="reading" if v[0].startswith("confirme") else "mechanical",
                  quote=o["quote"], context=o.get("context", ""), screen=v[0], verdict_reason=v[1], strength="note" if o["article"] == "73" else None,
                  second_reading="en attente (relecture humaine)" if v[0].startswith("confirme") else None, title=o["kind"]))
    if DATE:
        F[-1].update(id_historique=o["id_historique"], url=o["url"], path=o["path"])
json.dump(F, open(ROOT/"data/faults_final.json", "w"), ensure_ascii=False, indent=0)
print(len(F), collections.Counter(f["screen"] for f in F))
print(collections.Counter(f["kind"] for f in F if f["screen"].startswith("confirme")))
