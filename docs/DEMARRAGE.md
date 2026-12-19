# Vérifier un constat de CGI Lean

[Accueil](../README.md) · [Glossaire](GLOSSAIRE.md) · [English](GETTING-STARTED.md)

Choisissez un parcours. Exécutez les commandes depuis le dossier contenant `README.md`. Une cible absente de l’index appelle une relecture juridique.

## Lire sans installer

Ouvrez [le catalogue](../catalogue/index.html) dans un navigateur avec JavaScript. Dans « Recherche plein texte », saisissez `HIE-01-0002` et dépliez la fiche. Comparez « Extrait » et « Cible » avec « Portée de la preuve ». L’article 286 I de l’annexe II cite l’article 302 D du CGI, absent de l’index au jour du constat. Seuls les liens externes nécessitent une connexion. Sans JavaScript, cherchez l’identifiant dans le [CSV](../catalogue/defauts.csv).

En option, avec Python seul, listez les constats actifs de cet article puis recalculez les compteurs du [JSON](../catalogue/defauts.json).

```sh
python3 examples/article.py an2 "286 I"
python3 examples/compteurs.py
```

Dans la [sortie de la commande sur l’article](../examples/article.txt), la fiche `REF-01-0128` appartient aujourd’hui à la classe `HIE`. Elle fait partie des huit fiches qui conservent leur identifiant historique en `REF`. Pour connaître la classe actuelle, consultez le [champ `classe`](../catalogue/SCHEMA.md).

## Vérifier la preuve

Utilisez Python 3.11 ou ultérieur et [Lean avec Lake](../lean-toolchain) déjà installés et accessibles dans le `PATH`. Lake compile les fichiers nécessaires. Repérez le théorème, la valeur `true` et les principes logiques utilisés. La preuve porte sur la source et la cible dans l’index. Elle ne valide ni l’extraction ni les effets fiscaux.

```sh
python3 examples/preuve.py HIE-01-0002
```

Dans `source`, les trois nombres donnent le jour du constat, le début et la fin de la version. `29990101` indique une fin ouverte. Pour former les clés de l’index, le programme supprime l’astérisque et remplace les espaces par des tirets. Ainsi, Lean affiche `R80-B-14` pour l’article `R*80 B-14` du LPF. Ces graphies ne sont pas interchangeables dans `examples/article.py`. Utilisez la désignation exacte du catalogue, comme dans `python3 examples/article.py lpf "R*80 B-14"`.

À la fin de la [sortie attendue](../examples/preuve.txt), `#print axioms` liste les hypothèses logiques dont dépend la preuve. Une dépendance à `sorryAx` signalerait une preuve admise. Pour cette fiche, la liste contient `propext`, `Classical.choice` et `Quot.sound`. Cette vérification se fait sans les archives LEGI.

Pour choisir la version de Python et distinguer un test ordinaire d’un test sous `fork` imposé, voir le [relevé des vérifications Linux](../README.md#rejeu-python-sous-linux). Selon la version, les vérifications parallèles sous Linux nécessitent que les sockets `AF_UNIX` soient autorisées.

## Rejouer depuis LEGI

En plus de Python et de Lean avec Lake, prévoyez un shell POSIX, `libarchive` et les [paquets Python](../requirements.txt). Suivez la [préparation hors ligne](../README.md#reconstruire-les-résultats-datés). Placez l’archive complète dans `../legi/` et les mises à jour compressées dans `../legi/increments/` selon la [liste DILA](publication/ARCHIVES.sha256). Prévoyez 26 Gio libres après copie, dont 25 Gio de réserve, et une destination neuve.

```sh
tools/reconstruire.sh --legi ../legi --sortie ../reconstruction
```

Lisez les totaux vérifiés par SHA-256 en fin de sortie. En cas d’écart, contrôlez les archives et versions avant de relancer. Pour naviguer, ouvrez le [schéma de l’export d’origine](../catalogue/SCHEMA.md).

<!-- mesures -->
| Résultat attendu | Temps | Disque |
| --- | ---: | ---: |
| Page · une fiche sur 273 | 0,017 s | 490,0 Kio |
| [4 constats actifs](../examples/article.txt) | 0,048 s | 0,0 Mio |
| [261 retenus au 13/12/2026 (208 actifs et 53 à vigueur différée), 8 corrigés depuis le 08/11/2026 et 4 écartés](../examples/compteurs.txt) | 0,048 s | 0,0 Mio |
| [`CgiLean.Catalogue.hie_01_0002`](../examples/preuve.txt) | 13,591 s | 51,8 Mio |
| 238 sorties LEGI, 4 contrôles, 6 fichiers du catalogue | 108,336 s | 805,6 Mio |

[Mesures à froid](publication/DEMARRAGE.json) sur macOS arm64, Python 3.14.3, SQLite 3.53.4, Lean 4.35.0. Les durées et les pics d’espace supplémentaire proviennent du relevé d’origine, hors archives (1,38 Gio). La recherche JavaScript simulée portait sur une page de 367,9 Kio, hors affichage. La ligne « Page » donne la taille actuelle du fichier. Le rejeu mesuré vérifiait cinq fichiers du catalogue, avant l’ajout de la relecture des cibles.
<!-- /mesures -->
