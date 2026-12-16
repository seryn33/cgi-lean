# Licences de CGI Lean

Le porteur du projet a retenu **l’option B le 16/12/2026**.

- Le code Lean, les scripts et les outils relèvent de la licence [Apache-2.0](../../../LICENSE).
- Les annotations, classements, registres et résultats produits par le projet relèvent de la [Licence Ouverte Etalab 2.0](../../../LICENSE-DATA).
- Le [NOTICE](../../../NOTICE) conserve l’attribution des textes sources à la DILA sous Licence Ouverte 2.0.

L’option A, qui limitait la réutilisation aux usages non commerciaux, n’est plus proposée.
Le dossier `option-a/` reste dans le dépôt de préparation à titre historique.
Il est exclu de l’export public et de l’archive.

## Vérification et provenance

Depuis la racine, `python3 -B tools/publication/chiffres.py --check` vérifie les licences et leurs mentions.
Pour réinstaller les deux fichiers et actualiser les README, lancer `tools/publication/choisir_licence.sh B`.

Le [modèle Apache-2.0](option-b/LICENSE) reproduit le [texte Apache](https://www.apache.org/licenses/LICENSE-2.0.txt)
et son annexe à partir du fichier de licence de PyArrow 23.0.1.
La [notice Etalab](option-b/LICENSE-DATA) renvoie au [texte officiel de la Licence Ouverte](https://www.etalab.gouv.fr/licence-ouverte-open-licence/).
