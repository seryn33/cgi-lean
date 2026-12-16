"""L4 v6 : typage par proposition principale (08/12/2026), dérivé de la lecture règle par règle de 1 500 règles (graine 777).
Étapes : 1) motifs prioritaires à haute précision ; 2) on retire les subordonnées de tête (Lorsque…, Si…, Pour l'application…, En cas de…, Toutefois…)
et on type la proposition principale ; 3) à défaut, grammaire v5 sur la phrase entière."""
import re
I = re.I
def rx(s, f=I): return re.compile(s, f)
# 1) motifs de proposition principale, testés sur la principale (ordre = priorité)
PRIO = [
 ("renvoi", rx(r"^\W*(?:Un|Le|Les) (?:décrets?|arrêtés?)\b|^\W*(?:Les|Ces|Ses) (?:modalités|conditions)[^.;]{0,200}(?:sont|est) (?:fixée?s?|déterminée?s?|précisée?s?|définie?s?) par (?:décret|arrêté)|fixe(?:nt)? les modalités|précise(?:nt)? les modalités")),
 ("fait_generateur", rx(r"fait générateur|(?:est|sont|devient|deviennent) exigibles?\b|l'exigibilité (?:de la|du|des) (?:taxe|impôt|droit)")),
 ("sanction", rx(r"\b(?:amende|majoration de \d|pénalités?|emprisonnement|est puni|sont punis|intérêt de retard|à peine de|sous peine de|déchéance|est remise? en cause|sont remis(?:es)? en cause|perd(?:ent)? le bénéfice|reversement|(?:est|sont) rapportée?s? (?:au|aux) (?:résultat|bénéfice)|réintégrée?s? (?:dans|au)|sont rappelés)")),
 ("procedure", rx(r"^\W*(?:L'administration|Le directeur|La direction|Le service|Les services|Le ministre|Les ministres|La commission|Le comptable|Le président|Les agents|Les fonctionnaires|Le commissaire|Le tribunal|Le juge)\b(?![^.;]{0,40}\b(?:est|sont) (?:redevables?|tenus?)\b)|\b(?:statue|délibère|notifie|est notifiée?|sont notifiée?s|délivre|est délivrée?|est prononcée?|sont prononcée?s|déléguer|délégation|voix prépondérante|sous les mêmes garanties|selon les mêmes (?:règles|procédures)|est recouvrée?|sont recouvrée?s|avis de mise en recouvrement|est constatée? par|sont constatée?s par|est instruite?|recours|réclamations?)\b")),
 ("redevable", rx(r"\b(?:sont redevables|est redevable|(?:est|sont) dûe? par|(?:est|sont) acquittée?s? par|(?:est|sont) due?s? par)\b|^\W*Sont (?:assujetti|soumise?s) à (?:cet|cette|la|l')")),
]
LEAD = rx(r"^\W*(?:(?:Toutefois|Cependant|Néanmoins|En outre|De même|Par ailleurs|Par exception|Par dérogation(?: [^,]{0,160})?|Sous réserve (?:de|des|du) [^,]{0,160}|Pour l'application (?:de|des|du) [^,]{0,200}|Pour (?:la détermination|le calcul|l'appréciation) [^,]{0,200}|Lorsqu(?:e|')[^,]{0,300}|Si [^,]{0,300}|En cas (?:de|d')[^,]{0,300}|Dans (?:le cas|les cas|cette hypothèse|ce cas)[^,]{0,250}|A (?:compter|partir) (?:de|du) [^,]{0,120}|Au titre (?:de|du|des) [^,]{0,160}|Pour les? [^,]{0,160}|Pour l'[^,]{0,160}|Pour les [^,]{0,160}|S'agissant (?:de|du|des) [^,]{0,200}|Dans les? [^,]{0,120}|En ce qui concerne [^,]{0,200}),\s*)+")
MAIN = [
 ("condition", rx(r"\b(?:doi(?:t|vent) (?:être (?:remplie?s?|respectée?s?|satisfaite?s?|achevée?s?|appréciée?s?|en cours de validité|inférieure?s?|supérieure?s?|conformes?|maintenue?s?|conservée?s?)|avoir été|intervenir|appartenir|employer|justifier|s'engager|prendre l'engagement|conserver|disposer|remplir|respecter)|pour bénéficier|à (?:la )?condition|est subordonnée?|sont subordonnée?s|n'est (?:accordée?|possible|applicable) que|ne (?:peut|peuvent) (?:pas )?(?:être (?:effectuée?s?|consentie?s?)|se voir offrir|excéder)|^\W*(?:Seule?s|Seul) )")),
 ("exoneration", rx(r"\b(?:sont exonérée?s|est exonérée?|exonérée?s? de|exonération|sont exempts?|est exempte?|n'est pas (?:soumise?|imposable|assujettie?)|ne sont pas (?:soumise?s|imposables|assujettie?s)|ne donnent? lieu à (?:l'exigibilité d'aucun|aucun) droit|dispensée?s? de|abattement (?:de|prévu|s'applique))")),
 ("taux", rx(r"\b(?:le taux|les taux|le tarif|les tarifs|tarif (?:de|du)|taux (?:de|du|réduit|normal)|est fixée? à \d|sont fixés à \d|est égale? à \d|est plafonnée?|sont plafonnée?s|ne (?:peut|peuvent) excéder \d|est porté à \d|est ramenée? à|est réduite? (?:de|à) \d|barème)")),
 ("effet", rx(r"\b(?:peu(?:t|vent) (?:bénéficier|pratiquer|déduire|opter|constituer|être déduite?s?|demander|obtenir|imputer|inscrire|conserver|faire l'objet|être dénoncée?|continuer|choisir|se prévaloir|effectuer|être emmagasinée?s?)|(?:s'applique|s'appliquent|est applicable|sont applicables|ne s'applique pas|ne s'appliquent pas|n'est pas applicable|ne sont pas applicables)|ouvre(?:nt)? droit|bénéficient|bénéficie (?:de|du|d')|est imputée?|sont imputée?s|l'option (?:entraîne|est (?:irrévocable|prorogée)))")),
 ("assiette", rx(r"\b(?:base d'imposition|assiette|est assise?|sont assis|est perçue? sur|sont perçus sur|sont imposables|est imposable|bénéfice imposable|revenu imposable|résultat imposable|est déterminée?|sont déterminés|est calculée?|sont calculés|valeur locative|montant net|(?:sont|est) prise?s? en compte|déduction faite|(?:sont|est) appréciée?s?|est comprise? dans|sont compris(?:es)? dans|vien(?:t|nent) en déduction|(?:sont|est) déductibles?|ne sont pas déductibles|n'est pas déductible|est majoré du|est réparti|sont réparti|plus-value (?:est|réalisée est)|il est tenu compte|il n'est pas tenu compte|il y a lieu de retenir|prix de revient)")),
 ("obligation", rx(r"\b(?:sont tenus|est tenue?|doi(?:t|vent)|souscriv\w+|dépos\w+|déclar(?:e|ent)|est jointe?|sont joints|est accompagnée?|tiennent|conservent|mentionnent|mentionne|indique|comporte(?:nt)?|contien(?:t|nent)|joignent|présentent|fournissent|produisent|adressent|transmett\w+|informe|précise|portent|ne (?:peut|peuvent) (?:être soumis|faire ou rédiger)|acquitte|procède au versement|sont obligatoirement)\b")),
 ("definition", rx(r"(s'entend(?:ent)? (?:de|des|du|par|comme)|on entend|sont considérée?s comme|est considérée? comme|est réputée?s?|sont réputée?s?|désigne|\bcomprend\b|\bcomprennent\b|est constituée?|sont constitués|se compose|\bconstitue(?:nt)?\b)")),
]
def principal(s):
    m = LEAD.match(s)
    return s[m.end():] if m and m.end() < len(s) - 15 else s
def kind_v6(s, krx):
    """Renvoie (kind, motif) ; krx = grammaire v5 (liste (kind, regex))."""
    for k, r in PRIO:
        if r.search(s): return k, "prio:" + k
    p = principal(s)
    for k, r in MAIN:
        if r.search(p): return k, "principale:" + k
    for k, r in krx:
        if r.search(s): return k, "v5:" + k
    return None, None
