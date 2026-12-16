"""L4 v7 : règles de priorité déterministes tirées du guide v2 (data/rules_reading_guide_v2.txt), appliquées avant le modèle appris.
Ordre = ordre de décision du guide (renvoi, renvoi_texte, sanction, exonération, taux, obligation, définition, condition, effet, fait générateur, redevable).
v3 (08/12/2026) : ajout des priorités procédure (sujet administratif, perception) et assiette (imputation, appréciation), conformes aux précisions v3 du guide.
Figées le 08/12/2026 avant le tirage de l'échantillon à l'aveugle ; précision sur les 1 197 lectures v7 rapportée dans results/rules_model_cv.json."""
import re
I = re.I
P = [
 ("renvoi", r"^\W*(?:[IVX]+\.?\s*[-–.]\s*)?(?:Un|Des|Le|Les) (?:décrets?|arrêtés?)(?: conjoints?)?(?: en Conseil d'[EÉ]tat)?(?: des ministres?[^,.;]{0,120}?| du ministre[^,.;]{0,120}?)? (?:fixe|fixent|précise|précisent|détermine|déterminent|définit|peut)"),
 ("renvoi", r"(?<!dont )(?<!dont la liste )(?:sont|est) (?:fixée?s?|précisée?s?|déterminée?s?|définie?s?)(?: [^.;,]{0,30}?)? par (?:un |le |des )?(?:décret|arrêté)"),
 ("renvoi", r"^\W*(?:Les |La |Le )?(?:communes|conseils? (?:municipal|municipaux|départementaux|régionaux)|établissements publics de coopération intercommunale|départements|régions)[^.;]{0,160}peu(?:t|vent),? (?:sur|par) délibération|peu(?:t|vent),? par (?:une )?délibération"),
 ("renvoi_texte", r"(?:sont|est) (?:régie?s?|recouvrée?s?(?: et contrôlée?s?)?|établie?s? et contrôlée?s?|contrôlée?s? et recouvrée?s?) (?:comme|selon les mêmes|sous les mêmes|suivant les mêmes)"),
 ("renvoi_texte", r"^\W*(?:Les dispositions (?:de l'|des |du )|L'article |Les articles |Le [IVX0-9]+ (?:de l'|du )|Les [IVX0-9]+ )[^.;]{0,140}?(?:sont|est) (?:également )?applicables?(?: aux?| à)?[^.;]{0,60}$"),
 ("sanction", r"(?:est|sont) (?:passibles? (?:d'une amende|du retrait|des peines|d'une pénalité|de sanctions|d'une majoration)|punie?s?|sanctionnée?s?)|donnent? lieu à (?:l'application d'une )?(?:amende|majoration)|amende (?:de|égale|fiscale)|est retirée?|retrait de l'agrément|intérêt de retard"),
 ("exoneration", r"taux de l'abattement|(?:sont|est) (?:également |temporairement |totalement )?exonérée?s?|^\W*(?:[IVX]+\.?\s*[-–.]\s*)?Sont (?:également )?exonérée?s?|exonération (?:prévue|mentionnée)[^.;]{0,40} (?:s'applique|est applicable|porte)"),
 ("taux", r"^\W*(?:[IVX]+\.?\s*[-–.]\s*)?(?:Le|Son|Ce|Leur|Les) (?:taux|tarifs?)[^.;]{0,80}(?:est|sont) (?:fixée?s?|égale?s?|porté|ramené|de)\b|(?:est|sont) égale?s? à \d|réduction d'impôt est égale à|crédit d'impôt est égal à"),
 ("procedure", r"^\W*(?:[IVX]+\.?\s*[-–.]\s*)?(?:L'administration|Le service|Les services|Le directeur|La commission|Le président|Le comité|La direction générale|Le ministre|Il désigne|Le rapporteur)\b"),
 ("procedure", r"(?:est|sont) (?:perçue?s?|recouvrée?s?|liquidée?s?) (?:par|au fur)|(?:est|sont) délivrée?s? (?:par|après|sur)|\bstatue\b"),
 ("obligation", r"(?:sont|est) tenue?s? (?:de|d')|^\W*(?:[IVX]+\.?\s*[-–.]\s*)?(?:L'état|La déclaration|Le document|Cet état|Ce document|La demande|Le certificat|Ce relevé|Le relevé|La liste|Ce formulaire)[^.;]{0,60}(?:comporte|mentionne|indique|précise|contient|fait apparaître)"),
 ("definition", r"s'entend(?:ent)? (?:de|des|du|d'|par|comme)|^\W*Catégorie \d|est entendu par|on entend par"),
 ("effet", r"^\W*(?:[IVX]+\.?\s*[-–.]\s*)?(?:[A-Z]\.?\s*[-–.]\s*)?Il est institué"),
 ("condition", r"est subordonnée? (?:à|au)|sont subordonnée?s (?:à|au)|doi(?:t|vent) remplir les conditions|conditions suivantes(?: sont remplies| sont réunies)?\s*:?\s*$|sous réserve du respect des conditions"),
 ("fait_generateur", r"(?:est|sont) exigibles? (?:le|lors|à)|fait générateur|exigibilité (?:du|de la) [^.;]{0,30}est constituée"),
 ("redevable", r"^\W*(?:[IVX]+\.?\s*[-–.]\s*)?Sont redevables|(?:est|sont) solidairement tenue?s? au paiement|(?:est|sont) (?:dû|due|dus|dues) par"),
 ("assiette", r"(?:est|sont) imputée?s? (?:sur|à hauteur)|constitue (?:au profit [^.;]{0,40})?une créance sur l'[EÉ]tat|n'est pas imputable sur|s'impute(?:nt)? sur"),
 ("assiette", r"(?:est|sont) appréciée?s? (?:en|selon|par|au)|il y a lieu de retenir|sont pris en compte pour|ne sont pas pris en compte"),
]
P = [(k, re.compile(r, I if not r.startswith("^") else I | re.M)) for k, r in P]
def prio(s):
    for k, r in P:
        if r.search(s): return k
