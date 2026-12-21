# Journal des versions

## 1.0.0

La relecture humaine du document soumis est toujours en attente. Le contrôle documentaire par IA ne vaut pas avis de juriste ni validation fiscale.

- Précision des réserves sur les deux références au CGI 297 : reprise par l’article L. 213-172 du CIBS au 01/01/2027, sans changement de statut.
- Ajout du tableau des 44 occurrences liées à la loi n° 2025-127 : 41 résidus sans reprise établie, 3 indéterminés, sans changement de statut.

- Harmonisation des libellés de la copie de travail et de l’édition distribuée. La copie remise pour relecture humaine est identifiée ; le retour humain reste en attente.
- Ajout de l’acte d’abrogation de l’article 1599 quinquies du CGI aux fiches REF-01-0026 et REF-01-0027. Aucune substitution légale ni modification du statut de ces fiches.

- Distinction entre la population figée du suivi L4 et celle de l’édition, avec le détail du passage de 17 940 entrées directes à 17 933 règles principales. Aucun statut ni compteur du catalogue ne change.
- Clarification du schéma : une piste de concordance ne suffit pas à modifier une réserve ou à valider une reprise.

## 1.0.0-rc9

Publiée le 18 décembre 2026. La version conserve les statuts du catalogue et documente les réserves CGI 297, les occurrences liées à la loi de finances pour 2025 et deux actes d’abrogation. La relecture humaine reste en attente.

## 1.0.0-rc8
- Clarification du périmètre : 273 fiches, 261 retenues (208 actives, 53 à vigueur différée), 8 signaux disparus et 4 écartés. Le catalogue distingue le renvoi imprimé de sa substitution juridique. 114 occurrences relèvent des trois clauses examinées ; les reprises précises ne sont pas affirmées par défaut. Réserve sur les deux références au CGI 297.
- Séparation du contrôle documentaire par des agents IA du projet et de la relecture humaine. Le bilan IA du 15 décembre a donné 14 renvois persistants, un écarté et 15 indéterminés. La passe matérielle sur l’autre échantillon donne 24 conformes, 4 écarts et 2 indéterminées. Aucun de ces résultats ne constitue un avis de juriste.
- Réconciliation des deux PDF : le document soumis est distinct de l’échantillon historique ; le critère de relecture distingue identité, extrait, dates et qualification. La copie remise pour relecture humaine est [RELECTURE-JURISTE-30.pdf](docs/echantillon/RELECTURE-JURISTE-30.pdf) (SHA-256 : e5873cc2cf05b15402cab36103b0e665f79b3a971a64bd39aec8cd2dcbb3e77c). Sur cette copie, le contrôle documentaire par IA a donné 24 fiches conformes, 4 écarts et 2 indéterminées ; il ne vaut pas avis de juriste. Le retour de la relecture humaine reste en attente.
- Documentation des 94 théorèmes Calc et 106 Lint ; 245 énoncés distincts pour les 273 déclarations du catalogue. Documentation de l’environnement Python, vérification Lean, vérification d’intégrité et reconstruction complète séparées. Liens de licence et attributions actualisés.
- Les essais de typage ne démontrent ni amélioration du nouveau guide ni justesse fiscale. Les clés restent distribuées pour reproduire les scores ; les règles concernées ne peuvent plus être réutilisées à l’aveugle. Calc reste à part, sans promesse de liquidation fiscale.

<!-- rc7 -->
## 1.0.0-rc7base

**E20.** Le 16/12/2026, le porteur du projet a confirmé l’exclusion de **REF-01-0024**. Au II, 1, a) de l’article 1640 B du CGI, la dérogation vaut « au titre de l’année 2010 ». La version `LEGIARTI000034596360`, en vigueur depuis le 05/05/2017, conserve ce dispositif historique. La dernière version de l’article 1609 bis (`LEGIARTI000006312331`, état ABROGE) a couru du 31/03/2000 au 01/01/2011 exclu. Elle couvrait donc toute l’année 2010. L’[article 108, XIX, C, 1, de la loi n° 2010-1657 du 29 décembre 2010 de finances pour 2011](https://www.legifrance.gouv.fr/jorf/article_jo/JORFARTI000023315177) l’abroge à compter des impositions de 2011.

Le contrôle documentaire du 15 décembre 2026 par un agent IA du projet aboutit au même constat, « REF-01-0024, conforme à tort ». Cette conclusion repose sur la lecture temporelle du passage, sans lien LEGI explicite. Le théorème individuel vérifie la source au constat et les bornes de l’année dans l’intervalle fourni pour la cible. L’interprétation du renvoi reste hors de la preuve.

Sur les 273 fiches du [catalogue](catalogue/defauts.json), **261 constats sont retenus au 13/12/2026** (208 actifs et 53 à vigueur différée). Les autres fiches documentent 8 cas corrigés depuis le 08/11/2026 et 4 faux positifs écartés. Les réserves sur REF-01-0060 et REF-01-0165 restent visibles. L’[échantillon](docs/echantillon/ECHANTILLON-30.pdf) conserve ses 30 fiches, dont 29 retenues et une écartée (REF-01-0024).

La citation, les éditions et l’archive de l’édition distribuée (option B) de cette version portaient l’étiquette `1.0.0-rc7base`.

**En attente** · Les 20 explications en langage clair et le retour de la relecture humaine prévue sur Légifrance restent à recevoir. Le seuil est d’au moins 28/30 fiches conformes.
<!-- /rc7 -->

<!-- rc6 -->
## 1.0.0-rc6base

- **E17.** Les 9 défauts relevés lors de l’audit à froid de rc5 ont été traités. Le [bilan](results/fraicheur_20261213/index.html) distingue les titres du détecteur des statuts après relecture. Le catalogue expose les champs `reserve`, `reserve_motif` et `reserve_motif_en`. La note détaille la répartition des règles et la population des contrôles de typage. Les corrections F1 à F6 précisent les positions partagées, la recherche en texte intégral, la lecture des sorties Lean, les consignes en anglais, le renvoi de 164 FG et l’état XML DISJOINT, ainsi que les dates issues de `fin_source`.
- **E18.** La [documentation des sources anciennes](docs/SOURCES-ANCIENNES.md) au 11/12/2026 indique pour chacune des 17 sources vérifiées l’identifiant de la version en vigueur. Elle présente aussi les 5 constats de la revue des sources anciennes et les 35 cas en réserve.
- **Licences.** Le 16/12/2026, le porteur du projet a retenu l’option B. Le [code](LICENSE) relève de la licence Apache-2.0 et les [données produites](LICENSE-DATA) de la Licence Ouverte Etalab 2.0. L’archive A est retirée.

Le pilotage a vérifié le contrôle documentaire du 15 décembre 2026 par un agent IA du projet. Ce contrôle ne constitue pas un avis juridique. Le recoupement distinct de huit fiches confirme les cibles du catalogue. Les renvois de REF-01-0139, de REF-01-0141 à REF-01-0145 et de REF-01-0176 visent des articles du CGI, hors annexe II. REF-01-0164, déjà écartée, vise l’article 4 de l’arrêté du 14 juin 1982. Le contrôle de cohérence des versions des sources anciennes confirme les neuf identifiants en vigueur déjà utilisés par E18.

Aucun statut ni effectif ne change. Sur les 273 fiches du [catalogue](catalogue/defauts.json), **262 constats sont retenus au 13/12/2026** (209 actifs et 53 à vigueur différée). Les autres fiches documentent 8 cas corrigés depuis le 08/11/2026 et 3 cas écartés. Les réserves sur REF-01-0060 et REF-01-0165 restent visibles. Le projet conserve ses 944 théorèmes.

**En attente à cette version** · Les 20 explications en langage clair et le retour de la relecture humaine prévue sur Légifrance restent à recevoir. Le seuil proposé est d’au moins 28 fiches conformes sur 30.
<!-- /rc6 -->

<!-- rc5 -->
## 1.0.0-rc5base

L’audit à froid de rc4 (E15) a conduit aux corrections M1 à M3 et F1 à F6.

- La fiche **REF-01-0165** présente les deux candidats au renvoi à « l’article 2 » dans l’article 164 FG de l’annexe IV. L’article 2 de l’arrêté du 14 juin 1982 décrit le fichier des comptes bancaires sans désigner de responsable du traitement. Celui de l’arrêté du 23 août 2021 énumère SIENA et FIU.net. L’article 2 de l’annexe IV est périmé. Le texte visé reste indéterminé. La fiche reste active et la réserve est maintenue.
- Le catalogue distingue une désignation introuvable d’un article sans fiche active. Les guides expliquent les identifiants historiques, les états XML, les dates de fin non renseignées et les axiomes utilisés par Lean.
- La note précise le typage automatique des lignes de tableaux et distingue les marges des intervalles de Wilson par tirage et pour le cumul. La part des anomalies non détectées reste inconnue.
- La légende ajoutée le 15/12/2026 au bilan du 13/12/2026 distingue les 265 confirmations avant relecture des 262 constats retenus et des 3 cas écartés. Les listes historiques gardent l’empreinte de la page d’origine. Le [guide de reconstruction](docs/FRAICHEUR-LEGI.md#vérifier-le-bilan-sans-les-archives-legi) explique comment vérifier la page annotée avec `docs/publication/BILAN.sha256` et la page anonymisée avec les listes de l’export.

Les effectifs du [catalogue](catalogue/defauts.json) restent inchangés. Sur 273 fiches, **262 constats sont retenus au 13/12/2026** (209 actifs et 53 à vigueur différée). Les autres fiches documentent 8 cas corrigés depuis le 08/11/2026 et 3 faux positifs écartés. Le projet conserve ses 944 théorèmes.

La citation, les éditions et les noms des archives d’essai A et B portent l’étiquette `1.0.0-rc5base`.

**En attente à cette version** · Les 20 explications en langage clair et le retour de la relecture humaine prévue sur Légifrance restent à recevoir. Le seuil proposé est d’au moins 28 fiches conformes sur 30.

Consulter [LICENSE](LICENSE) pour le code et [LICENSE-DATA](LICENSE-DATA) pour les données produites dans cette copie.
<!-- /rc5 -->

## 1.0.0-rc4base

Après l’avis à l’aveugle d’un second lecteur isolé, le pilotage a vérifié le renvoi dans LEGI et écarté **REF-01-0059**. Au II de l’article 1840 G ter du CGI (`LEGIARTI000053543390`), « au I bis de l’article 1594 » désigne, selon cette lecture, l’article 1594 I bis (`LEGIARTI000030783679`). Sa période de vigueur (depuis le 06/06/2015, fin non renseignée) couvre le début de la version source (21/02/2026) et le constat du 13/12/2026.

- La cible prévoit l’engagement d’affecter l’immeuble pendant huit ans à l’exploitation d’un hôtel, d’une résidence de tourisme ou d’un village de vacances. Les deux articles citent l’article L441-1 du code du tourisme.
- La version antérieure de la source (`LEGIARTI000030021470`, du 01/01/2015 au 21/02/2026 exclu) employait déjà cette formule. LEGI ne contient aucun article numéroté « 1594 » seul. L’article 1594 I (`LEGIARTI000030783682`) ne prévoit aucun engagement.
- Aucun lien LEGI explicite ne relie ces articles. La numérotation et le contenu fondent cette lecture. Le [théorème individuel](CgiLean/Catalogue.lean) vérifie la source et les deux dates dans l’intervalle fourni pour la cible. Sa réécriture conserve les 944 théorèmes du projet.

Le [catalogue](catalogue/defauts.json) conserve 273 fiches (127 REF, 142 HIE, 3 TMP et 1 LOG). Au 13/12/2026, il retient **262 constats** (209 actifs et 53 à vigueur différée), avec 8 cas corrigés depuis le 08/11/2026 et 3 faux positifs écartés. Les deux réserves restent visibles et leurs statuts sont inchangés. Le texte visé par REF-01-0165 reste incertain et la version citée pour REF-01-0060 demeure introuvable.

La base intègre les corrections de l’audit E13. M1 précise la population des contrôles de typage. M2 distingue les 262 preuves du bilan daté des 261 confirmations avec preuve. M3 explique les liens historiques et les versions introuvables. M4 distingue la famille REF du statut. M5 attribue le recoupement des révisions v31 au relevé historique.

La citation, les éditions et les noms des archives d’essai A et B portent l’étiquette `1.0.0-rc4base`.

**En attente à cette version** · Les 20 explications en langage clair et le retour de la relecture humaine prévue sur Légifrance restent à recevoir. Le seuil proposé est d’au moins 28 fiches conformes sur 30.

Consulter [LICENSE](LICENSE) pour le code et [LICENSE-DATA](LICENSE-DATA) pour les données produites dans cette copie.

## 1.0.0-rc3base

- Les [guides de démarrage](docs/DEMARRAGE.md) et les exemples de l’export (E10) montrent comment lire une fiche, vérifier sa preuve et reproduire les résultats hors ligne.
- La [relecture des cibles](results/relecture_cibles_divergentes.json) (E11) a rattaché 8 renvois au CGI et écarté 2 faux positifs. Dans un cas, l’article cité était en vigueur. Dans l’autre, le programme avait pris un pourcentage pour un numéro d’article.
- Le [catalogue](catalogue/defauts.json) compte 273 fiches. Au 13/12/2026, il retient 263 constats (210 actifs et 53 à vigueur différée). Les autres fiches documentent 8 cas corrigés depuis le 08/11/2026 et les 2 faux positifs écartés.

**En attente à cette version** · Les 20 explications en langage clair et le retour de la relecture humaine prévue sur Légifrance restent à recevoir. Le seuil proposé est d’au moins 28 fiches conformes sur 30.

Consulter [LICENSE](LICENSE) pour le code et [LICENSE-DATA](LICENSE-DATA) pour les données produites dans cette copie.

## 1.0.0-rc2

Les étiquettes de typage et les preuves de rc1 ont été conservées. Les contrôles v30 et v31 sont reproductibles à partir des lectures archivées. Les règles de v31 sont exclues des tirages suivants. IC signifie « intervalle de confiance ».

| Mesure | Résultat |
| --- | --- |
| Typage [v30](results/rules_control_v30.json), [guide v7](archive/work_l4v/work_l4v30/controle_aveugle/GUIDE_v7.txt), accord strict | 51/60 (85,0 %, IC à 95 % de Wilson de 73,9 à 91,9 %) |
| Typage [v30](results/rules_control_v30.json), [guide v7](archive/work_l4v/work_l4v30/controle_aveugle/GUIDE_v7.txt), accord compatible | 53/60 (88,3 %, IC à 95 % de Wilson de 77,8 à 94,2 %) |
| Typage [v31](results/rules_control_v31.json), [guide v8](archive/work_l4v/work_l4v31bis/controle_aveugle/GUIDE_v8.txt), accord strict | 48/60 (80,0 %, IC à 95 % de Wilson de 68,2 à 88,2 %) |
| Typage [v31](results/rules_control_v31.json), [guide v8](archive/work_l4v/work_l4v31bis/controle_aveugle/GUIDE_v8.txt), accord compatible | 50/60 (83,3 %, IC à 95 % de Wilson de 72,0 à 90,7 %) |
| Cumul descriptif des deux tirages, accord strict | 99/120 (82,5 %, IC à 95 % de Wilson de 74,7 à 88,3 %) |

Le typage donne **environ 80 à 85 % d’accord strict**. L’objectif de 90 % n’est pas atteint. Les étiquettes publiées ont été produites sous le guide v7. Un modèle de langage les a contrôlées à l’aveugle sous v7 en v30, puis sous le guide candidat v8 en v31 sur 60 règles nouvelles. Le guide v8 n’est pas intégré à cette version. Aucune révision proposée ne concerne les règles du tirage v31. Ces tirages distincts sous deux guides différents ne démontrent aucune amélioration due à v8.

L’accord strict exige la même étiquette principale. L’accord compatible accepte aussi un autre choix déclaré en cas d’ambiguïté. Le modèle de relecture et l’outil de typage appartiennent à la même famille de modèles et peuvent partager des erreurs. La marge est d’environ ± 9 points (demi-largeur moyenne des deux intervalles stricts). Ces mesures portent sur l’accord entre lectures, sans valider la justesse juridique des constats. Voir la [synthèse des contrôles](results/controles_aveugles.json).

## 1.0.0-rc1

- Mise à jour du corpus LEGI au 13 décembre 2026 et comparaison avec le 8 novembre.
- Catalogue hors ligne des renvois et échéances signalés, avec liens datés et preuves Lean.
- Mesure du typage à l’aveugle v30 avec intervalles de Wilson.
- Reconstruction locale et vérification des résultats par SHA-256.
- Note méthodologique, résumé anglais et échantillon de relecture. À cette version, le retour de la relecture humaine prévue sur Légifrance et les vingt explications en langage clair sont encore en attente.
