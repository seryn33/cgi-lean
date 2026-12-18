# Comparer deux états LEGI

Le [bilan hors ligne](../results/fraicheur_20261213/index.html) compare la globale du 8 novembre 2026 à 14 h au dernier incrément du 13 décembre 2026 à 21 h 27 min 49 s. Les heures sont celles des noms de fichiers DILA, sans conversion de fuseau.

## Vérifier le bilan sans les archives LEGI

La légende de `results/fraicheur_20261213/index.html`, ajoutée le 15/12/2026 et mise à jour le 16/12/2026, précise le résultat de la relecture. Sur les 265 signalements confirmés avant relecture, 261 ont été retenus et 4 écartés. L’ajout de la légende puis l’anonymisation des repères à l’export expliquent les trois empreintes de la page.

| Page du bilan du 13/12/2026 | SHA-256 |
| --- | --- |
| Originale, avant la légende | `9599add40cf8057bd6911bce0cca4352202a548e6b3800f24b351cee8cced878` |
| Annotée dans la copie de travail avant diffusion | `6785cbc817287bb0a6f6748a86d3822b0ff39fe60455eb06e443d0ea942d6523` |
| Annotée et anonymisée dans l’export public | `af5d62a56e1be3a3aa841e53805da6d52c3cef51ae025348c12a201929bfa014` |

Exécutez les commandes depuis la racine de la copie à vérifier.

**Copie de travail avant diffusion.** Les listes historiques `results/sha256_fraicheur_20261213_a.txt` et `results/sha256_fraicheur_20261213_b.txt` conservent l’empreinte d’origine. Un contrôle direct avec l’une ou l’autre échoue uniquement sur la page HTML. Pour cette seule page, `tools/reconstruire.py` et la CI utilisent l’empreinte de `docs/publication/BILAN.sha256`. Pour vérifier la page annotée, exécutez la commande suivante.

```sh
(cd results && shasum -a 256 -c ../docs/publication/BILAN.sha256)
```

**Édition distribuée.** La commande ci-dessus vérifie aussi la page anonymisée. Lors de l’assemblage, l’export reporte son empreinte dans la copie de `BILAN.sha256`. Les deux listes livrées intègrent les empreintes des fichiers anonymisés fixées dans `docs/publication/REECRITURES.sha256`, qui reste dans la copie de travail avant diffusion. Pour vérifier les 238 fichiers livrés, page comprise, utilisez l’une des listes de l’export.

```sh
(cd results && shasum -a 256 -c sha256_fraicheur_20261213_a.txt)
```

**Dans les deux arbres**, ce test compare les deux listes et vérifie les 238 fichiers avec les mêmes empreintes que le rejeu. Dans la copie de travail avant diffusion, il reconstitue aussi la page sans légende et vérifie son empreinte d’origine.

```sh
python3 -B -m unittest discover -s tests -p test_fraicheur_sorties.py -k test_deux_rejeux
```

## Rejeu local

Le [guide de démarrage](DEMARRAGE.md) décrit le parcours mesuré. Ici, « globale » signifie archive complète et « incrément » signifie mise à jour. La DILA diffuse les archives de la base LEGI.

Les [archives LEGI de la DILA](https://echanges.dila.gouv.fr/OPENDATA/LEGI/) doivent déjà être présentes. Le [manifeste des entrées](publication/ARCHIVES.sha256) donne leur nom, leur emplacement local et leur empreinte. Pour chaque entrée, ajouter le nom du fichier, sans le préfixe local `increments/`, à l’URL du répertoire DILA. Les bornes du lot sont la [globale du 8 novembre](https://echanges.dila.gouv.fr/OPENDATA/LEGI/Freemium_legi_global_20261108-140000.tar.gz) et la [livraison du 13 décembre](https://echanges.dila.gouv.fr/OPENDATA/LEGI/LEGI_20261213-212749.tar.gz). La disponibilité des archives historiques dépend de la DILA.

Placer la globale dans le dossier passé à `--legi` et les 39 incréments dans son sous-dossier `increments/`. Conserver les livraisons multiples d'une même journée. Le script vérifie les empreintes des archives avant lecture et crée sa propre liste temporaire. Il n’écrit rien dans le dossier source.

Prévoir Python 3.11 ou ultérieur, les [dépendances Python](../requirements.txt), la bibliothèque système libarchive et Lake avec la [version Lean prescrite](../lean-toolchain) déjà installée. Les identités binaires des formats Parquet, SQLite et Excel dépendent des versions. L’environnement de référence utilise Python 3.14.3 et SQLite 3.53.4. La base SQLite repart d’un fichier neuf et le classeur porte la date du lot.

```sh
tools/reconstruire.sh --legi ./archives --sortie ./rejeu
```

Le rejeu compile le projet Lean daté et recalcule les 238 fichiers de la [liste SHA-256](../results/sha256_fraicheur_20261213_a.txt), dont les deux comparaisons et tout le sous-dossier `fraicheur_20261213/`. Il recalcule séparément les [mesures v29, v30 et v31 et leur synthèse](../results/sha256_controles_aveugles.txt) à partir des lectures archivées. Les contrôles portent sur le corpus historique. Les annotations, ce corpus et ses preuves antérieures sont conservés comme pièces de référence. Une sortie manquante, ajoutée ou différente arrête la commande avant livraison.

Quand le catalogue est intégré, le script relit les XML pour contrôler les sources initiales et les versions futures. Il produit le complément `results/catalogue_legi_20261213.json`, puis les tables CSV et JSON, la page HTML et `CgiLean/Catalogue.lean`. Le catalogue est construit sur les résultats du nouveau rejeu. Le [dossier de relecture](../results/relecture_cibles_divergentes.json) conserve les décisions initiales. Le catalogue tient aussi compte des vérifications complémentaires de `REF-01-0024` et `REF-01-0059` décrites dans les [résultats](../README.md#résultats). Le rejeu reproduit ces décisions à partir des données fournies sans refaire la lecture des renvois. Les six empreintes de `docs/publication/CATALOGUE.sha256` sont relatives à la racine du dépôt.

Sans `--sortie`, les fichiers vérifiés retrouvent leur emplacement dans le dépôt. Avec `--sortie ./rejeu`, le contenu généré de `results/` est déposé directement dans `./rejeu/`, complément compris. Si le catalogue est présent, les autres fichiers sont livrés dans `./rejeu/catalogue/` et `./rejeu/CgiLean/`.

Le lecteur `tools/legi_increments.py` garde en mémoire les XML des articles sélectionnés. Il compare le chemin relatif à `legi/global/`, après avoir retiré le préfixe horodaté des incréments. Il remplace ou ajoute les XML avant d'appliquer les deux listes éventuelles de suppressions, par fichier et par dossier. La comparaison lit la globale une fois. Le contrôle complémentaire du catalogue la relit. Pour la relecture des cibles, `tools/catalogue_cibles.py` recherche aussi les versions de deux arrêtés hors de l’index des sept codes, dont l’article 4 de l’arrêté du 14 juin 1982. Les deux états partagent les octets inchangés. Le répertoire temporaire du rejeu contient les index JSON et les projets de compilation, sans extraction de l'arborescence XML. Prévoir au moins 26 Gio libres au démarrage. Un contrôle d'espace libre interrompt le rejeu sous 25 Gio.

### Consulter les résultats reconstruits

Une sortie séparée contient les fichiers recalculés. Le lien du bilan vers le CSV du catalogue suppose la disposition de l’export. Avec `--sortie ./rejeu`, ouvrez directement `./rejeu/catalogue/defauts.csv`. Pour consulter les fiches avec les liens vers la [description des champs](../catalogue/SCHEMA.md) et le [schéma JSON](../catalogue/defauts.schema.json), ouvrez le [catalogue de l’export](../catalogue/index.html). La commande en vérifie l’identité par empreinte. Les deux schémas sont des documents fournis dans l’export et ne sont pas recopiés dans la sortie.

Dans les scripts, « E2 » désigne le bilan daté et « E3 » le catalogue. La commande de rejeu ci-dessus prépare automatiquement `increments/liste.txt` hors des archives. Le script isolé `tools/catalogue_legi.py` suppose ce fichier déjà présent, avec les noms des mises à jour dans l’ordre du manifeste, un par ligne. Utilisez le rejeu complet avec les seules archives DILA.

## Périmètre et dates

Le jeu historique combine un corpus france-law du 7 décembre et des contrôles LEGI du 8 novembre. Il ne contient pas les trois renvois témoins. Le diff utilise donc deux corpus reconstruits de façon identique à partir des XML des sept codes. Les données historiques servent à retrouver les identifiants et les lectures existantes. La table `correspondance` du [bilan](../results/fraicheur_20261213/bilan.json) conserve les 706 identifiants historiques, y compris les six rejets sans signal dans les deux extractions XML.

Le filtre applique la date de début incluse et la date de fin exclue. Les états `VIGUEUR`, `VIGUEUR_DIFF` et `ABROGE_DIFF` doivent couvrir la date observée. Le filtre retient aussi les versions `MODIFIE` ou `ABROGE` dont la fin est future et explicite, hors borne ouverte du 01/01/2999. Cela concerne 18 numéros aux deux dates, dont le CGI 302 J avec une fin atypique au 22/02/2222. Cette convention évite de conclure à une abrogation déjà effective sur la seule étiquette. Les versions mortes avant effet sont exclues. Pour le doublon de l'annexe III, article 382-0 C bis, le tri par début puis identifiant retient `LEGIARTI000036256024`. Les deux identifiants figurent dans le bilan.

Le rejeu reprend l'extraction des renvois, des subdivisions, des défauts et des verdicts. Un lien CITATION explicite protège une désignation complète comme « 220 N » contre la réduction à « 220 ». Le second contrôle relit l’état des versions et les liens dans les octets XML. Il signale les divergences de texte parent par la mention « à relire » sur la sortie d’erreur. Le champ `agree` conserve la mesure initiale. Un accord n’établit donc pas à lui seul que le texte choisi est celui du renvoi. Consultez le [catalogue](../catalogue/defauts.csv) pour les cibles et les statuts après relecture. Seul le champ de contexte peut comporter des coupures signalées par `[…]`. Le projet Lean autonome sous `results/fraicheur_20261213/lean/` compile les vérifications de structure (S), des renvois (R) et des défauts (F). Les preuves vérifient la structure de l'index et les renvois extraits. Elles ne tranchent pas l'intention du texte ni sa portée juridique.

## Lecture du diff

Le [CSV](../results/diff_fraicheur_20261213.csv) et le [JSON](../results/diff_fraicheur_20261213.json) décrivent l'union des candidats aux deux dates. Le JSON donne aussi les compteurs par famille et code source, pour tous les candidats et pour les seuls confirmés à au moins une date.

L'identité associe type, code, article normalisé, code cible et désignation, date citée, subdivision, lacune ou citation selon le détecteur. Un rang local conserve les occurrences répétées. Les correspondances reprennent l'identifiant historique. Les autres identifiants utilisent 16 chiffres hexadécimaux du SHA-256 de la clé avec son rang. Si deux occurrences identiques changent d'ordre, le rang ne permet pas de retrouver leur position individuelle.

| Statut | Interprétation |
| --- | --- |
| `inchangé` | Le signal subsiste avec la même version, la même citation hors espaces et le même verdict. Le reste du XML peut avoir changé. |
| `corrigé_depuis` | Le signal disparaît et un acte lié à la transition de version est identifié dans l'intervalle. Le verdict antérieur indique si le signal était confirmé. |
| `nouveau` | Le détecteur trouve le signal uniquement à la date d'arrivée. |
| `modifié` | La version, le signal ou le verdict évolue, ou le signal disparaît sans acte de correction établi. |

`date_effet` est celle du changement juridique établi ou, à défaut, le début de la version source. `origine_date_effet` distingue ces deux significations. `date_effet_changement` reste vide si l'effet juridique est inconnu. `increments_source` indique les livraisons ayant modifié les octets, y compris les retraits. `versions_posterieures` et `cibles_posterieures` recensent les nouveaux identifiants à début postérieur au 8 novembre. `texte_source_change` compare le corps normalisé des versions actives et `xml_source_change` repère aussi les changements de métadonnées ou de liens. Les champs structurés sont encodés en JSON dans le CSV.

Les identifiants T04, T08 et T16 désignent respectivement les renvois vers 220 quater, 244 quater M et 220 N. Les trois sources se trouvent dans l'annexe III. Pour vérifier le constat, rapprocher la ligne du diff des fichiers `controles_initial.json`, `controles_final.json` et `bilan.json`. Le [manifeste](../results/fraicheur_20261213/archives.json) donne la liste ordonnée des archives et leurs SHA-256.
