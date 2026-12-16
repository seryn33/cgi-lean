# Contrôle aveugle v31 clos

Le contrôle a été effectué avec le guide expérimental v8. La production
conserve le guide v7 et les étiquettes de la RC1. Les scores figurent
dans la [table historique](../results/controles_aveugles.json). La graine a
été consignée avant tirage. Le lecteur isolé a reçu le guide, les consignes,
le format et les pages. Le fichier `etiquettes_lecteur.txt` est sa réponse
d’origine, renommée après dépôt. L’[extrait audité](extrait_lecteur.txt)
documente les commandes visibles et les empreintes.

## Correspondance de rejeu

La [correspondance](correspondance_rang_regle.json) relie chaque rang à une clé.
Seules les empreintes des sources ont été adaptées pour le rejeu hors ligne.
Le guide est lu dans cette archive, avec une empreinte inchangée. La surcharge
expérimentale v31 est absente. La correspondance initiale du dépôt à la
révision `37c262c` avait pour SHA-256
`0bb77a79266dae0d99d32302625fe3aa3c381394648f881023126c6f4b77dbb3`.

Le recoupement à cette révision porte sur les 89 clés distinctes des fichiers
`data/rules_reading_direct_v31.jsonl` et `data/rules_reading_v31_autres.jsonl`.
Il compare les champs `code`, `stem`, `unit` et `start` aux 60 clés tirées.
Aucune ne figure dans les deux ensembles. Ces fichiers expérimentaux sont
absents de cette édition. L’analyse reprend donc le nombre de révisions et
l’absence de recoupement comme constats historiques.

Les réponses du lecteur et les désaccords de la [mesure détaillée](../results/rules_control_v31.json)
permettent de reconstituer les 60 types initiaux. Tous coïncident avec ceux
de la RC1. La graine, les rangs, les pages et les scores sont inchangés.
Les arbitrages ne modifient aucune étiquette.

## Vérification hors ligne depuis la racine

```sh
python3 -B tools/publication/controles.py --check
python3 -B -m work_l4v31bis.analyse
```

La commande de contrôle rejoue les tirages v29 à v31 et les réponses
archivées. La commande d’analyse vérifie les citations et compare le résultat
de la relecture à [l’analyse publiée](../results/rules_control_v31_analyse.json).
L’option `--write` de cette dernière commande régénère ce JSON à partir des
mesures, des clés et des jugements consignés dans `arbitrages.tsv`.

## Lecture des écarts

Les paires se lisent du code initial au choix principal du lecteur. Une
alternative peut produire un accord compatible et laisse le désaccord
strict au tableau. Le doute déclaré par le lecteur est distinct d’un
arbitrage laissé ouvert. La cause « lecture » indique que la frontière
était explicite, quel que soit le côté retenu.

CD/OB réapparaît. En v30, des membres ne pouvaient cumuler deux positions.
En v31, un usage était interdit pour des biens déjà admis. Le guide v8
explicite le cas des membres, mais la formulation au passif suscite encore
un désaccord. EF/OB apparaît à propos de deux restrictions de cession
très proches. Le calcul distingue les clés, la lecture doit tenir compte
de la proximité des textes.

Les tirages sont distincts et les guides diffèrent. Aucune clé du contrôle
v31 ne figure dans les révisions au guide v8. Ce contrôle ne mesure donc
pas directement la justesse de ces modifications. Une absence d’écart sur
une paire ne suffit pas à établir que la frontière est résolue.

Pour les tirages ultérieurs, utiliser les exclusions de
`tools.rules_control_v32.population()`. La population propre à v31 reste
disponible uniquement pour le rejeu historique.
