# Contribuer à CGI Lean

## Signaler un constat à revoir

Chercher l’identifiant dans le [catalogue](catalogue/index.html) avec le [guide](docs/DEMARRAGE.md).
Pour les constats maintenus ou écartés à la relecture, retrouver aussi la ligne dans le [registre daté](results/fraicheur_20261213/confirmed.csv) et comparer la [relecture initiale](results/relecture_cibles_divergentes.json) aux [décisions du catalogue](README.md#résultats).
Pour les fiches « corrigé depuis », chercher le même identifiant dans le [comparatif](results/diff_fraicheur_20261213.csv), par exemple `HIE-01-7955717ce0c40438`.
Indiquer l'identifiant du constat, le code, l'article, la date d'effet et la
version LEGI. Citer le passage utile et son lien Légifrance daté. Expliquer
ce que le programme a relevé et ce que la source permet d'établir. Distinguer
un changement de version d'une erreur d'extraction ou d'interprétation.
Écarter les informations fiscales personnelles et les pièces confidentielles.

## Proposer une modification

1. Reproduire le problème avec un cas minimal et un test ciblé.
2. Corriger le script producteur ou la source Lean. Préserver les pièces des
   contrôles à l'aveugle déjà mesurés. Documenter séparément une rectification.
3. Pour les données LEGI, suivre le [rejeu documenté](README.md#reconstruire-les-résultats-datés)
   dans une destination distincte. Expliquer tout écart de SHA-256 avant
   d'envisager de modifier les références.
4. Si les chiffres changent, exécuter `python3 tools/publication/chiffres.py`.
   Lancer `tools/ci.sh` et joindre les commandes, les résultats et les limites
   de la modification. Garder les archives sources, caches et journaux locaux
   hors du dépôt.

## English

Use the [guide](docs/GETTING-STARTED.md) to find the record in the [catalogue](catalogue/index.html).
Use the same ID in the [dated register](results/fraicheur_20261213/confirmed.csv) for findings retained or excluded after review, or in the [comparison](results/diff_fraicheur_20261213.csv) for findings since corrected, such as `HIE-01-7955717ce0c40438`.
Compare the [initial review](results/relecture_cibles_divergentes.json) with the [catalogue decisions](README.en.md#results).
For a finding, provide its ID, code, article, effective date, LEGI version,
dated Légifrance link and a short quote. Explain whether the issue concerns
a version change, extraction or interpretation. Exclude personal tax data and
confidential material. [Rebuild](README.en.md#rebuild-the-dated-results) in a separate directory.
For a change, add a focused test, edit the generator or Lean source, explain
any change to reference digests, refresh both README files and run
`tools/ci.sh`. Keep past blind checks intact and record corrections separately.
