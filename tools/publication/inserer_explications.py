#!/usr/bin/env python3
"""Importer ensemble les explications et le contrôle de l’échantillon Légifrance.

CSV UTF-8 séparés par des virgules. Les mots sont les groupes séparés par
des espaces contenant une lettre ou un chiffre. Dates au format AAAA-MM-JJ.
"""
import argparse
import csv
from datetime import date
import json
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
if not __package__:
    sys.path.insert(0, str(ROOT))
from tools.publication.scan import chercher

NB_EXPLICATIONS = 20
NB_CONTROLES = 30
SEUIL = 28
EXPLICATIONS = ("id", "texte_fr", "resume_en", "date_verification")
CONTROLES = ("id", "verdict", "remarque")
ECHANTILLON = "catalogue/echantillon.csv"
INTERDIT = re.compile(r"\u2014|\b(?:prem[i]er|fir[s]t)\b", re.I)


def chemins(root):
    dossier = root / "docs/publication"
    return dossier / "explications.csv", dossier / "controles_legifrance.csv"


def lire(source, champs, nombre, autorises):
    nom = "Explications" if champs == EXPLICATIONS else "Contrôles"
    lignes = []
    vus = set()
    with source.open(encoding="utf-8-sig", newline="") as flux:
        lecteur = csv.reader(flux, strict=True)
        if next(lecteur, None) != list(champs):
            raise ValueError(f"{nom}, en-tête attendu {','.join(champs)}")
        for valeurs in lecteur:
            repere = f"{nom}, ligne {lecteur.line_num}"
            if len(valeurs) != len(champs):
                raise ValueError(f"{repere}, nombre de colonnes invalide")
            ligne = dict(zip(champs, valeurs))
            ident = ligne["id"]
            if ident not in autorises or ident in vus:
                raise ValueError(f"{repere}, identifiant inconnu ou répété")
            vus.add(ident)
            for cle, valeur in ligne.items():
                if not valeur.strip() or INTERDIT.search(valeur) or "\x00" in valeur:
                    raise ValueError(f"{repere}, champ {cle} vide ou interdit")
                if chercher(valeur.encode()):
                    raise ValueError(f"{repere}, donnée sensible dans {cle}")
            if champs == EXPLICATIONS:
                mots = sum(any(c.isalnum() for c in mot) for mot in ligne["texte_fr"].split())
                if not 60 <= mots <= 120:
                    raise ValueError(f"{repere}, texte français de 60 à 120 mots attendu ({mots})")
                jour = ligne["date_verification"]
                try:
                    verification = date.fromisoformat(jour)
                except ValueError:
                    raise ValueError(f"{repere}, date invalide") from None
                if verification.isoformat() != jour or verification > date.today():
                    raise ValueError(f"{repere}, date future ou format différent de AAAA-MM-JJ")
            elif ligne["verdict"] not in ("conforme", "douteux", "faux"):
                raise ValueError(f"{repere}, verdict inconnu")
            lignes.append(ligne)
    if len(lignes) != nombre:
        raise ValueError(f"{nom}, {nombre} lignes attendues ({len(lignes)} reçues)")
    return lignes


def valider(explications, controles, root=ROOT):
    catalogue = json.loads((root / "catalogue/defauts.json").read_bytes())
    ids = {fiche["id"] for fiche in catalogue}
    with (root / ECHANTILLON).open(encoding="utf-8-sig", newline="") as flux:
        echantillon = [r["id"] for r in csv.DictReader(flux, strict=True)]
    selection = set(echantillon)
    if len(ids) != len(catalogue) or len(echantillon) != NB_CONTROLES or len(selection) != NB_CONTROLES or not selection <= ids:
        raise ValueError("Échantillon de référence ou catalogue incohérent")
    textes = lire(explications, EXPLICATIONS, NB_EXPLICATIONS, ids)
    revue = lire(controles, CONTROLES, NB_CONTROLES, selection)
    revue.sort(key=lambda r: echantillon.index(r["id"]))
    ecarts = [r for r in revue if r["verdict"] != "conforme"]
    conformes = len(revue) - len(ecarts)
    return dict(explications=textes, controles=revue, conformes=conformes,
                seuil_atteint=conformes >= SEUIL, ecarts=ecarts)


def charger(root=ROOT):
    """Retourner None si la revue est en attente. Refuser toute paire incomplète."""
    fichiers = chemins(root)
    if not any(f.exists() for f in fichiers):
        return None
    if not all(f.is_file() for f in fichiers):
        raise ValueError("Les deux CSV de relecture sont requis ensemble")
    return valider(*fichiers, root=root)


def sorties(root):
    yield from chemins(root)
    for nom in ("README.md", "README.en.md", "CHANGELOG.md", "CITATION.cff",
                "docs/DEMARRAGE.md", "docs/GETTING-STARTED.md",
                "tools/note/mesures.json", "docs/note/chiffres.json",
                "docs/publication/NOTE.sha256"):
        yield root / nom
    for base in ("note/NOTE-METHODOLOGIQUE", "note/METHODOLOGY-SUMMARY",
                 "echantillon/ECHANTILLON-30", "publication/CHECKLIST-GO-NOGO"):
        for suffixe in (".html", ".pdf"):
            yield root / "docs" / (base + suffixe)


def inserer(explications, controles, root=ROOT):
    bilan = valider(explications, controles, root)
    script = root / "tools/publication/regenerer.sh"
    if not script.is_file():
        raise ValueError("Import réservé au dépôt de préparation")
    if any(f.resolve().is_relative_to((root / "tests").resolve()) for f in (explications, controles)):
        raise ValueError("Import de données de test interdit")
    if any(f.is_symlink() or not f.resolve().is_relative_to(root.resolve()) for f in sorties(root)):
        raise ValueError("Sortie symbolique ou extérieure au dépôt")
    sauvegarde = {f: f.read_bytes() if f.exists() else None for f in sorties(root)}
    try:
        # Réécrire les lignes validées, sans rouvrir les sources fournies.
        for cible, champs, cle in zip(chemins(root), (EXPLICATIONS, CONTROLES), ("explications", "controles")):
            with cible.open("w", encoding="utf-8", newline="") as flux:
                table = csv.DictWriter(flux, fieldnames=champs, lineterminator="\n")
                table.writeheader()
                table.writerows(bilan[cle])
        subprocess.run(["bash", str(script)], cwd=root, check=True)
        if charger(root) != bilan:
            raise ValueError("CSV modifiés pendant la génération")
    except BaseException:
        for fichier, avant in sauvegarde.items():
            if avant is None:
                fichier.unlink(missing_ok=True)
            elif not fichier.exists() or fichier.read_bytes() != avant:
                fichier.write_bytes(avant)
        raise
    return bilan


def main(args=None, root=ROOT):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("explications", nargs="?", type=Path)
    parser.add_argument("controles", nargs="?", type=Path)
    parser.add_argument("--check", action="store_true", help="Valider sans écrire ni régénérer")
    options = parser.parse_args(args)
    if bool(options.explications) != bool(options.controles):
        parser.error("Indiquer les deux CSV ensemble")
    try:
        if not options.explications:
            bilan = charger(root)
        elif options.check:
            bilan = valider(options.explications, options.controles, root)
        else:
            bilan = inserer(options.explications, options.controles, root)
    except subprocess.CalledProcessError as exc:
        print(f"Échec de la génération (code {exc.returncode}), fichiers restaurés.", file=sys.stderr)
        return 2
    except OSError as exc:
        print(f"Erreur de fichier ({exc.strerror}).", file=sys.stderr)
        return 2
    except (ValueError, csv.Error, KeyError) as exc:
        print(f"Échec de la relecture. {exc}", file=sys.stderr)
        return 2
    if bilan is None:
        print("Explications et contrôles Légifrance en attente.")
        return 0
    statut = "atteint" if bilan["seuil_atteint"] else "non atteint"
    print(f"{len(bilan['explications'])} explications. {bilan['conformes']}/{NB_CONTROLES} conformes, "
          f"seuil de {SEUIL}/{NB_CONTROLES} {statut}.")
    for ligne in bilan["ecarts"]:
        print(f"{ligne['id']} ({ligne['verdict']}) {ligne['remarque']}")
    return 0 if bilan["seuil_atteint"] else 1


if __name__ == "__main__":
    sys.exit(main())
