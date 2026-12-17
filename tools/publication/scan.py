#!/usr/bin/env python3
"""Recherche locale par motifs. Ne jamais reproduire une valeur dans le rapport."""
import argparse
from collections import Counter
import hashlib
import io
import os
from pathlib import Path
import re
import subprocess
import sys
import zipfile
import zlib

REGLES = {
    "AWS": rb"(?:AKIA|ASIA|AIDA|AROA|AIPA|ANPA|ANVA|ABIA|ACCA)[A-Z0-9]{16}(?![A-Za-z0-9])|(?i:aws[_-]?secret[_-]?access[_-]?key)\b[\s\"':=]+[A-Za-z0-9/+=]{40}",
    "GitHub": rb"(?:gh[pousr]_|github_pat_)[a-zA-Z0-9_]{20,}",
    "OpenAI": rb"sk-(?:(?:proj|svcacct|admin)-)?[A-Za-z0-9_-]{20,}",
    "Google": rb"AIza[0-9A-Za-z_-]{35}|ya29\.[\w.-]{16,}|GOCSPX-[\w-]{15,}",
    "PEM": rb"-----BEGIN (?:[A-Z0-9 ]+ )?PRIVATE KEY-----",
    "JWT": rb"eyJ[\w-]{5,}\.[\w-]{5,}\.[\w-]{5,}",
    "courriel": rb"(?<![\w.+-])[\w.+%-]{1,64}@[a-zA-Z0-9-]+(?:(?:\.[a-zA-Z0-9-]+)*\.[a-zA-Z]{2,}|(?<=@local))\b",
    "telephone": rb"(?:(?<![\w.])0[1-9]|(?<!\w)(?:\+|00)33[ .-]?(?:\(0\)[ .-]?)?[1-9])([ .-]?)\d{2}(?:\1\d{2}){3}(?!\w)|(?<!\w)\+(?!33)\d{1,3}[ .-]?(?:\(\d{2,4}\)|\d{1,4})(?:[ .-]?\d){6,10}(?!\w)",
    "chemin": rb"(?i:/(?:Users|home|workspace|private/tmp|private/var/folders)(?:/|\b)|(?<![\w-])/t[m]p/|[A-Z]:[\\/]+Users[\\/])",
    "agent": rb"(?i:(?<![a-z])(?:gr[o]k|cod[e]x|cla[u]de|d[o]t|herm[e]s|cas[u]s|chatg[p]t|s[a]m)(?![a-z]))",
    "Drive": rb"(?i:drive\.google\.com/(?:[^\s\"<>]*/)?(?:folders/|open\?id=)|(?:drive[_ -]?)?folder[_ -]?id[\"'\s:=]+|dossier[_ -]?drive[\"'\s:=]+)[\w-]{12,}",
    "interne": rb"(?i:pilote[ _-]?a[ /-]?b|cgi-lean-rel[a]is|(?:logs|prompts)/|[a-z0-9]+-report\.md)",
}
MOTIFS = {k: re.compile(v) for k, v in REGLES.items()}
# Filtres littéraux sur les gros tableaux de nombres et d'empreintes.
INDICES = {
    "AWS": (b"ak", b"as", b"ai", b"ar", b"an", b"ab", b"ac", b"aw"), "GitHub": (b"gh", b"github_pat_"), "OpenAI": (b"sk-",),
    "Google": (b"aiza", b"ya29.", b"gocspx-"), "PEM": (b"-----begin",),
    "JWT": (b"eyj",), "courriel": (b"@",), "chemin": (b"/us"+b"ers", b"/ho"+b"me", b"/work"+b"space", b"/t"+b"mp", b"/pri"+b"vate", b"\\users"),
    "Drive": (b"drive", b"folder"),
    "agent": (b"gr"+b"ok", b"cod"+b"ex", b"cla"+b"ude", b"do"+b"t", b"her"+b"mes",
              b"cas"+b"us", b"chatg"+b"pt", b"sa"+b"m"),
    "interne": (b"pilote", b"cgi-lean-", b"logs"+b"/", b"prompts"+b"/", b"-report.md"),
}


def chercher(data):
    compte = Counter()
    bas = data.lower()
    for nom, motif in MOTIFS.items():
        if nom in INDICES and not any(i in bas for i in INDICES[nom]):
            continue
        bloc = data
        if nom == "telephone":
            bloc = bloc.replace(b"\xc2\xa0", b" ").replace(b"\xe2\x80\xaf", b" ")
        if nom == "agent":
            # « i » majuscule pointé, racine française et trigramme du vocabulaire.
            bloc = bloc.replace(b"i_d" + b"ot_in_official", b"").replace(b"d" + b"ot\\u00e9", b"")
            bloc = bloc.replace(b"d" + b"ot\xc3\xa9", b"")
            bloc = re.sub(rb'"(?: ?d[o]t|s[a]m)": (?:8746|1350|19020),', b"", bloc)
        n = sum(1 for _ in motif.finditer(bloc))
        if n:
            compte[nom] = n
    return compte


def examiner(data):
    # Le flux brut (y compris les pages SQLite) et le contenu décompressé.
    total = chercher(data)
    if data.startswith(b"PK\x03\x04"):
        with zipfile.ZipFile(io.BytesIO(data)) as archive:
            for nom in archive.namelist():
                total.update(chercher(archive.read(nom)))
    elif data.startswith(b"PAR1") and data.endswith(b"PAR1"):
        import pyarrow as pa
        import pyarrow.parquet as pq
        for lot in pq.ParquetFile(io.BytesIO(data)).iter_batches(batch_size=2048):
            for colonne in lot.columns:
                if colonne.type in (pa.string(), pa.large_string(), pa.binary(), pa.large_binary()):
                    total.update(chercher(b"\n".join(
                        v if isinstance(v, bytes) else v.encode() for v in colonne.to_pylist() if v)))
    elif data.startswith(b"%PDF-"):
        for stream in re.findall(rb"stream\r?\n(.*?)\r?\n?endstream", data, re.S):
            try:
                contenu = zlib.decompress(stream)
                if contenu.startswith(b"\x00\x01\x00\x00"):
                    # Contact public hérité dans la licence des fontes TrueType DejaVu.
                    # L’exception ne couvre ni le texte du document ni d’autres occurrences.
                    contenu = re.sub(rb"contact: fonts at gnome d[o]t[ \n]org\.",
                                     b"contact public de la fonte", contenu)
                total.update(chercher(contenu))
            except zlib.error:
                pass  # flux non Flate, déjà contrôlé en brut
    return total


def fichiers(racine, stats):
    for dossier, dirs, noms in os.walk(racine, onerror=erreur):
        for nom in sorted(dirs + noms):
            chemin = Path(dossier, nom)
            relatif = chemin.relative_to(racine).as_posix()
            if nom in (".git", ".lake", ".venv", "__pycache__"):
                if nom in dirs:
                    dirs.remove(nom)
                continue
            if chemin.is_symlink():
                raise ValueError(f"Lien symbolique interdit dans la livraison ({relatif})")
            if nom in dirs:
                continue
            stats["fichiers"] += 1
            if alerte := chercher(relatif.encode()):
                relatif = "nom-" + hashlib.sha256(relatif.encode()).hexdigest()[:16]
                yield relatif, alerte
            yield relatif, examiner(chemin.read_bytes())


def erreur(exc):
    raise exc


def historique(racine, reference, stats, courriel=None):
    """Lire chaque objet atteignable une fois, y compris les suppressions et les fusions."""
    git = ["git", "-C", str(racine), "--no-replace-objects"]
    oid = subprocess.check_output(git + ["rev-parse", "--verify", "--end-of-options",
                                         reference + "^{commit}"], text=True).strip()
    if subprocess.check_output(git + ["rev-parse", "--is-shallow-repository"]).strip() != b"false":
        raise ValueError("Historique incomplet")
    with subprocess.Popen(git + ["rev-list", "--objects", "--no-object-names", oid],
                          stdout=subprocess.PIPE) as liste, subprocess.Popen(
            git + ["cat-file", "--batch"], stdin=liste.stdout, stdout=subprocess.PIPE) as objets:
        liste.stdout.close()
        for ligne in objets.stdout:
            cle, sorte, taille = ligne.split()
            data = objets.stdout.read(int(taille))
            if len(data) != int(taille) or objets.stdout.read(1) != b"\n":
                raise ValueError("Objet Git tronqué")
            stats[sorte.decode()] += 1
            if courriel and sorte == b"commit":
                entete, sep, message = data.partition(b"\n\n")
                entete = re.sub(rb"^((?:author|committer) [^<\n]+)<" + re.escape(courriel.encode())
                                + rb">(?= \d+ [+-]\d{4}$)", rb"\1<>", entete, flags=re.M)
                data = entete + sep + message
            if sorte == b"tree":
                # Les identifiants sont binaires. Conserver tous les noms.
                data = re.sub(rb"\x00.{%d}" % (len(cle) // 2), b"\n", data, flags=re.S)
            yield sorte.decode() + " " + cle.decode(), examiner(data)
        if objets.wait() or liste.wait():
            raise ValueError("Lecture Git incomplète")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--arbre", type=Path, default=Path.cwd())
    parser.add_argument("--historique", metavar="REV", help="Examiner les objets Git au lieu des fichiers")
    parser.add_argument("--rapport", type=Path)
    parser.add_argument("--courriel-public", help="adresse approuvée uniquement dans les deux en-têtes Git")
    args = parser.parse_args()
    root = args.arbre.resolve(strict=True)
    stats, total, lignes = Counter(), Counter(), []
    source = (historique(root, args.historique, stats, args.courriel_public) if args.historique else fichiers(root, stats))
    for identifiant, compte in source:
        if compte:
            lignes.append(f"{identifiant}\t{detail(compte)}")
            total.update(compte)
    if not stats:
        raise ValueError("Périmètre vide")
    texte = "\n".join(["Historique Git" if args.historique else "Arbre de publication",
                       "Examinés " + detail(stats), "Motifs " + ", ".join(REGLES),
                       f"Alertes non justifiées {total.total()}", detail(total), *lignes]) + "\n"
    if args.rapport:
        args.rapport.write_text(texte, encoding="utf-8")
    print(texte, end="")
    return int(bool(total))


def detail(compte):
    return " ".join(f"{k}={compte[k]}" for k in sorted(compte))


if __name__ == "__main__":
    sys.exit(main())
