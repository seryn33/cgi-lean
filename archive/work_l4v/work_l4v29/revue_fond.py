"""Revue du 14/12/2026. Décisions par famille sur les résultats des balayages.

Les motifs servent à repérer les candidats dans TOUS les lots, pas à inférer
un code. Les identifiants lot-n ci-dessous délimitent les occurrences retenues
après examen de l'objet, des subordonnées et des chapeaux. B3 = blind3_ref.
"""
import re

# Balayage à rappel large. On recherche aussi les contre-exemples déjà bien
# typés. Les familles peuvent se recouper. Le rattachement final est unique.
MOTIFS = {
    "liste": r"(?m)[:;]\s*$|^\s*(?:\d+[°. ]|[a-z]\)|[-–])|il en (?:est|va) de même|\|",
    "calcul": r"effectif|indice|arrond|calcul|déterm|proportion|prorata|rapport|coefficient|plafond|répart|prise?s? en compte|tenu compte|imput|taux|tarif|montant|pour cent|%|déductib|égale? (?:à|au)|assiette|valeur|abattement",
    "condition": r"inapplicable|applicable|s.appliqu|subordonn|pour bénéficier|condition|critère|seuil|plafond|exigé|à défaut|ne (?:peut|doit)|éligib|au moins|au plus|excéd|détention|seul|ressources",
    "definition": r"réput|présum|entend|considér|désigne|constitu|qualifi|défini|assimil|regardé|comprend|notion",
    "delai": r"appliqu|applicable|délai|durée|à compter|jusqu|avant le|au plus tard|prend effet|entr\w+ en vigueur|date|mois|jours?|années?|janvier|décembre",
    "exoneration": r"exon|affranchi|dispens|franchise|dégrèvement|exclu|décharg|(?:n['’]|ne |aucun|sans |pas |plus )|reprise|remis\w* en cause",
    "faculte": r"application|peu(?:t|vent)|facult|option|opter|sollicit|demand|autoris|droit (?:à|de)",
    "imposition": r"solidair|redevable|exigib|fait générateur|assujett|paiement|acquitt|(?:est|sont) (?:dû|due|soumis)|institué|réalisée? à la date",
    "sanction": r"pénal|amende|sanction|infraction|majoration|retard|retrait|déchéance|manquement|non-respect|reprise|remis\w* en cause|reversement|réintégr|résili|caduc|exclu",
    "obligation": r"commissaire|convention|doit|doivent|tenu|adress|déclar|dépos|remis|fourn|conserv|présent|transm|établi|registre|indiqu|mention|joint|service|administration|commission|procédure|rehaussement",
    "renvoi": r"arrêté|décret|ministre|délibération|article|mêmes règles|mêmes sanctions|applicables?|s'appliqu|conform|précis|fixé|détermin|disposition",
}
MOTIFS = {name: re.compile(pattern, re.I) for name, pattern in MOTIFS.items()}
DECISIONS = {}


def retenir(classe, nouveau, motif, cles):
    for cle in cles.split():
        if cle in DECISIONS:
            raise ValueError(cle)
        DECISIONS[cle] = (nouveau, classe, motif)


retenir("liste", "DF", "A. Introduction mixte, la liste commence par définir le personnel.",
        "11-8")
retenir("liste", "AS", "A et F. Introduction du calcul du loyer à retenir pour apprécier la condition.",
        "11-19")
retenir("liste", "CD", "A et D. Chapeau des plafonds de loyer ouvrant le régime.",
        "11-49")
retenir("liste", "EF", "A et E. Cas d'exclusion du taux réduit sous le même chapeau malgré les incises.",
        "60-30")
retenir("liste", "EF", "A et E. La liste écarte une règle sur les déficits, sans exonérer d'impôt.",
        "33-193 33-194")
retenir("liste", "EF", "A et E. L'élément complète une dispense de condition.",
        "57-48 57-49 57-50")
retenir("liste", "EF", "A et C. Cas où la reprise de l'avantage est écartée.",
        "46-223 46-224 46-225 57-201 58-65 58-66 69-125")

retenir("exoneration", "EF", "C et E. Maintien de l'avantage par exception à sa reprise.",
        """43-159 44-12 44-70 44-237 44-238 45-0 45-2 45-43 45-114 45-127
        45-148 45-185 45-217 46-37 46-71 46-161 46-180 46-196 57-38 57-205
        58-64 58-74 58-77 63-136 68-222 69-124 69-127 69-130 69-131 69-132 69-136""")
retenir("exoneration", "EF", "E. Dispense d'une condition, d'un engagement ou d'une justification.",
        """05-216 24-124 25-214 45-199 48-25 48-236 57-117 57-138 57-221
        62-237 63-5 68-178 73-194""")
retenir("exoneration", "EF", "E. Désignation d'un représentant ou autre devoir écarté.",
        "40-84 53-129 56-148 60-108")
retenir("exoneration", "EF", "E. Exclusion du taux réduit, la taxe subsiste.",
        "60-1 60-2")
retenir("exoneration", "EF", "D. Extension de la règle de maintien de l'avantage aux apports.",
        "69-128")
retenir("exoneration", "EF", "E. La règle écartée est un avantage ou une dispense.",
        "24-127 59-73 59-74 69-225 69-233 73-175")
retenir("condition", "EF", "E. Inapplication d'une disposition, même si la circonstance comporte un seuil.",
        "25-225 34-108 43-98 45-11 63-223 63-239 64-10 69-6 71-59 71-91 71-106 71-107")
retenir("condition", "EF", "A et E. Exception à la règle de réserve spéciale et ses deux cas.",
        "64-127 64-128 64-129")
retenir("condition", "CD", "D. La phrase pose expressément un préalable pour obtenir l'avantage.",
        "02-17 38-140 53-150 61-19")
retenir("condition", "CD", "D. La déduction dérogatoire dépend expressément du versement dans le temps imparti.",
        "68-66")
retenir("condition", "CD", "D. Le critère est la date limite d'achèvement des travaux éligibles.",
        "63-44 63-65")

retenir("definition", "EF", "J. Présomption que le critère, le seuil ou l'engagement est satisfait.",
        """04-7 17-222 24-158 26-64 36-177 48-29 53-4 53-5 53-7
        53-113 54-45 57-197 67-64 68-113 69-216""")
retenir("definition", "EF", "J. Fiction d'acte accompli, de transmission ou de situation juridique.",
        "13-157 47-205 48-109 58-122 58-161 62-129 64-37 67-217 69-5 69-140 71-46 71-187 B3-27")
retenir("definition", "EF", "J. Fiction négative de réalisation, sans date de fait générateur.",
        "58-114 58-115 58-177")
retenir("definition", "EF", "J. Continuité fiscale, l'opération ne vaut pas cessation d'activité.",
        "68-130 68-131 68-132 68-143 68-144 68-204 68-206")
retenir("definition", "AS", "J et F. Le montant réputé ou l'ordre d'affectation entre dans le calcul.",
        """45-189 48-47 62-54 62-197 64-32 64-39 64-44 64-60 64-181
        64-182 65-20 65-169 65-193 67-122 67-202 69-28""")

retenir("calcul", "AS", "F. Décompte, prorata ou valorisation pour apprécier une condition.",
        "05-168 06-42 19-176 60-104 66-176 67-59 68-202")
retenir("calcul", "AS", "F. Le calcul retient ou écarte des taux existants.",
        "37-105 37-115 37-186 37-194 37-214 37-226")
retenir("calcul", "AS", "F. Rapport ou formule utilisant des paramètres déjà fixés.",
        "35-141 47-44 47-59 52-128 52-142 52-209 53-101 62-46 67-12")
retenir("calcul", "AS", "F. Part du produit à répartir ou calcul d'une compensation.",
        "35-44 35-194")
retenir("calcul", "AS", "F. Quote-part de frais et charges intégrée au résultat.",
        "B3-157")
retenir("delai", "EF", "H. Champ temporel d'une règle, sans échéance d'un acte à accomplir.",
        """23-47 39-61 39-62 39-63 45-144 56-237 61-14 61-15 63-81 63-98
        63-126 63-137 63-205 63-211 64-59 64-110 64-111 64-123 64-124
        65-34 65-39 65-62 65-80 65-81 65-128 65-136 65-144 65-157
        65-180 65-194 65-197 65-211 65-232 66-41 66-155 66-208 66-214
        67-20 67-138 68-79 68-83 68-157 68-185 69-44 69-153 70-12 70-37
        71-51 71-57 71-79""")
retenir("delai", "EF", "H. Fin d'application d'un régime aux situations énumérées.",
        "13-145 13-146 61-16 61-17 61-18")
retenir("delai", "RT", "B et H. Application positive de deux autres articles aux déclarations visées.",
        "13-136 13-138 13-139 13-140 13-141 13-142 13-143 13-144 13-147 13-148 13-149 13-151")
retenir("delai", "DL", "H. La durée de la période est figée, sans délégation.",
        "37-168")
retenir("faculte", "EF", "D. Champ d'une option ou d'une disposition, texte cité en complément.",
        "59-0 25-179 66-113")
retenir("faculte", "PR", "D. Demande à présenter à l'administration ou au comptable public.",
        "06-48 39-233 40-52 41-83 58-130 63-16 68-149 71-18 71-21")

retenir("imposition", "RD", "I. Désignation des personnes solidairement tenues de l'impôt.",
        """40-122 40-202 40-207 40-219 40-220 40-221 40-222 40-223 41-18
        41-56 42-82 42-107 42-108 42-179 42-191""")
retenir("imposition", "FG", "I et J. Date de réalisation de la cession ou du transfert imposable.",
        "58-113 64-46")
retenir("imposition", "FG", "I. Date d'exigibilité de l'impôt ou des droits.",
        "39-219 41-78 B3-63")
retenir("sanction", "SA", "C. Inexécution sanctionnée par le retrait ou la reprise de l'avantage.",
        "39-45 55-52 71-149")

retenir("definition", "AS", "J et F. Définition d'une grandeur servant à l'évaluation ou au calcul.",
        """01-192 02-198 04-209 09-162 10-146 10-188 12-187 13-73 13-74 13-91
        14-155 14-180 14-181 14-210 18-157 20-183 29-210 41-34 41-184 B3-6""")
retenir("calcul", "AS", "A et F. Rapport de neutralisation ou d'ajustement, avec ses deux termes.",
        """32-148 32-149 32-150 32-153 32-154 32-155 32-188 32-189 32-190
        32-191 32-192 32-193""")
retenir("calcul", "AS", "F. Clé de répartition ou pondération des bases et des taux existants.",
        """26-190 26-191 33-58 33-59 33-60 34-94 35-208 35-238 37-72
        37-104 37-106 37-114 37-179 37-181 37-189 37-192""")
retenir("calcul", "AS", "F. Règle d'arrondi d'une grandeur calculée.",
        "36-84 36-102 37-65 47-62 62-11")
retenir("calcul", "AS", "F. Calcul ou ajustement d'un taux effectif ou d'une charge différée.",
        "52-87 52-113 52-127 52-132 52-133 53-63 53-64")
retenir("condition", "CD", "D. L'abattement est subordonné aux règles relatives aux aides de minimis.",
        "37-63 37-64")
retenir("condition", "CD", "D. L'ouverture du droit dépend d'une condition expressément posée.",
        """03-150 19-138 21-110 22-192 32-72 34-196 36-191 43-103 43-224 44-44
        50-21 50-83 57-145 66-35""")
retenir("condition", "CD", "D. L'extension du régime est subordonnée à l'engagement de conservation.",
        "43-171 43-193 45-117 63-21 63-38 63-56 63-74 63-91")
retenir("condition", "EF", "C. Perte du régime par simple franchissement d'un seuil.",
        "59-14")
retenir("calcul", "AS", "F. Méthode d'actualisation et d'arrondi des plafonds.",
        "10-191 21-230 25-46 46-169 62-238 67-123 68-39")
retenir("calcul", "AS", "F. Périmètre du cumul, dénominateur, décompte ou pondération pour vérifier le seuil.",
        "45-192 66-163 48-42 50-86 67-62 67-76 54-42 56-155 72-60")
retenir("calcul", "AS", "F. Affectation ou répartition du produit entre bénéficiaires.",
        """26-207 34-68 34-232 35-24 35-50 35-54 35-84 35-85 35-86 35-87
        35-88 35-92 35-145 35-146 36-38""")
retenir("definition", "EF", "J. Les conditions sont tenues pour satisfaites.", "03-65")
retenir("imposition", "FG", "I. Le moment d'acceptation du paiement fixe celui de la livraison.", "61-189")
retenir("exoneration", "EX", "E. Le prélèvement lui-même est écarté pour les trusts visés.", "71-217")
retenir("obligation", "PR", "G. Refus de conclure la convention par le commissaire et motif de ce refus.",
        "07-192 07-193 07-238")
retenir("calcul", "TX", "F. Paramètre chiffré du barème ou plafond de la base admise.",
        """02-55 02-56 12-120 17-96 18-18 18-21 18-150 19-32 34-126 34-127
        34-128 57-178 58-52 64-126 64-132 65-99 65-117 18-130 18-131 18-134
        18-135 18-151 18-152 19-7 19-13 19-29 19-30 19-31""")
retenir("definition", "DF", "J. Qualification d'une personne, d'une activité ou d'un élément d'actif.",
        "18-199 30-122 43-83 B3-146")
retenir("condition", "CD", "B et D. Publication du décret exigée comme préalable à l'application.",
        "61-117")
retenir("condition", "CD", "D. L'acquisition est soumise à un acompte minimal et à un délai maximal.",
        "65-82")
