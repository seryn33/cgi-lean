# Lire une fiche de CGI Lean

[Retour au guide](DEMARRAGE.md) · [Champs et statuts](../catalogue/SCHEMA.md) · [English](GETTING-STARTED.md)

- **LEGI** regroupe les textes et leurs versions diffusés par la Direction de l’information légale et administrative (DILA).
- **Version** désigne la rédaction d’un article pour une période donnée, identifiée dans LEGI par un numéro commençant par `LEGIARTI`.
- L’**état XML** décrit une version dans LEGI. `VIGUEUR` signifie « en vigueur », `VIGUEUR_DIFF` « entrée en vigueur différée » et `ABROGE_DIFF` « abrogation différée ». Une version dont l’abrogation prendra effet plus tard couvre encore le jour du constat si ce jour se situe entre son début inclus et sa fin exclue. Même avec `ABROGE` (abrogée) ou `MODIFIE` (modifiée), [le filtre](FRAICHEUR-LEGI.md) retient la version si elle a déjà commencé et si sa fin est explicite et future.
  - Dans l’historique d’une cible, `DISJOINT` indique que la disposition a été retirée du texte où elle figurait. Le bilan conserve la trace de cette version et sa date de fin. L’index des articles en vigueur l’exclut.
- **Renvoi** désigne le passage d’un article (la source) qui cite une autre disposition (la cible).
- **Index** désigne la liste des articles que le programme retient dans un code à une date donnée.
- **Constat confirmé** signifie que le signal a passé les contrôles automatiques du bilan daté. La relecture peut encore l’écarter.
- **Constat retenu** désigne un constat actif ou à vigueur différée après relecture des cibles.
- Une **réserve** signale une incertitude sur le texte visé ou la version citée. Les deux fiches où `reserve = true` restent retenues. Les champs `reserve_motif` et `reserve_motif_en` en donnent la raison en français et en anglais.
- **Actif** signifie que le constat subsiste à la date du bilan sans date future retenue pour la source ou la cible.
- **Date future** (`vigueur_differee`) signifie que le constat subsiste et que LEGI indique une fin de version source ou un début de version cible à venir, sans garantie de correction. Filtrez sur `statut = vigueur_differee` pour retrouver les 53 fiches. Seules 22 ont un `debut_futur` renseigné. Pour les 31 autres, la date vient de `fin_source` et les champs `objet_futur` et `debut_futur` valent `null`.
- **Corrigé depuis** signifie que le signal a disparu entre les relevés et qu’un acte explique le changement, y compris une abrogation.
- **Écarté** signifie que la relecture a établi un faux positif. Le théorème vérifie la source au jour du constat et, selon la fiche, les dates de la cible. Il ne prouve aucune absence de cible.
- **Typage** désigne le classement d’une règle selon sa fonction dans le texte, par exemple définir un terme ou poser une condition.
- **Preuve Lean** désigne la vérification par le logiciel Lean d’une affirmation précise sur les données, indépendamment de leur interprétation juridique.
- **Empreinte SHA-256** désigne une valeur calculée sur les octets d’un fichier pour détecter un écart avec la copie de référence.
