# Sources anciennes au 11 décembre 2026

[English](OLD-SOURCES.md) · [Retour au projet](../README.md)

Une **source vivante** (`source_vivante`) est un article dont la version couvre le **11/12/2026** selon l’intervalle publié dans LEGI. Ce constat ne valide ni le renvoi ni sa cible. Il ne permet de tirer aucune conclusion juridique.

Les livrables Série prioritaire et Série complémentaire portent sur 52 articles sources. La relecture en retient 17 et laisse [35 cas en réserve](#réserves). Un article peut figurer dans plusieurs fiches. Ces lignes ne changent ni les statuts ni les effectifs du [catalogue](../catalogue/index.html) daté du 13/12/2026.

## Versions sources vérifiées

Pour chacun des 17 articles, le [CSV du catalogue](../catalogue/defauts.csv) relie l’article à son identifiant. Dans les [données LEGI du 13 décembre](../results/catalogue_legi_20261213.json), la rubrique `sources` donne l’état et les deux bornes de la version. Ces valeurs concordent avec le contrôle du pilotage au 11 décembre.

La [règle de lecture](FRAICHEUR-LEGI.md#périmètre-et-dates) inclut le début et exclut la fin. La valeur `2999-01-01` indique une fin ouverte. L’état `VIGUEUR` signifie « en vigueur » et `ABROGE_DIFF` « abrogation différée ». Pour l’article 1649 quater-0 B bis du CGI, le 11/12/2026 se situe dans l’intervalle même si l’état est `ABROGE_DIFF`.

Les codes AN1 à AN4 désignent les annexes I à IV du Code général des impôts (CGI). LPF désigne le Livre des procédures fiscales et CIBS le Code des impositions sur les biens et services.

| Article source | Identifiant LEGI | État | Début inclus | Fin exclue | Livrable |
| --- | --- | --- | --- | --- | --- |
| CGI 1649 quater-0 B bis | `LEGIARTI000048638140` | `ABROGE_DIFF` | 2025-07-01 | 2029-01-01 | Série prioritaire |
| CGI 217 duodecies | `LEGIARTI000042912650` | `VIGUEUR` | 2022-01-01 | 2999-01-01 | Série prioritaire |
| CGI 302 B | `LEGIARTI000041535200` | affichage LEGI discordant ; chapitre abrogé au 01/01/2022 selon ord. 2021-1843, art. 10 et 40 | 2026-01-01 | — | Série prioritaire |
| AN2 267 quinquies | `LEGIARTI000006295611` | `VIGUEUR` | 2000-03-31 | 2999-01-01 | Série prioritaire |
| AN2 286 Q | `LEGIARTI000033481501` | `VIGUEUR` | 2017-07-01 | 2999-01-01 | Série prioritaire |
| AN2 289 | `LEGIARTI000054363092` | `VIGUEUR` | 2026-07-01 | 2999-01-01 | Série prioritaire |
| AN2 301 J | `LEGIARTI000022151697` | `VIGUEUR` | 2010-05-01 | 2999-01-01 | Série prioritaire |
| AN3 350 quinquies | `LEGIARTI000054364269` | `VIGUEUR` | 2026-07-01 | 2999-01-01 | Série prioritaire |
| AN3 388 | `LEGIARTI000006299706` | `VIGUEUR` | 2006-01-01 | 2999-01-01 | Série prioritaire |
| AN3 46 AG sexies | `LEGIARTI000006298083` | `VIGUEUR` | 1992-07-04 | 2999-01-01 | Série prioritaire |
| AN4 164 FC | `LEGIARTI000050333145` | `VIGUEUR` | 2025-05-01 | 2999-01-01 | Série prioritaire |
| AN4 50-0 K | `LEGIARTI000035423127` | `VIGUEUR` | 2017-08-14 | 2999-01-01 | Série prioritaire |
| AN4 50-0 M | `LEGIARTI000037106129` | `VIGUEUR` | 2018-06-23 | 2999-01-01 | Série prioritaire |
| AN4 50-00 G | `LEGIARTI000051821545` | `VIGUEUR` | 2025-06-30 | 2999-01-01 | Série prioritaire |
| AN4 56 AC | `LEGIARTI000006300610` | `VIGUEUR` | 2006-02-15 | 2999-01-01 | Série prioritaire |
| LPF R*80 B-14 | `LEGIARTI000037561474` | `VIGUEUR` | 2018-11-02 | 2999-01-01 | Série prioritaire |
| AN4 52 | `LEGIARTI000006301406` | `VIGUEUR` | 1979-03-11 | 2999-01-01 | Série complémentaire |

Pour **AN2 267 quinquies**, **AN3 350 quinquies** et **AN4 164 FC**, le tableau donne l’identifiant en vigueur au 11 décembre à la place de celui cité dans la relecture.

## Cinq constats documentaires de contre-vérification documentaire des arbitrages TVA

Le pilotage a vérifié ces cinq lignes. Les numéros reprennent la colonne `ligne_d0003` de contre-vérification documentaire des arbitrages TVA. Les cibles retenues concernent uniquement les passages indiqués. L’état `VIGUEUR_DIFF` signale une entrée en vigueur différée.

| Ligne | Article source | Constat documentaire |
| --- | --- | --- |
| 325 | CGI 268 ter | Maintien sans cible identifiée. |
| 326 | CGI 268 ter | Maintien sans cible identifiée. |
| 664 | CGI 291 IV | Pour les seules relations diplomatiques, les cibles retenues sont CIBS L. 243-9 et L. 243-10, toutes deux en `VIGUEUR_DIFF` au 01/01/2027. |
| 692 | CGI 293 A ter | Pour les I à III et V, hors solidarité du IV, la cible retenue est LPF L. 80 PA, `LEGIARTI000053189189`, en `VIGUEUR_DIFF` au 01/01/2027. |
| 735 | CGI 296 bis | Les cibles retenues sont CIBS L. 213-230 et L. 213-231 pour 1,05 % et L. 213-167 et L. 213-169 pour 1,75 %. |

Les lignes 325 et 326 portent sur la même version de CGI 268 ter, `LEGIARTI000006309436`, en `ABROGE_DIFF` du 01/07/1986 au 01/01/2027 (fin exclue). L’[index du CGI](../results/fraicheur_20261213/lean/CgiLean/S/Cgi/B006.lean) confirme l’identifiant. L’état détaillé, les dates de cette version et les cibles futures proviennent du contrôle du pilotage sur LEGI. La mention « sans cible » laisse ouverte la possibilité d’une reprise ailleurs.

## Réserves

Ces 35 lignes restent à vérifier (`a_verifier`). Les identifiants indiqués ici sont ceux que le pilotage a relevés au 11/12/2026. La correction de six identifiants dans Série complémentaire et l’ajout de celui d’AN1 37 ne lèvent aucune réserve. Cette liste est distincte du filtre « Réserves » du catalogue.

| Article source | Livrable | Verdict | Précision sur la version |
| --- | --- | --- | --- |
| CGI 1668 B | Série prioritaire | `a_verifier` |  |
| CGI 239 quater | Série prioritaire | `a_verifier` |  |
| CGI 312 | Série prioritaire | `a_verifier` |  |
| CGI 575 E | Série prioritaire | `a_verifier` |  |
| AN1 37 | Série prioritaire | `a_verifier` | Identifiant absent de la relecture. `LEGIARTI000051821246` depuis le 01/07/2025. |
| AN2 294 A | Série prioritaire | `a_verifier` |  |
| AN2 371 B | Série prioritaire | `a_verifier` |  |
| AN4 131 A | Série prioritaire | `a_verifier` |  |
| AN4 138 | Série prioritaire | `a_verifier` |  |
| AN4 51 A | Série prioritaire | `a_verifier` |  |
| CGI 123 | Série complémentaire | `a_verifier` |  |
| CGI 148 | Série complémentaire | `a_verifier` | Identifiant corrigé `LEGIARTI000049489669` |
| CGI 1161 | Série complémentaire | `a_verifier` |  |
| CGI 1207 | Série complémentaire | `a_verifier` |  |
| CGI 1238 | Série complémentaire | `a_verifier` |  |
| CGI 1273 | Série complémentaire | `a_verifier` |  |
| CGI 1615 | Série complémentaire | `a_verifier` |  |
| CGI 1167 | Série complémentaire | `a_verifier` |  |
| CGI 150 A bis | Série complémentaire | `a_verifier` |  |
| CGI 1698 C | Série complémentaire | `a_verifier` | Identifiant corrigé `LEGIARTI000051803375` |
| CGI 1791 bis | Série complémentaire | `a_verifier` |  |
| CGI 1847 | Série complémentaire | `a_verifier` | Identifiant corrigé `LEGIARTI000049493915` |
| CGI 1897 | Série complémentaire | `a_verifier` |  |
| CGI 302 D bis | Série complémentaire | `a_verifier` |  |
| CGI 302 F ter | Série complémentaire | `a_verifier` |  |
| CGI 302 G | Série complémentaire | `a_verifier` |  |
| CGI 302 H quater | Série complémentaire | `a_verifier` |  |
| CGI 302 M bis | Série complémentaire | `a_verifier` |  |
| CGI 302 M | Série complémentaire | `a_verifier` | Identifiant corrigé `LEGIARTI000042623631` |
| CGI 302 V bis | Série complémentaire | `a_verifier` |  |
| CGI 321 | Série complémentaire | `a_verifier` |  |
| CGI 332 | Série complémentaire | `a_verifier` |  |
| CGI 441 | Série complémentaire | `a_verifier` | Identifiant corrigé `LEGIARTI000031781361` |
| CGI 455 | Série complémentaire | `a_verifier` |  |
| CGI 524 | Série complémentaire | `a_verifier` | Identifiant corrigé `LEGIARTI000006309990` |
