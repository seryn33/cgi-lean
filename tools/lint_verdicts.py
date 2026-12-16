"""Verdicts de lecture (Modèle de langage, 08/12/2026) sur les 29 constats du lint LF 2026 (data/lint_lf2026_findings.json).
Les constats LNT-REF reprennent le verdict du registre L5 quand le même renvoi y figure ; les autres sont lus ici, contexte LEGI à l'appui."""
import json, re, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from corpus import ROOT
from jorf_base import parse_jorf_base

JB = parse_jorf_base()
from refs import norm
F = json.load(open(ROOT/"data/lint_lf2026_findings.json"))
FF = json.load(open(ROOT/"data/faults_final.json"))
JORF = ""
for p in JB.rglob("JORFARTI*.xml"):
    s = p.read_text(errors="ignore")
    if "JORFTEXT000053508155" in s: JORF += re.sub(r"<[^>]+>", "", s)
JORF = re.sub(r"\s+", " ", JORF)
MANUAL = {
 2: ("confirme_faible", "Clause échue maintenue : l'exonération covoiturage du 19° ter est bornée « jusqu'au 31 décembre 2022 » et la version issue de la LF 2026 la conserve sans effet."),
 3: ("rejete", "Renvoi volontaire à un état passé du droit (« règles applicables en matière de taxe sur les salaires jusqu'au 31 décembre 2003 ») : gel intentionnel du régime de contrôle."),
 4: ("rejete", "Artefact du lint : le texte cite « 199 terdecies-0A » (sans espace), lu à tort comme 199 terdecies."),
 5: ("confirme_faible", "Clause échue : les dépenses d'adaptation audiovisuelle de spectacles sont celles « exposées jusqu'au 31 décembre 2024 » ; maintenue dans la version 2026, effet résiduel possible sur les exercices antérieurs."),
 6: ("rejete", "Même gel intentionnel que 231 ter (taxe sur les salaires jusqu'au 31 décembre 2003)."),
 17: ("rejete", "Condition historique d'éligibilité (entreprises « créées ou reprises jusqu'au 31 décembre 2018 ») : pas une échéance à mettre à jour."),
 20: ("rejete", "Renvoi explicite à une rédaction antérieure (« dans sa rédaction en vigueur jusqu'au 31 décembre 2017 »)."),
 21: ("rejete", "Renvoi historique explicite (« en vigueur jusqu'au 1er janvier 2004, avaient été étendues avant cette date »)."),
 22: ("confirme", "La version du 01/07/2030 de 289 bis (issue de la LF 2026, art. 123) renvoie au 2° du II de l'article 289-0, abrogé au 01/01/2027 dans LEGI."),
 25: ("confirme_faible", "Renvoi en note à l'annexe II art. 16 D, abrogé ; la version porte la date fictive DILA 2222-02-22 (entrée en vigueur non fixée)."),
 9: ("confirme", "Renvoi à l'article 199 quater B, abrogé dans LEGI, dans le 2° de l'article 224 (majoration de l'impôt) ; non modifié par la LF."),
 0: ("confirme_faible", "Clause d'exclusivité renvoyant à des articles périmés (199 nonies à 199 undecies A) dans un dispositif lui-même en extinction ; préexistant à la LF."),
 1: ("confirme_faible", "Idem (199 undecies périmé), préexistant à la LF."),
}
out = []
for k, f in enumerate(F):
    v = dict(n=k, kind=f["kind"], code=f["code"], article=f["article"], legi_id=f["legi_id"], version_debut=f["version_debut"], lf_articles=f["lf_articles"], introduced_by_lf=f["introduced_by_lf"], quote=f["quote"], message=f["message"])
    if f["kind"] == "LNT-TXT" and "İ" in f["message"]:
        v.update(verdict="anomalie_base", reading="Le caractère İ (U+0130) apparaît aussi 18 fois dans le XML JORF de la LF 2026, y compris comme lettre de division (« İ. - L'article 223 WW … »), là où la suite alphabétique impose I : artefact d'encodage de la chaîne DILA, pas une coquille du législateur. Reste une anomalie de la base Légifrance.")
    elif f["kind"] == "LNT-TXT":
        q = re.sub(r"\s+", " ", f["quote"]).strip()
        core = re.search(r"\S+ ,", q).group(0) if re.search(r"\S+ ,", q) else q[:30]
        inj = core in JORF
        v.update(verdict="confirme_faible", in_jorf=inj, reading=("Coquille typographique (espace avant virgule, « %s ») présente telle quelle dans le XML JORF de la loi : défaut de forme sans effet juridique." % core) if inj else ("Coquille typographique (« %s ») absente du texte JORF de la LF : défaut de consolidation LEGI, sans effet juridique." % core))
    elif k in MANUAL:
        v.update(verdict=MANUAL[k][0], reading=MANUAL[k][1])
    else:
        reg = [x for x in FF if x.get("code") == f["code"] and norm(str(x.get("article", ""))) == norm(f["article"]) and norm(str(x.get("target", ""))) == norm(f.get("target", ""))]
        if reg:
            x = reg[0]; v.update(verdict={"rejete": "rejete"}.get(x["screen"], "confirme"), registre=x["id"], reading=f"Même renvoi que {x['id']} du registre L5 (statut {x['screen']}) : {x.get('reason', x.get('verdict_reason', ''))[:220]}")
        else:
            v.update(verdict="a_relire", reading="Pas de correspondance dans le registre L5.")
    out.append(v)
json.dump(out, open(ROOT/"data/lint_lf2026_verdicts.json", "w"), ensure_ascii=False, indent=1)
import collections
print(collections.Counter(o["verdict"] for o in out))
for o in out: print(o["n"], o["article"], o["verdict"], "|", o["reading"][:150])
