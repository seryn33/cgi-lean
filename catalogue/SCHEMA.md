# Catalogue des signalements | Catalogue of findings

[Qualifications liées à la loi de finances pour 2025](../docs/QUALIFICATION-LOI-FINANCES-2025.md) · [English](../docs/QUALIFICATION-FINANCE-LAW-2025.md)

## Lecture en français

[Ouvrir les fiches](index.html) · [CSV](defauts.csv) · [JSON](defauts.json) · [Schéma JSON](defauts.schema.json)

Les 273 lignes couvrent les confirmations du 8 novembre 2026 à 14 h ou du 13 décembre 2026 à 21 h 27 min 49 s. La date de constat est celle du dernier état où le signal est confirmé. Les rejets et les cas incertains du registre initial, dont REF-01-0193, en sont exclus.

Le champ `position` repère le début du passage. Sur les 261 fiches qui l’indiquent, 45 partagent le même code, le même article source et la même position avec une autre fiche. Ainsi, dans `R*80 B-14` du LPF, les fiches `REF-01-0208` à `REF-01-0215` commencent toutes à la position 750. Le champ `id` distingue les occurrences et `cible` précise le membre de la liste.

La [relecture des cibles](../results/relecture_cibles_divergentes.json) distingue les résultats du registre et les conclusions du catalogue. Après les relectures complémentaires de 1640 B et de 1840 G ter consignées dans [le générateur](../tools/catalogue.py), quatre des 265 confirmations de décembre sont écartées et huit visent le CGI au lieu de l’annexe source. Ces huit fiches passent de REF à HIE. L’identifiant historique reste stable. Lire la colonne `classe` pour la famille actuelle. Les preuves individuelles du catalogue suivent les cibles relues. Les preuves groupées des registres historique et daté conservent les cibles extraites à l’origine dans `CgiLean/F/Proved*.lean` et `results/fraicheur_20261213/lean/CgiLean/F/Proved*.lean`. Pour vérifier une fiche relue, utiliser `CgiLean/Catalogue.lean`.

Les textes proviennent de la base LEGI de la DILA, sous Licence Ouverte 2.0. Ces constats automatiques font l’objet de preuves structurelles. Ils ne constituent pas un avis juridique.

### Comment lire les statuts

| Valeur | Nombre | Interprétation au 13 décembre 2026 |
| --- | ---: | --- |
| `actif` | 208 | Le constat subsiste sans borne future explicite retenue. |
| `vigueur_differee` | 53 | Le constat subsiste. LEGI fixe une fin de version source dans 42 cas ou un début futur de version cible dans 11 autres cas. |
| `corrige_depuis` | 8 | Le constat du 8 novembre a disparu le 23 novembre. Le décret n° 2026-1073 a modifié la source de deux renvois et abrogé celle de six renvois. |
| `ecarte` | 4 | La dérogation de 1640 B vise 1609 bis, en vigueur en 2010. Le II de 1840 G ter vise 1594 I bis, en vigueur. La note de 164 FC vise un article en vigueur de l’arrêté du 14 juin 1982. Dans 199 undecies B, le nombre 66 désigne un pourcentage. |

Les 261 constats retenus au 13 décembre regroupent les 208 actifs et les 53 à vigueur différée.

La `classe` REF désigne la famille des renvois. Le `statut` de chaque fiche indique la conclusion de la relecture. Pour isoler les deux fiches sous réserve, filtrez sur `reserve = true` ou choisissez « Avec réserve » dans le filtre « Réserves ». Leur statut reste inchangé. Les fiches `REF-01-0024`, `REF-01-0059`, `REF-01-0064` et `REF-01-0164` restent classées REF bien qu’elles soient écartées. Le texte visé par `REF-01-0165` (actif) reste incertain. La version citée pour `REF-01-0060` (vigueur différée) reste introuvable.

Pour `REF-01-0024`, le II, 1, a) de l’article 1640 B du CGI conserve une dérogation « au titre de l'année 2010 » dans sa version en vigueur depuis le 05/05/2017 (`LEGIARTI000034596360`). Le lien cible ouvre la version de l’article 1609 bis qui couvrait toute l’année 2010 (`LEGIARTI000006312331`, état `ABROGE`, du 31/03/2000 au 01/01/2011 exclu). L’[article 108, XIX, C, 1 de la loi de finances pour 2011](https://www.legifrance.gouv.fr/jorf/article_jo/JORFARTI000023315177) abroge cet article à compter des impositions de 2011. L’exclusion repose sur la lecture temporelle du passage, sans lien LEGI explicite.

Pour `REF-01-0059`, le registre et le fichier de relecture initial conservent le numéro extrait « 1594 ». Après vérification dans LEGI, le catalogue écarte ce signal, conserve l’extrait et sa position et retient comme cible l’article 1594 I bis du CGI (`LEGIARTI000030783679`, état `VIGUEUR`, depuis le 06/06/2015, fin non renseignée). La formule « au I bis de l'article 1594 » et l’engagement d’affectation pendant huit ans fondent cette lecture. Aucun lien LEGI explicite ne relie ces deux articles. La fiche documente les vérifications complémentaires. Régénérer le catalogue reproduit cette décision à partir des données consignées dans le générateur.

La date de début est incluse et la fin est exclue. Une fin au 1er janvier 2999 indique une borne ouverte, affichée vide. La borne atypique du 22 février 2222 est conservée telle quelle pour 29 lignes. Une date future ne garantit aucune correction.

`etat_source` décrit la version dans le XML du dernier lot. Le champ `statut` décrit le signalement. Les états rencontrés sont `VIGUEUR` (en vigueur), `ABROGE_DIFF` (abrogation différée), `ABROGE` (abrogée) et `MODIFIE` (modifiée). Si l’abrogation prend effet après le constat, la version peut encore couvrir ce jour. Même pour `ABROGE` ou `MODIFIE`, [le filtre](../docs/FRAICHEUR-LEGI.md) retient la version si elle a commencé et si sa fin explicite est postérieure au constat.

### Que montre le lien « Version cible » ?

Pour les renvois retenus, ce lien ouvre une version antérieure de l’article cible, souvent abrogée ou périmée. L’URL contient l’identifiant de la version, sans date. La présence du lien ne signifie donc pas que l’article était en vigueur au jour du constat.

Trois renvois retenus ont un champ `url_cible` vide. Pour `REF-01-0060`, la DILA cite une version dont le fichier XML reste introuvable dans le lot LEGI. Pour `REF-01-0061` (article 1898 du CGI) et `REF-01-0148` (article 334 G quater de l’annexe III), le contrôle n’a retrouvé dans le lot aucune version portant ce numéro dans le code indiqué.

### Vérifier une fiche

1. Saisir un identifiant dans « Recherche plein texte » et ouvrir la fiche. La recherche porte aussi sur les fragments de mots. Pour un compte exact, vider la recherche et utiliser les filtres. Pour consulter Légifrance, suivre le lien source daté et retrouver les mots de l’extrait dans le corps ou la note. Les liens externes nécessitent une connexion à l’ouverture.
2. Comparer le numéro et le code cible. Pour les signaux écartés `REF-01-0059` et `REF-01-0164`, le lien ouvre respectivement l’article du CGI ou celui de l’arrêté en vigueur au constat. Pour LOG, le lien mène à la borne de départ. Pour TMP, la cible est une date.
3. Depuis la racine du dépôt, lancer `lake build`. Ouvrir le fichier indiqué et rechercher le nom du théorème après le dernier point. Pour l’interroger dans Lean, créer un fichier contenant les deux lignes suivantes et exécuter `lake env lean verification.lean` si le fichier se nomme `verification.lean`.

```lean
import CgiLean
#print axioms CgiLean.Catalogue.hie_01_7955717ce0c40438
```

La réponse attendue pour cet exemple est `'CgiLean.Catalogue.hie_01_7955717ce0c40438' depends on axioms: [propext, Classical.choice, Quot.sound]`.

Lean vérifie la présence de la source dans l’index daté et l’appartenance du jour à son intervalle. La preuve s’arrête là pour `REF-01-0064` et `REF-01-0164`. Pour `REF-01-0024`, Lean vérifie aussi que le 1er janvier et le 31 décembre 2010 appartiennent à l’intervalle fourni pour la cible. Pour `REF-01-0059`, Lean vérifie aussi que le 21 février 2026 (début de version source) et le 13 décembre 2026 appartiennent à l’intervalle fourni pour la cible. Dans les deux cas, la provenance de l’intervalle et l’interprétation du renvoi restent hors de la preuve. Pour les autres REF et HIE, il vérifie l’absence de la désignation cible normalisée, y compris sans tirets. TMP compare l’échéance extraite au jour du constat. LOG vérifie l’ordre décroissant des lettres, la présence de la borne de départ et l’absence de la borne d’arrivée. La lecture XML, l’attribution d’un code à un renvoi, le sens du texte et la qualification juridique restent hors de ces preuves.

## Reading the catalogue in English

The 273 records cover findings confirmed on 8 November 2026 at 14:00:00 or 13 December 2026 at 21:27:49. The observation date is the latest snapshot confirming the finding. Cases marked uncertain or rejected in the original register were omitted. The four records excluded during the later review remain visible.

The `position` field marks the start of the passage. Of the 261 records with a position, 45 share their source code, article and position with another record. For example, records `REF-01-0208` to `REF-01-0215` all start at position 750 in LPF article `R*80 B-14`. The `id` distinguishes occurrences and `cible` identifies the item in the list.

Following the [initial target review](../results/relecture_cibles_divergentes.json) and the additional checks of articles 1640 B and 1840 G ter recorded in the [catalogue generator](../tools/catalogue.py), the catalogue excludes four of the 265 December findings and reassigns eight targets from the source annex to the CGI. The eight reassigned records retain their REF identifiers. Their current class is HIE. The catalogue theorems use the reviewed targets. The grouped proofs in `CgiLean/F/Proved*.lean` and `results/fraicheur_20261213/lean/CgiLean/F/Proved*.lean` preserve the targets extracted for the historical and dated registers. Use `CgiLean/Catalogue.lean` for the reviewed records.

The DILA LEGI database provides the source texts under Licence Ouverte 2.0. These automated findings have structural proofs. They do not constitute legal advice.

| Status | Count | Meaning on 13 December 2026 |
| --- | ---: | --- |
| `actif` | 208 | The finding remains, with no explicit future boundary selected. |
| `vigueur_differee` | 53 | The finding remains. LEGI records a future source end date in 42 cases or a future target start date in 11 others. |
| `corrige_depuis` | 8 | Decree 2026-1073 removed the finding on 23 November by amending the source of two references and repealing the source of six. |
| `ecarte` | 4 | The exception in article 1640 B refers to article 1609 bis, in force in 2010. Article 1840 G ter II refers to article 1594 I bis, in force. The note to article 164 FC refers to an article of the order of 14 June 1982 that was in force on the observation date. In article 199 undecies B, 66 is a percentage. |

The 261 retained findings include 208 active cases and 53 with a future date.

The REF class (`classe`) groups references. Check `statut` for the outcome. Filter on `reserve = true` or select “With caveat” under “Caveats” to find both records with a caveat. They retain their respective statuses. The excluded records `REF-01-0024`, `REF-01-0059`, `REF-01-0064` and `REF-01-0164` remain in REF. The text cited in `REF-01-0165` (active) is uncertain. The version cited in `REF-01-0060` (future date) remains missing.

For `REF-01-0024`, CGI article 1640 B, II, 1, a) retains an exception for the year 2010 in the version in force since 5 May 2017 (`LEGIARTI000034596360`). The target link opens the version of article 1609 bis that covered all of 2010 (`LEGIARTI000006312331`, `ABROGE`, from 31 March 2000 to 1 January 2011 exclusive). [Article 108, XIX, C, 1 of the 2011 Finance Act](https://www.legifrance.gouv.fr/jorf/article_jo/JORFARTI000023315177) repealed the article with effect from the 2011 tax year. The exclusion rests on the timing specified in the text, without an explicit LEGI link.

For `REF-01-0059`, the register and the initial review file retain the extracted number “1594”. Following a check in LEGI, the catalogue excludes the finding, preserves the quotation and position, and identifies CGI article 1594 I bis as the target (`LEGIARTI000030783679`, `VIGUEUR`, since 6 June 2015, no end date recorded). The numbering and the eight-year commitment support this reading. LEGI has no explicit link between the two articles. The record documents the additional checks. Regeneration reproduces this decision using the information recorded in the generator.

Intervals include their start and exclude their end. An end date of 1 January 2999 denotes an open interval and is left blank. The unusual date 22 February 2222 is retained as recorded for 29 rows. A future date does not guarantee a correction.

`etat_source` describes the source version in the latest XML snapshot. The `statut` field describes the finding. The recorded states are `VIGUEUR` (in force), `ABROGE_DIFF` (deferred repeal), `ABROGE` (repealed) and `MODIFIE` (amended). A version can still cover the observation date if repeal takes effect later. Even for `ABROGE` or `MODIFIE`, [the filter](../docs/FRAICHEUR-LEGI.md) retains a version that had started by the observation date and has an explicit end date after it.

### What does “Version cible” open?

For retained references, the link opens an earlier version of the target article, often repealed or expired. The URL contains a version identifier without a date. The link does not establish that the article was in force on the observation date.

Three retained references have an empty `url_cible` field. For `REF-01-0060`, the XML file for the version cited by DILA could not be found in the LEGI data. For `REF-01-0061` (CGI article 1898) and `REF-01-0148` (Annex III article 334 G quater), the search found no version with that number in the specified code in the LEGI data.

### Checking a record

Enter an identifier in “Full-text search” and open the record offline. The search also matches parts of words. For an exact count, clear the search and use the filters. When connected, follow the dated source link and locate the excerpt in the text or a note. Check the target code and number together. For the excluded records `REF-01-0059` and `REF-01-0164`, the links open the articles of the CGI and the order respectively, both in force on the observation date. LOG links to the starting endpoint. TMP uses a date as its target.

Run `lake build` from the repository root and look up the declaration in the indicated file. The Lean example above checks one name with `lake env lean verification.lean`. Each proof checks source membership and the observation date against the version interval. The proofs for `REF-01-0064` and `REF-01-0164` stop here. For `REF-01-0024`, Lean also checks that 1 January and 31 December 2010 fall within the supplied target interval. For `REF-01-0059`, Lean also checks that 21 February 2026 (the start of the source version) and 13 December 2026 fall within the supplied target interval. In both cases the origin of the interval and the interpretation of the reference remain outside this check. Other REF and HIE proofs check that the target is missing, including after removing hyphens. TMP compares the extracted deadline with the observation date. LOG checks descending letters, a present starting endpoint and a missing ending endpoint. XML extraction, reference interpretation, legal meaning and legal assessment remain outside the proof.

## Champs | Fields

Le JSON est un tableau ordonné par identifiant. Les 39 clés sont obligatoires. `reserve` est un booléen (`true` ou `false` dans les deux formats). Les autres valeurs sont des chaînes ou, sans objet, `null`. Les fichiers utilisent UTF-8 et des fins de ligne LF. Le CSV reprend les mêmes lignes et champs, avec en-tête, séparateur virgule, guillemets doubles et cellule vide pour `null`. Les jours suivent le format `AAAA-MM-JJ`. L’horodatage de livraison reprend le nom de l’archive sans supposer de fuseau.

The JSON array is sorted by identifier. All 39 keys are required. `reserve` is a boolean (`true` or `false` in both formats). Other values are strings or `null` when inapplicable. Files use UTF-8 and LF. The CSV has the same rows and fields, a header, comma separators, double quotes and empty cells for `null`. Dates use `YYYY-MM-DD`. The delivery timestamp follows the archive name without inferring a time zone.

| Champ | Français | English |
| --- | --- | --- |
| `id` | Identifiant stable du dépôt, conservé sans renumérotation | Stable repository identifier, preserved verbatim |
| `code` | Code de la source | Source code |
| `article_source` | Désignation de l’article au constat | Article designation at observation |
| `version_source` | Identifiant LEGIARTI de la rédaction citée | LEGIARTI identifier of the quoted version |
| `url_source` | Légifrance, version et jour du constat | Légifrance link with version and observation date |
| `etat_source` | État XML de cette version au dernier incrément | XML state of this version at the latest delivery |
| `debut_source`, `fin_source` | Bornes de la version, fin ouverte laissée vide | Version interval, open end left blank |
| `code_cible` | Code ou identifiant de l’arrêté, vide pour TMP et le taux | Code or order identifier, blank for deadlines and the percentage |
| `cible` | Numéro, plage LOG ou échéance TMP, vide pour le taux | Designation, LOG range or TMP deadline, blank for the percentage |
| `version_cible`, `url_cible` | Version repérée et lien direct, si disponibles | Identified target version and direct link if available |
| `url_cgi_associe` | Ancien champ conservé vide, voir `url_cible` | Legacy field left blank, see `url_cible` |
| `classe` | Famille du constat | Finding family |
| `classe_fr`, `classe_en` | Libellés propres à la fiche, en français et en anglais | Record-specific labels in French and English |
| `description` | Phrase produite à partir des champs | Sentence generated from the fields |
| `extrait` | Citation intégrale du signal, au plus 300 caractères du texte extrait des XML de LEGI | Exact detected span, up to 300 characters from the LEGI XML text |
| `position` | Début de l’extrait dans le corps normalisé par `legi.corps_xml`, en caractères depuis zéro, pour les 261 renvois du registre de décembre | Zero-based character offset of the excerpt in the body normalized by `legi.corps_xml`, for the 261 December references |
| `theoreme`, `fichier_lean` | Nom qualifié et chemin depuis la racine du dépôt | Fully qualified name and file path from the repository root |
| `portee_preuve` | Propriété vérifiée sur les données | Property checked on the data |
| `date_constat`, `statut` | Jour observé et statut défini ci-dessus | Observation day and status defined above |
| `reserve` | `true` uniquement pour `REF-01-0060` et `REF-01-0165`, `false` ailleurs | `true` only for `REF-01-0060` and `REF-01-0165`, `false` otherwise |
| `reserve_motif`, `reserve_motif_en` | Motif court en français et en anglais, `null` sans réserve | Short reason in French and English, `null` if there is no caveat |
| `fraicheur` | Horodatage du dernier incrément, même pour les corrections | Latest delivery timestamp, including for corrected cases |
| `objet_futur` | `source` ou `cible` de la version à venir, `null` si seule la fin de version est connue | `source` or `cible` (target) of the upcoming version, `null` if only the end date is known |
| `debut_futur`, `version_future`, `url_future` | Prochain début explicite, identifiant et lien daté | Nearest explicit future start, identifier and dated link |
| `date_effet_correction` | Jour de prise d’effet du changement | Effective date of the change |
| `version_correction` | Remplaçante ou, en cas d’abrogation, version clôturée | Replacement or, on repeal, closed version |
| `url_correction` | Lien daté vers la remplaçante uniquement | Dated link to a replacement only |
| `acte_correcteur`, `id_acte`, `article_acte`, `url_acte` | Libellé de l’acte, identifiant JORFTEXT, article LEGIARTI et lien au Journal officiel | Instrument label, JORFTEXT identifier, LEGIARTI provision and official gazette link |

**Filtrer les dates futures.** Utilisez `statut = vigueur_differee` pour retrouver les 53 fiches. Seules 22 ont un `debut_futur` renseigné. Pour les 31 autres, la date vient de `fin_source`. Par exemple, pour `REF-01-0057`, `fin_source` vaut `2027-01-01` et les champs `objet_futur` et `debut_futur` valent `null`.

**Filtering by future date.** Use `statut = vigueur_differee` to find all 53 records. Only 22 have a value for `debut_futur`. The other 31 get their future date from `fin_source`. For example, `REF-01-0057` has `fin_source` set to `2027-01-01` and both `objet_futur` and `debut_futur` set to `null`.

| Code ou classe | Français | English |
| --- | --- | --- |
| `cgi` | Code général des impôts | General Tax Code |
| `an1`, `an2`, `an3`, `an4` | Annexes I à IV du CGI | Annexes I to IV of the CGI |
| `JORFTEXT000000864438` | Arrêté du 14 juin 1982 | Order of 14 June 1982 |
| `lpf` | Livre des procédures fiscales | Tax Procedures Code |
| `REF` | Renvoi. Voir le `statut` de la fiche. | Reference. See the record’s `statut` for the outcome. |
| `HIE` | Renvoi d’une annexe au CGI sans cible en vigueur | Reference from an annex to the CGI with no target in force on the observation date |
| `TMP` | Échéance passée | Past deadline |
| `LOG` | Plage d’articles inversée | Reversed article range |

## Reproduction | Reproduction

Depuis la racine, les commandes ci-dessous utilisent les sorties versionnées. Les tests emploient `jsonschema` avec le dialecte 2020-12. La page embarque les données, le CSS et le JavaScript. Le CSV de vérification est séparé et ne change pas lors de la génération courante.

Run these commands from the repository root using the tracked outputs. Tests use `jsonschema` with the 2020-12 dialect. The page embeds data, CSS and JavaScript. Routine generation leaves the separate verification worksheet unchanged.

```sh
python3 -B tools/catalogue.py
python3 -B -m unittest discover -s tests -p test_catalogue.py
lake build
```

Le [diff](../results/diff_fraicheur_20261213.json) détermine le périmètre. Le [bilan daté](../results/fraicheur_20261213/) fournit les confirmations, les contrôles XML, les changements et les index. Le [complément LEGI](../results/catalogue_legi_20261213.json) conserve les intervalles et les versions futures déjà connues dans la globale. Les index Lean du dépôt sont ajustés aux clés du bilan daté. Pour novembre, les changements du bilan sont inversés. Le script `tools/legi.py` normalise les espaces et les séparations de blocs du XML. Le catalogue ne réécrit pas les citations.

The linked diff defines coverage. The dated outputs supply confirmations, XML checks, changes and indexes. The LEGI supplement records intervals and future versions already present in the base archive. Lean uses the repository indexes adjusted to the dated keys. Reversing the recorded changes restores November membership. The script `tools/legi.py` normalizes XML whitespace and block boundaries. The catalogue preserves the resulting quotations.

Les deux scripts isolés supposent que le fichier `increments/liste.txt` est déjà présent. Le [rejeu complet](../docs/FRAICHEUR-LEGI.md) le prépare dans un dossier temporaire. Pour recalculer le complément et la relecture à partir des archives locales, remplacer `DOSSIER_LEGI` par le dossier de la globale et des incréments. Les 40 empreintes sont vérifiées. The standalone scripts require `increments/liste.txt`. The [full rebuild](../docs/FRAICHEUR-LEGI.md) creates a temporary list. To rebuild the supplement and target review from local archives, replace `DOSSIER_LEGI` with the directory holding the base archive and increments. All 40 checksums are verified.

```sh
python3 -B tools/catalogue_legi.py --legi DOSSIER_LEGI
python3 -B tools/catalogue_cibles.py --legi DOSSIER_LEGI
```


## Annotations documentaires | Documentary annotations

Une piste de concordance ne suffit pas à modifier une réserve. Le catalogue distingue le renvoi imprimé, la clause de substitution et la preuve d’une reprise du passage précis. A possible correspondence does not change a caveat: the printed reference, the substitution clause and evidence of the exact successor provision are separate.

Le catalogue expose les champs suivants :
- `acte_abrogation_cible`: objet ou null, composé de `nature`, `numero`, `article`, `url`, `date_effet` (null si non établie) et `preuve`. La date annoncée par l’acte et la fin affichée d’une version ne sont pas interchangeables.
- `substitution_legale`: objet ou null : `acte`, `article`, `url`, `champ`, `date_effet_generale`, `niveau`, `cible_reprise` (objet ou null avec code, article, subdivision, URL, date et preuve si vérifiés). Dans cette édition, le seul niveau non nul est `clause_reperee_cible_a_verifier` et `cible_reprise` reste null. Un champ nul ne signifie jamais qu’il n’existe pas de reprise.
- `url_cible` garde l’identifiant historique et indique à quelle date la version a été consultée si le lien est daté. `url_future` désigne séparément la version à venir. Un lien daté non relu est un candidat, pas une preuve.
- `classe` désigne la famille du signal, pas une conclusion juridique. `classe_fr` et `classe_en` peuvent préciser « référence affichée, clause repérée » sans changer l’identifiant du signal. `reserve` est indépendant de `statut`, et `reserve_motif` précise la preuve manquante. `fiche_liee` rapproche des occurrences sans fusion de compteurs.
- Sérialiser les deux objets en JSON compact UTF-8 dans les cellules CSV, et en objets JSON natifs dans le JSON du catalogue. Le contrôle de cohérence compare les objets après désérialisation ; l’absence d’un champ n’est pas assimilée à la chaîne de caractères « null ».

In this release, the two documentary fields are native JSON objects or null, and compact JSON cells or empty cells in CSV. `fiche_liee` is an optional related record. A substitution clause is not evidence of an exact successor. Historical and future target links remain separate.
