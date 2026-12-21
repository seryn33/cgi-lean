# Archives des travaux L4 / L4 working archives

Les dossiers `work_l4v*` de CGI Lean v1.0.0 sont conservés ici, sans modifier leurs fichiers.
Leur nom reste un identifiant historique. Par exemple, `work_l4v31bis/controle_aveugle/GUIDE_v8.txt`
dans un relevé ancien désigne [ce guide](work_l4v31bis/controle_aveugle/GUIDE_v8.txt).
On ne réécrit pas les identifiants dans les relevés, les éditions scellées ou les sorties reproductibles.

Les scripts archivés qui exigent les anciens chemins se rejouent dans une copie temporaire.
Depuis la racine, `python3 -B tools/rules_archives_l4.py tools/rejeu_tests_l4.py`
exécute les tests Python historiques et le diagnostic v18 sans écrire dans l'archive.
`python3 -B tools/publication/controles.py --check` vérifie les sorties malgré le déplacement.
La CI vérifie aussi le [manifeste des fichiers déplacés](SHA256SUMS) ; les empreintes des éditions scellées ne changent pas.

The release v1.0.0 working folders are stored here with their files unchanged.
Older logs and sealed publications use the original folder names as stable identifiers.
Historical checks requiring the old layout run in a disposable copy, not in this archive.
