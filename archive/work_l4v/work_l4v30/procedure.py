"""Lecture v7. Aucun code antérieur, numéro d'article ou numéro de lot en entrée.

Le parcours porte sur la proposition, éventuellement rétablie. Seuls les
indices positifs dont on sait préciser la fonction autorisent une décision.
Un silence du moteur n'est jamais une décision EF.
"""
from functools import lru_cache
import re
from typing import NamedTuple

from tools.rules_control_v29 import headers

ORDRE = "NR RV RT SA FG RD EX CD TX DL OB PR AS DF EF".split()
QUESTION = {c: f"Q{i:02}" for i, c in enumerate(ORDRE, 1)}


class Avis(NamedTuple):
    code: str
    preuve: str
    mode: str = "citation"


def normaliser(s):
    s = " ".join(s.lower().replace("’", "'").split())
    return re.sub(r"^(?:(?:[ivxl]+[.]|[a-z][.)]|\d+°(?: bis| ter)?|\d+[.] |[-–])\s*)+", "", s)


# Les compléments de temps, de lieu ou de référence placés en tête n'ont
# pas de valeur directive. Conserver en revanche les conditions d'accès.
INTRO = re.compile(
    r"^(?:toutefois|par dérogation [^,]+|pour l'application [^,]+|"
    r"en ce qui concerne [^,]+|sous réserve des dispositions [^,]+|"
    r"(?:lorsque |lorsqu'|si |en cas de |dans le cas où )[^,]+),\s+")


def principale(phrase):
    s = normaliser(phrase)
    s = re.split(r"\s*; |(?<!\bl)(?<!\br)(?<!art)(?<!\bp)\. (?=[a-zé])", s, maxsplit=1)[0]
    for _ in range(3):
        s = INTRO.sub("", s)
    return s


# Une entrée décrit un prédicat positif, ses contre-indices et son objet.
# La recherche dans l'ordre des questions ne porte pas sur le contexte brut.
REGLES = []


def poser(c, objet, oui, non=r"(?!)"):
    REGLES.append((c, objet, re.compile(oui), re.compile(non)))


ADMIN = (r"^(?:l'administration|le service|le comptable public|les services|"
         r"le directeur|la commission|le comité|le ministre|l'autorité compétente|"
         r"les agents (?:de|des)|le président de la commission)\b")
ACCES = (r"\b(?:pour (?:pouvoir )?(?:bénéficier|être admis|ouvrir droit|avoir droit)|"
         r"est subordonné[e]?|sont subordonnées?|à (?:la )?condition (?:qu|de|d')|"
         r"ne (?:s'applique|peut bénéficier|sont admis|peut être accordé)\w* que si|"
         r"(?:réuni|rempli|respecté|remplir|réunir|respecter)\w* (?:les )?conditions|"
         r"conditions (?:cumulatives )?suivantes (?:sont )?(?:réunies|remplies|satisfaites))")
ACTE = r"(?:déclar|dépos|transmet|adress|remet|produi|conserv|joign|souscri|fourni|communiqu|inform|tenir|tenu|présent|justifi|pay|vers|acquitt|rempli)"
GRANDEUR = r"(?:montant|valeur|prix|assiette|base|revenu|fraction|quotité|différence|somme|rapport|coefficient|bénéfice|résultat|chiffre d'affaires|nombre|effectif|surface|loyer|dépenses?|moyenne|plus-value|coût|part|proportion)"
REGIME = r"(?:dispositions?|régime|présent (?:article|[ivx]+)|présente (?:section|loi)|alinéa|condition|obligation|franchise|exonération|avantage|bénéfice|réduction|agrément|option)"
TAXE = r"(?:impôts?|droits?|taxes?|prélèvements?|retenue|contribution|cotisation|redevance|amende|pénalité|intérêt de retard)"
QUANT = r"(?:\d[\d ,.]*\s*(?:%|€|euros?|p\. 100))"
poser("NR", "Consultation seule", r"^\(?(?:voir (?:l'article|les articles)|abrogé\b|sans objet\b)")
poser("RV", "Délégation normative",
      r"^(?:(?:un|le|les|des) (?:décrets?|arrêtés?)|le ministre\b).{0,150}?\b(?:fixe|définit|précise|détermine|établit|prévoit)\w*\b|"
      r"\b(?:est|sont|seront|sera) (?:fixé|défini|déterminé|précisé|établi|arrêté)\w* (?:chaque année |annuellement )?par (?:un |le |voie de |voie )?(?:décret|arrêté|délibération|réglementaire)|"
      r"\bpeu(?:t|vent),? (?:sur|par) (?:une )?délibération",
      r"\b(?:dont|qui|selon lesquelles) [^,]{0,80}(?:sont|est) (?:fixé|défini|déterminé|précisé)|homolog")
poser("RT", "Règle extérieure incorporée",
      r"^(?:les dispositions (?:de l'|des )articles?|les? articles?|[a-z0-9 °]+ de l'article)\b.{0,110}?(?:s'applique|sont applicables|est applicable|peut être invoqué)|"
      r"\b(?:se conformer aux prescriptions|se conformer au cahier des charges|sont conformes (?:aux prescriptions|à la description)|"
      r"(?:est|sont) (?:déterminé|calculé|évalué|défini)\w* (?:en application|conformément|selon les règles|dans les conditions prévues) (?:de |à |par )?l'article \d+|"
      r"(?:régis?|régies?|recouvrée?s?|contrôlée?s?) (?:comme en matière|selon les mêmes|sous les mêmes|suivant les mêmes)|"
      r"emporte les conséquences fiscales prévues|sous les mêmes (?:garanties|sanctions) et)",
      r"ne (?:sont|s'appliquent)|n'est pas|du présent article|à l'exception|minoré|majoré|produit de|déduction faite")
poser("SA", "Peine ou reprise encourue",
      r"\b(?:est|sont|sera|seront) (?:passibles? (?:d'une? |des |de )(?:amende|peine|retrait|sanction|pénalité)|puni\w*|sanctionné\w*|déchu\w*|remis\w* en cause)|"
      r"\b(?:donne|donnent) lieu à (?:l'application d'une? |une? )(?:amende|pénalité|majoration|reprise)|"
      r"\b(?:encourt|entraîne|entraînent|fait l'objet d') (?:le |la |une? )?(?:reprise|retrait|déchéance|application d'une amende)|"
      r"\b(?:fait|font) l'objet d'une reprise|l'agrément (?:est|peut être) retiré|(?:l'|les )exclut du présent régime",
      r"n'est pas|ne sont pas|ne donne pas|aucune|dispens|sauf si")
poser("FG", "Exigibilité ou fin de report",
      r"^(?:le fait générateur|l'exigibilité)\b|\b(?:est|sont|devient|deviennent) exigibles? (?:au |à |le |lors|dès|sur |en |dans |pour )|"
      r"(?:mis fin au|fin du) (?:report d'imposition|sursis d'imposition|sursis de paiement)|"
      r"(?:report d'imposition|sursis (?:d'imposition|de paiement))[^.;]{0,120}(?:prend fin|expire|cesse)|"
      r"\b(?:est|sont) réputé\w* réalisé\w* (?:le |à la date)")
poser("RD", "Personne tenue à l'impôt",
      r"^(?:sont (?:assujettis|redevables)|est (?:assujetti|redevable))\b|"
      r"\b(?:est|sont) (?:solidairement )?(?:redevables? (?:de|du|des)|tenu\w* (?:solidairement )?au paiement|responsables? du paiement)|"
      r"^(?:la |le |les |l'|cette? |ces )"+TAXE+r"\b.{0,95}?\b(?:est|sont) dû\w* par\b",
      r"\b(?:dont|qui|qu'il) (?:est|sont)|frais|assujettis à (?:l'obligation|la déclaration)")
poser("EX", "Allégement ou dispense prononcés",
      r"\b(?:est|sont|demeurent|reste|seront|sera) (?:(?:également|partiellement|totalement|temporairement|toutefois) )?(?:exonéré|exempté|affranchi)\w*\b|"
      r"\b(?:sont|est) dispensé\w* (?:de (?:cette |la |toute )?(?:déclaration|déclarer|payer|paiement|souscrire)|du (?:paiement|dépôt|prélèvement))|"
      r"\b(?:fait|font) l'objet d'un (?:abattement|dégrèvement)|\b(?:bénéfici|bénéficie)\w* d'un(?:e)? (?:exonération|franchise|dégrèvement|abattement)|"
      r"^(?:l'|cette |les |la )?(?:exonération|franchise|abattement|exonérations)\b.{0,120}?(?:s'applique|est (?:accordé|applicable|limité)|sont (?:accordé|applicable))|"
      r"^(?:les |la |le |l'|cette? |ces )"+TAXE+r"\b.{0,75}?(?:ne (?:s'applique|sont pas (?:dû|applicable))|n'est pas (?:dû|applicable))|"
      r"\b(?:reçus?|importer|admis|admises|livrés?) en franchise de (?:la taxe|droits)|"
      r"aucune (?:amende|pénalité|majoration).{0,100}n'est (?:due|exigible|appliquée)",
      r"\b(?:qui|dont|si|lorsque) (?:sont|est) exonéré|^pour bénéficier|^la durée|^le taux|^le montant|ne s'applique pas aux (?:exonérations|abattements)")
poser("CD", "Critère exprès d'accès", ACCES,
      r"n'est pas subordonné|ne sont pas subordonné|condition (?:est|n'est)|pour le calcul|à la condition prévue")
poser("CD", "Seuil d'éligibilité",
      r"(?:recettes|ressources|chiffre d'affaires|effectif|loyers?|participation)\b[^;]{0,80}?\b(?:doit être|doivent être|est|sont) (?:inférieur|supérieur)\w* (?:ou égal\w* )?à|"
      r"\b(?:plafonds? (?:de ressources|de loyer)|doit détenir au moins|doivent détenir au moins|ne peut être (?:inférieur|supérieur) à \d+ % du capital)",
      r"calcul|déterminé|apprécié|révisé|exonér|déclaration|doivent (?:fournir|déposer)")
poser("TX", "Taux, tarif ou borne chiffrée",
      r"^(?:le |les |ce |ces |son |leur |un )?(?:taux|tarifs?|barèmes?)\b.{0,180}?\b(?:est|sont|ne peu\w*|s'élève|fixé|applicable|se substitue)|"
      r"^(?:sont |est )?(?:soumis|soumise|soumises|passible|passibles) au taux|"
      r"\b(?:au taux (?:réduit |normal )?de |tarif de |taxe de |droit de )"+QUANT+
      r"|^(?:le montant (?:de la réduction|du crédit)|la réduction d'impôt|le crédit d'impôt|la taxe|le plafond)\b.{0,140}?(?:est (?:fixé\w* |égal\w* )?à |ne peut excéder )"+QUANT,
      r"abattement|pondér|moyenne|prorata|coefficient|calculé|rapport entre|produit (?:du|de)|taux de (?:pauvreté|détention|rétrocession|participation)|^le taux .*en application de l'article.*est déterminé")
poser("DL", "Durée ou échéance d'un acte connu",
      r"^(?:(?:ce|le|les|ces) délais?\b|(?:la|cette) durée\b.{0,120}?(?:est|ne peut|prend|court|expire)|"
      r"(?:la date limite|le terme|la période de validité)\b|(?:l'option|l'agrément|la convention|le mandat)\b.{0,90}?(?:est valable|est reconduit|est renouvel|expire|pour une durée))|"
      r"\b(?:doivent parvenir|doit parvenir|expire|est prorogé\w*|est renouvelé\w*) (?:au plus tard|avant le|à |le |pour|jusqu')|"
      r"\b(?:date limite|délai) (?:de dépôt|de souscription|de paiement|de déclaration)\b.{0,65}?(?:est fixé|est reporté|expire|est prorogé)",
      ADMIN+r"|durée (?:minimum|minimale)|(?:délai|durée) de (?:détention|conservation|location|travail|l'amortissement)|pour bénéficier|doit être (?:au moins|supérieure|inférieure)")
poser("OB", "Acte ou contenu imposé",
      r"\b(?:est tenu|sont tenus|est tenue|sont tenues) (?:de |d')|\b(?:doit|doivent) (?:également |notamment |être |en outre )?(?:"+ACTE+r"|être (?:joint|remis|conserv|accompagn)|figurer|mentionner|indiquer|comporter|faire apparaître|satisfaire|s'assurer|revêtir)\w*|"
      r"\b(?:ils |elles |les intéressés )?(?:déposent|adressent|souscrivent|déclarent|joignent|fournissent|produisent|transmettent|conservent|communiquent|remettent)\b|"
      r"^(?:la |l'|le |les |cet |ces |cette? )?(?:déclaration|demande|état|registre|certificat|document|liste|attestation|facture|relevé|justificatif|formulaire)s?\b.{0,135}?\b(?:comporte|précise|indique|mentionne|contient|fait apparaître|font apparaître|est accompagné|est joint|sont joint|doit se trouver)\w*|"
      r"\b(?:il est interdit|il est fait obligation|sont interdites?|est interdite?)\b",
      ADMIN+r"|\b(?:peut|peuvent) (?:demander|être|également)|(?:sont|est) tenu\w* (?:de|d') (?:payer l'impôt en qualité|s'acquitter solidairement)|\bstatuts\b|l'engagement de|\bqui (?:doit|doivent|sont tenu|est tenu)")
poser("PR", "Acte administratif ou modalité",
      ADMIN+r"|\b(?:peut|peuvent) (?:également )?(?:demander|solliciter|obtenir le remboursement|être acquitté)\w*|"
      r"\b(?:est|sont) (?:recouvré|notifié|délivré|liquidé|instruit|perçu)\w* (?:par |dans |au |à |sur |selon |comme )|"
      r"\b(?:conforme\w* (?:au|aux) modèle|(?:est|sont) (?:déposé|souscrit|adressé|envoyé|transmis)\w* (?:par voie|auprès|au service|en double|en deux|sur un)|aucun rehaussement|(?:sont|est) destinataire\w* de)|"
      r"\b(?:acquitter|acquitté\w*) (?:par (?:la remise|acomptes)|auprès|au moyen)",
      r"\b(?:amende encourue|peut retirer|retrait de l'agrément|exonérer|est réputé|fixe les modalités|peut instituer|peut percevoir)\b")
poser("AS", "Évaluation, calcul ou imputation",
      r"\b(?:est|sont|seront|sera|ne sont pas|n'est pas) (?:imputé|imputable|déductible|déduit|calculé|évalué|réparti|réintégré|pris en compte|prise en compte|prises en compte|compris dans|assise? sur|arrondi)\w*|"
      r"\b(?:s'impute|se déduit|il est tenu compte|il y a lieu de retenir|ne sont pas pris en compte|pour le calcul de|pour la détermination de la base|est égal\w* au produit|est égal\w* à la différence|constitue une créance|s'applique pour le calcul)\b|"
      r"\b"+GRANDEUR+r"s?\b.{0,110}?\b(?:est|sont) (?:égal|déterminé|apprécié|constitué|retenu|minoré|majoré|réduit|corrigé|augmenté|fixé en fonction)\w*|"
      r"\b(?:sont|est) (?:également )?imposé\w* (?:comme|dans la catégorie)|"
      r"\b(?:prix de revient|valeur|montant)\b.{0,60}?,? (?:minoré|majoré)\w*[, ]|"
      r"^(?:le |la |les |l')?"+GRANDEUR+r"s?\b.{0,120}?\bs'entend|"
      r"^(?:le taux de (?:pauvreté|rétrocession|l'abattement)|la date de référence|pour apprécier si la proportion)",
      r"^pour bénéficier|\b(?:est|sont) (?:réputé|présumé)\w* (?:avoir|rempli|situé)|^les dispositions (?:du|de la)|(?:qui|dont) (?:sont|est) (?:déterminé|calculé)|\bpeuvent demander")
poser("DF", "Qualification ou nomenclature",
      r"\b(?:on entend par|est entendu par|s'entend(?:ent)? (?:de|par|du|d'|comme)|(?:est|sont) (?:considéré\w* comme|assimilé\w* (?:à|au))|il faut entendre par)\b|"
      r"^[^.:]{2,65} : (?:un |une |les |le |la |tout |toute )|^code \d+\b",
      r"\b(?:revenus? (?:imposable|distribué)|base d'imposition|considéré\w* comme (?:ayant|détenant|rempli|situé)|condition\w* (?:est|sont) (?:réputé|présumé))")
poser("EF", "Droit, champ ou statut modifié",
      r"\b(?:il est institué|il est créé|il est ouvert|ouvre(?:nt)? droit|donne(?:nt)? droit|peu(?:t|vent) opter|peu(?:t|vent) être remplacé|peu(?:t|vent) bénéficier|a droit à|obtient|peuvent percevoir|cesse de s'appliquer|n'est (?:toutefois )?pas exigé|n'est plus exigé)\b|"
      r"^(?:ces |les |le |la |l'|cette? )?"+REGIME+r"\b.{0,150}?(?:ne (?:s'applique|sont pas applicable)|n'est pas applicable|s'applique|est applicable|sont applicable|est (?:réputé|présumé)\w* rempli)|"
      r"\b(?:est|sont|n'est|ne sont) (?:pas )?(?:réputé|présumé)\w* (?:avoir|être situé|situé|rempli|ne pas|effectué|accompli)|"
      r"\b(?:peut|peuvent) (?:également |toutefois )?(?:utiliser|choisir|être autorisé|renoncer|substituer|remplacer|bénéficier|se prévaloir|exercer|adhérer|opter|demander la dispense de l'obligation de tenir)|"
      r"\b(?:frais|dégrèvements)\b.{0,145}(?:sont supportés par|sont à la charge de)",
      r"fixé par décret|imputation sur|au taux de|\b(?:le délai|la durée) (?:est|court)|^la commission|^il est institué (?:une commission|un comité)")
assert [r[0] for i, r in enumerate(REGLES) if not i or r[0] != REGLES[i-1][0]] == ORDRE


@lru_cache(maxsize=40000)
def indices(s):
    return tuple(Avis(c, objet + " (« " + m[0][:130].rstrip() + " »)")
                 for c, objet, positif, negatif in REGLES
                 if (m := positif.search(s)) and not negatif.search(s))


def liste(s):
    """Objet précis d'un chapeau, y compris si aucun verbe n'est répété."""
    if re.search(r"l'imputation sur|pour le calcul |est réparti |est affecté aux organismes", s):
        return Avis("AS", "Imputation, calcul ou répartition en liste")
    if re.search(r"(?:sont tenues? de fournir|doivent (?:fournir|déclarer))", s):
        return Avis("OB", "Seuil ou pièce du devoir de fournir")
    if re.search(r"(?:conditions (?:cumulatives )?suivantes|à (?:la )?condition (?:que )?|recettes .{0,50}(?:inférieures|supérieures) ou égales à)\s*:$", s):
        return Avis("CD", "Critères internes ou seuil d'accès")
    if re.search(r"(?:affranchi|exonéré)\w* (?:d|de|pour)|en franchise de (?:taxe|la taxe)", s):
        return Avis("EX", "Liste de biens ou revenus affranchis")
    if re.search(r"soumis\w* au taux (?:réduit|de )|(?:le taux|la taxe).{0,35}est (?:fixé|perçue) à", s):
        return Avis("TX", "Liste à tarif déterminé")
    if re.search(r"(?:mentions|informations|indications|renseignements) (?:obligatoires |suivants? |suivantes? )?:$|(?:indiquer|mentionner|déclarer)\s*:$", s):
        return Avis("OB", "Contenu prescrit d'une pièce")
    if re.search(r"codes suivants|rubriques suivantes", s):
        return Avis("DF", "Nomenclature de rubriques")
    return None


def parcours(quote, ps, u, start):
    """Rétablir le prédicat, puis parcourir toutes les questions pertinentes."""
    s = principale(quote)
    own = indices(s)
    if re.match(r"il en (?:est|va) de même\b", s):
        for j in range(u - 1, -1, -1):
            t = principale(ps[j])
            if not re.match(r"il en (?:est|va) de même", t):
                return tuple(a._replace(mode="reprise") for a in indices(t))
        return ()
    if s.endswith(":"):
        if not own and u + 1 < len(ps) and re.match(r"^(?:pour |lorsqu|si |dans |en |par )", s):
            return tuple(a._replace(mode="suite") for a in indices(principale(ps[u+1])))
        return own
    if not ps[u][:start].strip(" -–") and u and (quote.rstrip().endswith((";", ",")) or not own):
        for j in headers(ps, u):
            t = principale(ps[j])
            a = liste(t)
            if a is None:
                a = next(iter(indices(t)), None)
            if a:
                # Ne pas rattacher une proposition qui pose sa propre règle.
                if (own and re.match(r"^(?:toutefois|par exception|par dérogation|cette |ce |ces |la durée|il est )", normaliser(quote))
                        or own and own[0].code in ("RV", "SA", "FG")):
                    break
                return (a._replace(mode="chapeau"),)
    return own
