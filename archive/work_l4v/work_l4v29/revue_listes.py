"""Relecture des listes et tableaux, guide v6 A (14/12/2026).

Sur les lots 01 à 75 et blind3_ref, la fonction piste délimite les lignes
à comparer. Le chapeau proposé par contexte_v28 peut se tromper. Pour isoler
les anomalies, grouper les lignes par article et chapeau, comparer les codes
des frères et, s'il est typé, celui du chapeau. Contrôler aussi les chapeaux
indiquant des critères, mentions, dispenses, exclusions, retraits, redevables,
définitions ou tarifs, même si les frères sont uniformes. Examiner les lignes
de tableau après « | » et les reprises de liste sans chapeau détecté.

Les décisions ci-dessous résultent de l'examen du texte et du contexte.
Une phrase autonome, la précision d'un calcul, un changement de subdivision ou
une sous-liste de conditions peuvent interrompre l'héritage. Exemple de refus
de propagation dans une même série : 70-93 plafonne un cumul, alors que 70-94
énumère un autre avantage exonéré. Les modalités fixées par décret après les
listes d'exclusion restent RV. Aucun code n'est propagé à un cas non relu.
"""

import re


def piste(k, c, s, a, ch, b, p, u, d):
    """Filtre de repérage, sans décision de type."""
    return bool(ch or s.rstrip().endswith(":") or
                (u and p[u - 1].strip() == "|") or
                (re.match(r"^(?:\d+°|[a-z](?: bis| ter)?[.)]|[–-])", p[u].strip())
                 and any(x.rstrip().endswith(":") for x in p[:u])))


DECISIONS = {}


def retenir(article, ancien, nouveau, cles, raison):
    for cle in cles.split():
        if cle in DECISIONS:
            raise ValueError(f"Décision de liste dupliquée pour {cle}")
        DECISIONS[cle] = (article, ancien, nouveau, raison)


# Contenu attesté ou déclaré, autorité destinataire, compétence.
retenir("294 bis", "CD", "OB", "05-187 05-188",
        "A/G. L’attestation de la société doit certifier la fonction exercée et la restriction statutaire.")
retenir("317 B", "CD", "OB", "06-117",
        "A/G. Le 1° précise la mention à porter dans l’acte, comme le 2°. La subordination porte sur la formalité.")
retenir("350 quater", "NR", "PR", "14-59",
        "A/G. Le 5° complète l’attribution de compétences aux douanes, dont le verbe est dans le chapeau du I.")
retenir("46 quater-0 ZZF", "DF", "PR", "19-77 19-78",
        "A/G. Les États ou territoires sont désignés comme destinataires d’informations déjà déclarées.")
retenir("46 quater-0 ZZF", "EF", "PR", "19-79",
        "A/G. La dérogation précise quelles informations déclarées sont adressées au destinataire du 3°.")
retenir("170 bis", "RD", "OB", "41-36",
        "A/G. L’assujettissement porte sur la déclaration de revenus. La liste désigne qui doit déclarer.")
retenir("170 bis", "CD", "OB", "41-37",
        "A/G. Le 4° désigne des personnes astreintes à déclarer, même lorsque le revenu est faible.")

# Définitions et conditions. Le critère de la sous-liste l'emporte sur le
# chapeau supérieur, même quand son contenu décrit un devoir ou un pacte.
retenir("49 quater", "EF", "DF", "20-50 20-51 20-52 20-53 20-54 20-55 20-56",
        "A/J. Sous « s’entendent », les I et II énumèrent les impositions visées par la révision selon la période.")
retenir("1693 ter", "OB", "CD", "41-11",
        "A/D. Le dépôt des déclarations figure parmi les conditions cumulatives d’accès du groupe à l’option.")
retenir("975", "EF", "CD", "71-125",
        "A/D. La participation au pacte est l’un des trois critères de dispense du seuil de détention.")
retenir("223 WJ", "CD", "RD", "52-229",
        "A/I. Le 1° complète la désignation des entités redevables de l’impôt complémentaire selon leur société mère.")
retenir("302 bis XA", "EF", "FG", "B3-130",
        "A/I. Le 2° précise les denrées dont l’importation déclenche la perception de la redevance.")
retenir("662", "FG", "EF", "67-231 67-232",
        "A/I. Les actes passibles des droits d’enregistrement délimitent le champ, sans fixer de date d’exigibilité.")
retenir("298 bis", "CD", "EF", "61-92",
        "A/I. Le 5° complète l’énumération des exploitants soumis de plein droit au régime simplifié.")

# Une condition écartée, ou un avantage rendu inapplicable.
for article, cle in (("371 L", "B3-142"), ("371 W", "07-143")):
    retenir(article, "CD", "EF", cle,
            "A/E. Le c) dispense de la condition d’adhésion lors d’un retrait ou non-renouvellement d’agrément.")
retenir("315 ter A", "CD", "EF", "12-92 12-93",
        "A/E. Le 2° et sa sous-liste de constructions écartent l’exigence de respect des critères de sécurité.")
retenir("238 bis-0 I ter", "CD", "EF", "55-71 55-72",
        "A/E. Les 1° et 3° écartent la rectification pour les cas énumérés, sans créer de dispense d’impôt.")
retenir("293 BA", "CD", "EF", "61-29 61-30",
        "A/E. Le chapeau écarte la franchise de TVA. Les deux cas appliquent cette exclusion.")
for article, cles in (("44 octies B", "66-193 66-196 66-198"),
                      ("44 quindecies", "66-232 66-233"), ("44 quindecies A", "67-22 67-24")):
    retenir(article, "CD", "EF", cles,
            "A/E. La liste écarte l’exonération en cas de reprise ou de restructuration. Les définitions incidentes restent DF.")

# Exclusion du régime décidée par l'administration. Les articles F, G et H
# comportent des listes parallèles, avec les mêmes motifs de retrait.
for article, cles in (("298 sexdecies G", "61-167 61-168 61-169"),
                      ("298 sexdecies H", "61-191 61-192 61-193 61-194 61-195 61-196")):
    retenir(article, "PR", "SA", cles,
            "A/C. Motif d’exclusion administrative du régime pour manquement ou disparition d’une condition requise.")

# Exonérations par énumération, même forfaitaires ou plafonnées.
retenir("50 duodecies", "CD", "EX", "B3-140",
        "A/E. La ligne 90-28 désigne des compteurs dont l’importation est admise en franchise de TVA.")
retenir("1727", "SA", "EX", "B3-194",
        "A/E. Le 1 du II écarte l’intérêt de retard lorsque le contribuable indique expressément ses motifs.")
retenir("795", "EF", "EX", "69-230",
        "A/E. Le 1° énumère des dons et legs exonérés de droits de mutation à titre gratuit.")
retenir("81", "AS", "EX", "70-84",
        "A/E. Le 8° affranchit une fraction des indemnités et certaines prestations. Le pourcentage borne l’exonération.")
retenir("81", "TX", "EX", "70-86 70-87 70-91 70-94",
        "A/E. Le plafond accessoire ne change pas la fonction de l’élément sous « Sont affranchis de l’impôt ».")
retenir("81", "EF", "EX", "70-90",
        "A/E. Le 18° ter complète la liste des sommes affranchies de l’impôt.")
retenir("990 J", "EF", "EX", "71-218 71-219",
        "A/E. Le prélèvement lui-même n’est pas dû sur les actifs énumérés.")

# Évaluation, calcul, répartition ou barème.
retenir("50 undecies", "CD", "AS", "08-195 08-196 08-197 08-198",
        "A/F. Les corrections du numérateur et leurs sous-cas déterminent la valeur des titres à intégrer ou déduire.")
retenir("2 terdecies H", "CD", "AS", "11-84",
        "A/F. La méthode estime le loyer de marché de référence en retranchant des charges forfaitaires.")
retenir("1467", "EX", "AS", "29-196",
        "A/E. L’élément retranche les biens de la base de cotisation foncière, sans exonérer du prélèvement.")
retenir("1519", "PR", "AS", "32-211 32-212 32-213 32-214",
        "A/F. Les deux listes répartissent le produit de la redevance minière entre collectivités.")
retenir("1519 C", "PR", "AS", "33-8 33-9",
        "A/F. Les fractions de 10 % et 5 % sont des affectations du produit de la taxe.")
retenir("1635 quater J", "EF", "TX", "37-68",
        "A/F. Le 2° fixe la valeur forfaitaire par emplacement d’habitation légère dans le barème.")
retenir("1635 quater J", "PR", "TX", "37-69",
        "A/F. Le 4° fixe la valeur forfaitaire par éolienne dans le barème.")
retenir("168", "TX", "AS", "B3-191",
        "A/F. Le tableau évalue la base forfaitaire à cinq fois la valeur locative cadastrale, comme pour les résidences secondaires.")
retenir("168", "TX", "AS", "40-158",
        "A/F. Le quintuple pondère la valeur du bateau à retenir dans la base forfaitaire de revenu.")
retenir("224", "TX", "AS", "53-165",
        "A/F. Le 1° détermine le terme de la différence en appliquant 20 % au revenu défini au II.")
retenir("298", "EX", "AS", "61-81",
        "A/F. Le d) énumère des carburants dont la TVA reste non déductible. Il ne dispense pas de TVA.")


def proposer(k, c, s, a, ch, b, p, u, d):
    """Restituer une décision relue, avec contrôle du lot, du rang et de l'article."""
    if k not in DECISIONS:
        return None
    article, ancien, nouveau, raison = DECISIONS[k]
    if a != article or str(d["n"]) != k.split("-")[1] or c not in (ancien, nouveau):
        raise ValueError(f"Source différente pour {k} ({article}, {ancien})")
    if c == ancien:
        return nouveau, "liste", raison
    return None
