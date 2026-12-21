# CGI Lean

Au **13 décembre 2026**, le catalogue retient **261 renvois cassés ou douteux** dans le CGI et ses annexes, repérés à partir des états datés de LEGI : **208 actifs et 53 à vigueur différée**, sur 273 fiches. Ce sont des constats documentaires, pas 261 conclusions sur le droit applicable.

| Fiche | Renvoi | Ce qu’un fiscaliste doit vérifier |
| --- | --- | --- |
| `HIE-01-0002` | Annexe II, art. 286 I → CGI 302 D, abrogé | La cible recodifiée à consulter pour la comptabilité matières des entrepositaires vitivinicoles. Une clause de substitution existe ; la fiche n’établit pas à elle seule la disposition précise. |
| `HIE-01-0029` | Annexe II, art. 371 A bis → CGI 1649 quater C, abrogé | Le texte sur l’assistance en matière de gestion cite encore l’ancienne base de l’agrément des centres. La lecture de ce cas ne modifie aucun signal OGA. |
| `HIE-01-0107` | Annexe IV, art. 151 → CGI 1791, version liée terminée au 1er mai 2026 | Retrouver la disposition de sanction en cas de perte ou de détournement de tickets de jeu ; la fiche signale une clause de substitution sans trancher la cible précise. |

**Ce que Lean contrôle.** Des vérifications mécanisées (`decide` et contrôles structurels sur des tables extraites de LEGI), pas des théorèmes mathématiques abstraits ni une formalisation de l’interprétation du droit.

**Limites.** La relecture par un juriste fiscaliste est en attente. Ce projet ne constitue pas un avis juridique ni un simulateur fiscal. Les réserves explicites sur le CGI 297 et les qualifications réservées concernant les OGA sont maintenues.

[Catalogue hors ligne](catalogue/index.html) · [CSV des fiches](catalogue/defauts.csv) · [Démarrage rapide](docs/DEMARRAGE.md) · [Méthode et réserves](#résultats) · [English](README.en.md)

## Résultats

[Qualifications documentaires liées à la loi de finances pour 2025](docs/QUALIFICATION-LOI-FINANCES-2025.md)

[Démarrage rapide](docs/DEMARRAGE.md) · [Glossaire](docs/GLOSSAIRE.md)

CGI Lean signale des renvois et incohérences à vérifier à partir des états datés de la base LEGI. Lean vérifie des propriétés des données extraites, pas l’interprétation du droit. Ce projet ne constitue ni une validation juridique ni un simulateur fiscal.

**Un exemple à relire.** Dans le [catalogue hors ligne](catalogue/index.html), cherchez `HIE-01-0002`. L’article 286 I de l’annexe II cite l’article 302 D du CGI. Le programme retrouve la source et ne trouve pas la cible dans la liste des articles retenus à cette date. Ouvrez le catalogue avec JavaScript ou cherchez la fiche dans le [CSV du catalogue](catalogue/defauts.csv).

**Vérifier cette preuve sans les archives LEGI.** Avec Python et Lean déjà installés, lancez `python3 examples/preuve.py HIE-01-0002` à la racine du projet. Comparez la réponse à la [sortie attendue](examples/preuve.txt). Le [guide](docs/DEMARRAGE.md#vérifier-la-preuve) explique la portée du résultat.

« Confirmé » signifie que le signal a passé les contrôles automatiques du bilan daté. Après la [relecture initiale des cibles](results/relecture_cibles_divergentes.json) et les vérifications complémentaires, le catalogue rectifie des attributions et écarte quatre faux positifs. On ignore la part des anomalies qui échappent au détecteur. Une preuve structurelle porte sur les données extraites. Elle ne tranche ni l’intention du législateur ni les conséquences fiscales. **Aucun fiscaliste n’a validé ces résultats. Ce travail ne constitue pas un avis juridique.**

Le bilan automatique du 13 décembre 2026 contient 265 confirmations sur 719 candidats ; ce chiffre précède la relecture. Le catalogue contient 273 fiches : 208 actives, 53 à vigueur différée, 8 dont le signal a disparu depuis le bilan précédent, et 4 écartées. Les 261 fiches retenues comptent 233 couples source–cible, 163 articles sources et 136 cibles distincts, clés formées avec le code et l’article. Ne pas additionner ces résultats au registre historique distinct. Une échéance future peut concerner la source ou la cible ; elle ne garantit pas la correction d’un renvoi.

Pour 114 fiches (88 actives et 26 différées), l’acte d’abrogation de l’ancienne cible relève de l’une des trois clauses de substitution étudiées. Cela ne prouve pas l’équivalence d’une disposition de remplacement pour chacune des 114 occurrences. Les 147 autres (120 actives et 27 différées) ne sont pas couvertes par ce rapprochement ; ce n’est pas une liste de renvois sans effet. Un numéro qui reste affiché peut être couvert par la loi ; le catalogue distingue une référence imprimée, la fin de version et l’effet juridique. Une réserve explicite couvre les deux références au CGI 297 : le report légal de la recodification au 1er janvier 2027 ne cadre pas avec la borne du 1er septembre affichée par la version consultée.

Pour certaines fiches à vigueur différée, Légifrance affiche un bandeau « abrogé » alors qu’une version et un acte d’effet indiquent une date future. Les articles L. 26 et L. 32 du LPF illustrent cette divergence d’affichage. Ne jamais déduire la date d’effet du seul bandeau : ouvrir l’intervalle de version et les dispositions transitoires. Une note sous un article est distinguée de son dispositif.

Le [CSV des confirmations](results/fraicheur_20261213/confirmed.csv) conserve les résultats avant relecture. Pour les constats retenus, filtrez le [catalogue](catalogue/defauts.csv) sur `actif` et `vigueur_differee`. Une date future peut marquer la fin de la version source ou le début d’une version cible. Elle ne garantit aucune correction.

Dans `confirmed.csv`, la colonne `lean_theorem` est vide, même lorsque `basis` vaut `proved`. Le [bilan daté](results/fraicheur_20261213/index.html) compte les preuves de son propre projet Lean. Cherchez le même `id` dans le [CSV du catalogue](catalogue/defauts.csv). Les colonnes `theoreme` et `fichier_lean` renvoient au projet principal. Les [fiches](catalogue/SCHEMA.md) conservent aussi les constats corrigés depuis et les cas écartés. Pour les cas écartés, Lean vérifie la présence de la source dans l’index et sa période de validité au jour du constat. La fiche précise les contrôles supplémentaires éventuels.

**Quatre fiches ont une réserve : deux sur les cibles ci-dessous et deux sur le calendrier du CGI 297.** Le filtre « Réserves » du catalogue permet de les retrouver.

- Dans `REF-01-0165`, l’article 164 FG de l’annexe IV évoque le « responsable du traitement mentionné à l'article 2 » sans nommer le texte. L’article 2 de l’arrêté du 14 juin 1982 décrit le traitement des données du fichier des comptes bancaires sans en désigner le responsable. L’article 2 de l’arrêté du 23 août 2021, qui a créé l’article 164 FG, énumère SIENA et FIU.net, deux systèmes d’échange d’informations. Cette liste concerne les moyens de communication sécurisée. L’arrêté de 1982 est donc plus proche du sujet du renvoi, sans que cela suffise à identifier le texte visé. L’article 2 de l’annexe IV est périmé. La fiche reste active, sous réserve.
- Dans `REF-01-0060`, l’article 1847 du CGI renvoie à « l’article 1666 du présent code ». La version citée par la DILA reste introuvable dans le lot.

**Pourquoi écarter `REF-01-0024` ?** Au II, 1, a) de l’article 1640 B du CGI, la dérogation vaut « au titre de l’année 2010 ». L’article 1609 bis était en vigueur toute cette année-là. Sa dernière version a pris fin le 1er janvier 2011. La rédaction de l’article 1640 B en vigueur depuis le 5 mai 2017 conserve cette disposition historique. Le 16 décembre 2026, le porteur du projet a confirmé le constat du contrôle documentaire du 15 décembre 2026 par un agent IA du projet. L’exclusion repose sur l’année visée par le passage. Aucun lien LEGI explicite ne confirme cette lecture.

Lean vérifie que le 1er janvier et le 31 décembre 2010 se situent dans la période fournie pour l’article 1609 bis. La provenance de ces dates et l’interprétation du renvoi restent à la charge du lecteur.

**Pourquoi écarter `REF-01-0059` ?** Après l’avis à l’aveugle d’un second lecteur travaillant isolément, l’équipe de pilotage a vérifié le renvoi dans LEGI et écarté ce faux positif. Au II de l’article 1840 G ter du CGI, « au I bis de l'article 1594 » se lit comme un renvoi à l’article **1594 I bis**. Il prévoit bien l’engagement d’affecter l’immeuble pendant huit ans à l’exploitation d’un hôtel, d’une résidence de tourisme ou d’un village de vacances. Cette lecture repose sur la numérotation et le contenu. Aucun lien explicite dans LEGI ne relie les deux articles.

Pour cette fiche, Lean vérifie aussi que la période fournie pour la cible couvre le début de la version source (21/02/2026) et le constat (13/12/2026). L’interprétation du renvoi relève de la relecture.

Le **typage** classe chaque règle selon sa fonction, par exemple une obligation de déclarer ou une échéance. Les contrôles v30 et v31 comparent ces étiquettes à celles d’un modèle de langage qui relit les passages sans voir les réponses attendues. L’accord mesure la concordance des lectures. IC signifie « intervalle de confiance ».

Les 944 vérifications, comptées comme déclarations Lean, se répartissent en Catalogue 273, R 236, T 152, Lint 106, Calc 94, S 62, N 18 et F 3. Après retrait des noms et normalisation des espaces, les 273 déclarations du catalogue contiennent 245 énoncés distincts et 28 répétitions. Ce décompte ne mesure ni la justesse juridique ni la couverture du CGI.

<!-- chiffres -->
| Mesure | Résultat |
| --- | --- |
| Corpus LEGI au 13/12/2026 | 7 440 articles et 23 407 renvois |
| Bilan du 13/12/2026 avant relecture | 265 confirmés sur 719 candidats, dont 261 avec preuve structurelle |
| Évolution du bilan depuis le 08/11/2026 | 273 confirmés au départ, 265 inchangés, 8 corrigés depuis, 0 nouveaux et 0 modifiés |
| Registre historique distinct | 261 confirmés sur 706 candidats, dont 257 avec preuve structurelle |
| [Catalogue après relecture](catalogue/index.html) · 273 fiches | **261 constats retenus au 13/12/2026** (208 actifs et 53 à vigueur différée), 8 corrigés depuis le 08/11/2026 et 4 écartés |
| Projet Lean à la racine | 944 déclarations Lean vérifiées |
| Typage [v30](results/rules_control_v30.json), [guide v7](archive/work_l4v/work_l4v30/controle_aveugle/GUIDE_v7.txt), accord strict | 51/60 (85,0 %, IC à 95 % de Wilson de 73,9 à 91,9 %) |
| Typage [v30](results/rules_control_v30.json), [guide v7](archive/work_l4v/work_l4v30/controle_aveugle/GUIDE_v7.txt), accord compatible | 53/60 (88,3 %, IC à 95 % de Wilson de 77,8 à 94,2 %) |
| Typage [v31](results/rules_control_v31.json), [guide v8](archive/work_l4v/work_l4v31bis/controle_aveugle/GUIDE_v8.txt), accord strict | 48/60 (80,0 %, IC à 95 % de Wilson de 68,2 à 88,2 %) |
| Typage [v31](results/rules_control_v31.json), [guide v8](archive/work_l4v/work_l4v31bis/controle_aveugle/GUIDE_v8.txt), accord compatible | 50/60 (83,3 %, IC à 95 % de Wilson de 72,0 à 90,7 %) |
| Cumul descriptif des deux tirages, accord strict | 99/120 (82,5 %, IC à 95 % de Wilson de 74,7 à 88,3 %) |

**Population des deux tirages.** Les [47 620 règles publiées](results/rules_corrections_v30.json) se répartissent en 27 879 règles principales, 9 635 éléments d’énumération et 10 106 lignes de barème. Chaque ligne de tableau reçoit automatiquement l’étiquette `bareme` hors grille. Un même barème peut compter plusieurs lignes.

Sur les 27 879 règles principales, [17 933 sont issues d’une lecture directe](results/rules_stats.json) du CGI et de ses annexes. Elles forment la population de départ des deux tirages. Les 9 946 autres règles principales restent hors tirage. Chaque contrôle sélectionne 60 règles après avoir retiré celles déjà tirées. Les deux tirages donnent **environ 80 à 85 % d’accord strict**. Ces taux ne s’appliquent pas à l’ensemble des règles. L’objectif de 90 % n’est pas atteint.

Les règles classées selon le guide gardent leurs étiquettes v7. Un modèle de langage les a contrôlées à l’aveugle sous v7 en v30, puis sous le guide candidat v8 en v31 sur 60 règles nouvelles. Le guide v8 n’est pas intégré à cette version. Ces tirages distincts sous deux guides différents ne démontrent aucune amélioration due à v8.

Selon le [relevé historique](archive/work_l4v/work_l4v31bis/README.md), aucune révision proposée ne concernait les règles du tirage v31. Les 182 fichiers de clés archivés permettent de reproduire les scores de typage. Les règles concernées ne peuvent plus servir à un futur contrôle à l’aveugle. Ceci ne signifie pas que tous les autres fichiers expérimentaux sont distribués.

L’accord strict exige la même étiquette principale. L’accord compatible accepte aussi un autre choix déclaré en cas d’ambiguïté. Le modèle de relecture et l’outil de typage appartiennent à la même famille de modèles et peuvent partager des erreurs. La marge est d’environ ± 9 points (moyenne arrondie des demi-largeurs des deux intervalles stricts séparés). La demi-largeur de l’intervalle du cumul est d’environ 6,8 points. Ces mesures portent sur l’accord entre lectures, sans valider la justesse juridique des constats. Voir la [synthèse des contrôles](results/controles_aveugles.json).
<!-- /chiffres -->

Le suivi interne L4 comptait 17 932 lectures directes sur les 17 932 règles principales de sa population figée. Ce total ne porte pas sur les 27 879 règles principales de l’édition. Le [relevé des corrections v30](results/rules_corrections_v30.json) compte 17 940 entrées directes, dont sept « hors prescription », d’où les 17 933 du décompte publié. L’origine exacte de l’écart d’une règle avec la population figée L4 n’est pas établie.

Le [bilan LEGI](results/fraicheur_20261213/bilan.json) et le [tableau des changements](results/diff_fraicheur_20261213.csv) comparent les XML aux deux dates. « Corrigé depuis » signifie que le signal a disparu et qu'un acte explique le changement de version, y compris une abrogation. Le [registre historique](data/faults_final.json) utilise aussi un corpus distinct. Ses effectifs ne s'ajoutent pas à ceux du bilan. Le décompte des théorèmes porte sur `CgiLean/` et exclut le projet Lean autonome du bilan daté.

## Documents de relecture

Consulter la [note méthodologique](docs/note/NOTE-METHODOLOGIQUE.pdf), le [résumé anglais](docs/note/METHODOLOGY-SUMMARY.pdf) et l’[échantillon de 30 fiches](docs/echantillon/ECHANTILLON-30.pdf). L’échantillon conserve les 30 fiches d’origine, dont 26 actives, 3 à vigueur différée et une écartée (`REF-01-0024`). Les explications de l’échantillon sont des brouillons.

Le [relevé des sources anciennes](docs/SOURCES-ANCIENNES.md) recense les versions vérifiées au 11 décembre 2026 et signale les cas en réserve.

Pour régénérer les [chiffres](docs/note/chiffres.json), les HTML et les PDF hors ligne, exécuter `tools/note/construire.sh`. Pour le rendu PDF, `PYTHON_PDF` peut désigner un interpréteur distinct de `python3`, avec ReportLab, lxml et pypdf. Les éditions de référence utilisent ReportLab 4.4.9, lxml 6.1.1 et pypdf 6.21.4 avec Arial, Georgia et Courier New sur macOS. Le rendu avec DejaVu sous Linux peut avoir des octets différents. Pour contrôler les [empreintes des éditions](docs/publication/NOTE.sha256) sans les régénérer, lancer `python3 tools/note/empreintes.py`.

## Relecture humaine prévue

<!-- relecture -->
**En attente** · Les 20 explications en langage clair et le retour de la relecture humaine prévue sur Légifrance restent à recevoir. Le seuil est d’au moins 28/30 fiches conformes.
<!-- /relecture -->

L’échantillon historique et la [copie remise au juriste](docs/echantillon/RELECTURE-JURISTE-30.pdf) comptent chacun 16 pages. Ils ont 29 fiches en commun ; la copie remise remplace REF-01-0024 par HIE-01-0029. Une fiche conforme satisfait les axes de concordance (source, cible, passage, dates) et de qualification (dont clause de substitution). Les écarts et indéterminées restent au dénominateur. Le contrôle documentaire par IA donne 24 conformes, 4 écarts et 2 indéterminées ; ce n’est pas le retour humain.

Calc reste à part dans `CgiLean/Calc/` : 94 vérifications d’arithmétique encodée, pas de calcul de l’impôt dû. Lint compte 106 déclarations.

## Reconstruire les résultats datés

Le rejeu nécessite un shell POSIX, Python 3.11 ou ultérieur, la bibliothèque système `libarchive` et [Lean avec Lake](https://lean-lang.org/install/) (version épinglée dans `lean-toolchain`) déjà installés dans le `PATH`. Le dossier doit autoriser les liens symboliques. Pour les contrôles du dépôt, prévoir aussi Git et Bash. Prévoir au moins 26 Gio libres, dont 25 Gio de réserve. L'environnement de référence utilise Python 3.14.3 et SQLite 3.53.4. Les versions des bibliothèques peuvent modifier les octets des formats binaires.

1. Préparer un environnement Python isolé avec les [versions de référence](requirements.txt). Avec des paquets locaux dans `../wheels/`, exécuter `python3 -m venv .venv`, puis `. .venv/bin/activate` et `python3 -m pip install --no-index --find-links ../wheels -r requirements.txt`.
2. Réunir les archives déjà téléchargées du [répertoire public LEGI de la DILA](https://echanges.dila.gouv.fr/OPENDATA/LEGI/). Chaque URL se compose de cette base et du nom de fichier seul. Placer `Freemium_legi_global_20261108-140000.tar.gz` dans `../legi/` et tous les incréments dans `../legi/increments/`. La [liste des archives](docs/publication/ARCHIVES.sha256) donne les chemins locaux et les SHA-256 attendus. Garder les fichiers compressés.
3. Depuis la racine, lancer le rejeu hors ligne en une commande.

```sh
tools/reconstruire.sh --legi ../legi --sortie ../reconstruction
```

Le [rejeu](docs/FRAICHEUR-LEGI.md) vérifie les archives, reprend l'extraction et les contrôles, compile les preuves du lot daté puis vérifie les sorties de la [liste SHA-256 versionnée](results/sha256_fraicheur_20261213_a.txt) en tenant compte de la [légende du bilan](#vérifier-lempreinte-du-bilan). Il recalcule aussi les mesures v29, v30 et v31 et leur synthèse, vérifiées par [une liste distincte](results/sha256_controles_aveugles.txt). Les identifiants historiques, les annotations et les réponses archivées restent des entrées figées. Le rejeu ne refait pas ces lectures. Le script prépare lui-même la liste des mises à jour du catalogue. Sans `--sortie`, il écrit les fichiers vérifiés dans `results/`, `catalogue/` et `CgiLean/`.

Les dossiers de travail sont conservés dans [les archives L4](archive/work_l4v/README.md). Les références Git citées dans les anciennes analyses identifient les étapes de développement. La livraison a son propre historique. Les lectures archivées permettent de recalculer les scores publiés. Les anciens essais de classification et de comparaison hors LEGI ne font pas partie de cette reconstruction.

## Vérifier

```sh
tools/ci.sh
```

La vérification locale exécute les tests Python, le test de détection de décalages entre les lots (v18) dans une copie temporaire, `lake build`, l'audit des preuves, les mutations, le contrôle des documents et la recherche de données privées. Elle s'arrête sur erreur. Pour vérifier les guides, les chiffres, les licences des README, les renvois aux licences dans les éditions et le résumé de citation, lancer `python3 tools/publication/chiffres.py --check`. Sans `--check`, le script actualise leurs blocs calculés.

### Rejeu Python sous Linux

Les suites de tests Python ont été rejouées en 3.12.16 avec le mode natif. En 3.11.18 et 3.13.18, seuls les huit tests ciblés d’extraction et de seconde lecture ont été rejoués ici en mode natif. Le rejeu complet sur ces deux versions n’est pas établi pour cette édition.

En 3.14.3, dans un environnement qui interdit la création de sockets `AF_UNIX`, ces tests parallèles échouent avant leur travail applicatif. [Python privilégie `forkserver` sous Linux à partir de 3.14](https://docs.python.org/3.14/library/multiprocessing.html#contexts-and-start-methods). Les huit tests ciblés passent sous `fork` imposé ; ce contrôle ne remplace pas une CI native avec `forkserver`. Les paquets du rejeu de référence sont épinglés pour Python 3.14.3 dans [requirements.txt](requirements.txt).

### Vérifier l’empreinte du bilan

La légende du [bilan du 13 décembre](results/fraicheur_20261213/index.html), mise à jour le 16/12/2026, distingue les 265 signalements confirmés avant relecture des 261 retenus et des 4 écartés. Le [guide de reconstruction](docs/FRAICHEUR-LEGI.md#vérifier-le-bilan-sans-les-archives-legi) donne les SHA-256 complets. Lancez la commande qui correspond à votre copie depuis sa racine.

**Copie de travail avant diffusion.** Les listes historiques `results/sha256_fraicheur_20261213_a.txt` et `results/sha256_fraicheur_20261213_b.txt` conservent l’empreinte d’origine (`9599add4…`). Leur contrôle direct échoue sur cette seule page. Pour la page annotée (`6785cbc8…`), `tools/reconstruire.py` et la CI utilisent `docs/publication/BILAN.sha256`.

```sh
(cd results && shasum -a 256 -c ../docs/publication/BILAN.sha256)
```

**Édition distribuée.** La même commande vérifie la page anonymisée grâce à l’empreinte de la copie livrée (`af5d62a5…`). Pour vérifier les 238 fichiers, page comprise, utilisez l’une des deux listes livrées.

```sh
(cd results && shasum -a 256 -c sha256_fraicheur_20261213_a.txt)
```

## Citer et contribuer

Exemple pour une fiche, avec la date du constat et la version de l’article.

<!-- citation -->
Samuel De Queiroz (Prompt ID), *CGI Lean*, version 1.0.0. LEGI, 2026-12-13, annexe II du CGI, art. 286 I, `LEGIARTI000038668407`, `HIE-01-0002`.
<!-- /citation -->

Voir [CITATION.cff](CITATION.cff) et [CONTRIBUTING.md](CONTRIBUTING.md).

## Licences

<!-- licence -->
Le [code](LICENSE) relève de la licence Apache-2.0 et les [données produites](LICENSE-DATA) de la Licence Ouverte Etalab 2.0.
<!-- /licence -->

Contient des informations issues de la base LEGI de la DILA, Licence Ouverte 2.0. Les textes sources conservent leurs conditions de réutilisation. Voir [NOTICE](NOTICE) pour la date de mise à jour et les attributions.
