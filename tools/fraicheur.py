"""Rejeu local des défauts sur deux états LEGI, sans toucher aux sorties historiques."""
import argparse
from collections import Counter
import hashlib
import json
import re
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time

from corpus import CODES, ROOT, key_of
from diff_fraicheur import comparer, csv_diff, resume, page, verifier_cas
import legi
from legi_increments import charger
from legi_reader import en_vigueur
from refs import norm
import second_check

DEPART = "2026-11-08T14:00:00"
SCRIPTS = ("corpus refs subdiv faults log legi_check legi_reader verdicts "
           "finalize_faults gen_lean gen_faults_lean export").split()


def lire(path):
    return json.loads(path.read_text(encoding="utf-8"))


def ecrire(path, data, indent=None):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=indent) + "\n", encoding="utf-8")


def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def espace(path):
    libre = shutil.disk_usage(path).free
    if libre < 25 * 1024**3:
        raise RuntimeError(f"Seuil de 25 Gio atteint, {libre} octets disponibles")
    return libre


def actives(versions, date):
    return {(c, k): max(vs, key=lambda v: (v["debut"], v["id"]))
            for c, par_num in versions.items() for k, lignes in par_num.items()
            if (vs := [v for v in lignes if en_vigueur(v, date)])}


def corpus(versions, horodatage):
    codes = [c[0] for c in CODES]
    index = {v: k for k, v in second_check.CID.items()}
    actifs = actives(versions, horodatage[:10])
    articles = []
    for c, k in sorted(actifs, key=lambda x: (codes.index(x[0]), x[1])):
        v = actifs[c, k]
        liens = [[index[l["cid"]], norm(l["num"])] for l in v["liens"]
                 if l["type"] == "CITATION" and l["sens"] == "source"
                 and l["cid"] in index and l["num"]]
        articles.append(dict(code=c, stem=k, title=v["num"], key=key_of(k),
                             source_id=v["id"], path=v["path"], sha256=v["sha256"],
                             status="inForce", body=v["texte"], citations=liens))
    return dict(codes=codes, articles=articles, fraicheur=horodatage)


def identites(lignes):
    """Le rang est local à un même signal dans un article, jamais global au code."""
    rang = Counter()
    for f in lignes:
        detail = f.get("target") or f.get("date") or f.get("subdiv") or f.get("gap") or f.get("quote")
        cle = json.dumps([f["kind"], f["code"], norm(f["article"]), f.get("target_code"), detail],
                         ensure_ascii=False)
        rang[cle] += 1
        yield f, f"{cle}#{rang[cle]}"


def identifier(lignes, historique):
    for f, cle in identites(lignes):
        ancien = historique.get(cle)
        digest = hashlib.sha256(cle.encode()).hexdigest()[:16]
        f["id_historique"] = ancien
        f["id"] = ancien or f"{f['kind']}-{digest}"


def preparer(root, versions, horodatage):
    data = root / "data"
    (root / "tools").mkdir(exist_ok=True)
    for name in SCRIPTS:
        shutil.copyfile(ROOT / "tools" / f"{name}.py", root / "tools" / f"{name}.py")
    shutil.copyfile(ROOT / "data/verdicts_lecture1.jsonl", data / "verdicts_lecture1.jsonl")
    d = corpus(versions, horodatage)
    ecrire(data / "corpus.json", d)
    for etape in ("refs", "subdiv", "faults", "log"):
        lancer(root, etape)
    historique = {cle: f["id"] for f, cle in identites(lire(ROOT / "data/faults_final.json"))}
    sources = {(a["code"], a["stem"]): a for a in d["articles"]}
    for nom in ("faults", "log_faults"):
        fichier = data / f"{nom}.json"
        lignes = lire(fichier)
        identifier(lignes, historique)
        for f in lignes:
            a = sources[f["code"], f["stem"]]
            f["path"] = a["path"]
            f["url"] = f"https://www.legifrance.gouv.fr/codes/article_lc/{a['source_id']}/{horodatage[:10]}"
        ecrire(fichier, lignes)
    for etape in ("legi_check", "verdicts"):
        lancer(root, etape)


def lancer(root, nom, *args):
    espace(root)
    subprocess.run([sys.executable, "-B", f"tools/{nom}.py", *args], cwd=root, check=True)


def relire(root, fichiers, horodatage):
    data = root / "data"
    data.mkdir(parents=True)
    date = horodatage[:10]
    n, _ = legi.extract(Path("."), sorted(fichiers.items()), data / "legi_articles.json", 8)
    versions = lire(data / "legi_articles.json")
    preparer(root, versions, horodatage)
    second_check.main(Path("."), root=root, xml=fichiers, date=date)
    lancer(root, "finalize_faults")
    actifs = actives(versions, date)
    lignes = lire(data / "faults_final.json")
    preuves = lire(data / "legi_evidence.json")
    controles = [json.loads(x) for x in (data / "second_check.jsonl").read_text().splitlines()]
    par_id = {x["id"]: x for x in controles}
    for f in lignes:
        src = actifs[f["code"], f["stem"]]
        f.update(source_id=src["id"], date_effet=src["debut"], source_sha256=src["sha256"])
        # L'extrait de contexte peut être abrégé. La citation contrôlée reste intégrale.
        if f.get("context"):
            f["context"] = re.sub(r"\b(?:premier[s]?|first)\b|\u2014", "[…]", f["context"], flags=re.I)
        if f["kind"] in ("REF-01", "HIE-01"):
            ev = preuves[f["id"]]
            if not ev["quote_in_official_text"] or ev["source_id"] != src["id"]:
                raise ValueError(f"Citation absente du XML {src['id']}")
            if f["screen"] == "confirme_double" and par_id[f["id"]]["source_id"] != src["id"]:
                raise ValueError(f"Sources divergentes pour {f['id']}")
    if len(set(f["id"] for f in lignes)) != len(lignes):
        raise ValueError("Identifiants de défauts dupliqués")
    ecrire(data / "faults_final.json", lignes)
    index = {(c, k): {v["id"]: v for v in vs}
             for c, articles in versions.items() for k, vs in articles.items()}
    bilan = dict(fraicheur=horodatage, xml=len(fichiers), versions=n, articles=len(actifs),
                 renvois=len(lire(data / "refs.json")), candidats=len(lignes),
                 confirmes=sum(f["screen"].startswith("confirme") for f in lignes),
                 confirmes_prouves=sum(f["screen"].startswith("confirme") and f["basis"] == "proved"
                                       for f in lignes),
                 verdicts=Counter(f["screen"] for f in lignes),
                 accords=sum(x["agree"] for x in controles), controles=len(controles),
                 doublons=[dict(code=c, article=k, retenue=actifs[c, k]["id"], versions=ids)
                           for (c, k), vs in index.items()
                           if len(ids := [v["id"] for v in vs.values() if en_vigueur(v, date)]) > 1])
    print("Bilan", bilan, flush=True)
    return dict(date=date, fraicheur=horodatage, actifs=actifs, versions=index, bilan=bilan,
                defauts={x["id"]: x for x in lignes}, controles=controles, preuves=preuves,
                couverture=lire(data / "legi_check.json"))


def preuves_lean(root, horodatage):
    lancer(root, "gen_lean")
    lancer(root, "gen_faults_lean")
    shutil.copytree(ROOT / "CgiLean/Kernel", root / "CgiLean/Kernel")
    for fichier in ("lean-toolchain", "lakefile.toml", "lake-manifest.json"):
        shutil.copyfile(ROOT / fichier, root / fichier)
    for p in (root / "CgiLean.lean", *(root / "CgiLean").rglob("*.lean")):
        contenu = p.read_text()
        if p.name == "Basic.lean":
            contenu = contenu.replace("chemin dans lexifina/france-law", "chemin relatif à legi/global")
        p.write_text(f"-- Fraîcheur LEGI {horodatage}\n" + contenu)
    espace(root)
    subprocess.run(["lake", "build"], cwd=root, check=True)
    dest = root / "results/lean"
    shutil.copytree(root / "CgiLean", dest / "CgiLean")
    for p in ("CgiLean.lean", "lean-toolchain", "lakefile.toml", "lake-manifest.json"):
        shutil.copyfile(root / p, dest / p)


def traces(avant, apres):
    # L'absence de correspondance avec le jeu france-law n'est pas une correction.
    anciens = lire(ROOT / "data/faults_final.json")
    historique = [dict(id=f["id"], verdict_historique=f["screen"],
                       verdict_initial=avant["defauts"].get(f["id"], {}).get("screen"),
                       verdict_final=apres["defauts"].get(f["id"], {}).get("screen"))
                  for f in anciens]
    changements = []
    for c, k in sorted(avant["actifs"].keys() | apres["actifs"].keys()):
        a, b = avant["actifs"].get((c, k)), apres["actifs"].get((c, k))
        if (a or {}).get("id") != (b or {}).get("id"):
            cloture = apres["versions"].get((c, k), {}).get(a["id"]) if a else None
            changements.append(dict(code=c, article=k, avant=resume(a), ancienne_version=resume(cloture),
                                     apres=resume(b)))
    return dict(fraicheur=apres["fraicheur"], initial=avant["bilan"], final=apres["bilan"],
                changements=changements, correspondance=historique)


def pipeline(dossier, sortie, empreintes=None):
    debut = time.monotonic()
    espace(ROOT)
    initial = {}
    suivi = {}
    final, manifeste = charger(dossier, apres_globale=initial.update, suivi=suivi)
    horodatage = manifeste["fraicheur"]
    suffixe = horodatage[:10].replace("-", "")
    print(f"Archives lues en {time.monotonic()-debut:.2f} s, état du {horodatage}", flush=True)
    with tempfile.TemporaryDirectory(dir=ROOT, prefix=".rejeu-") as tmp:
        travail = Path(tmp)
        avant = relire(travail / "base", initial, DEPART)
        root = travail / "actualise"
        apres = relire(root, final, horodatage)
        apres["suivi"] = suivi
        diff = comparer(avant, apres)
        verifier_cas(diff, avant, apres)
        print("Diff", diff["compteurs"], flush=True)
        lancer(root, "export", "--fraicheur", horodatage)
        preuves_lean(root, horodatage)
        lot = travail / "livraison"
        lot.mkdir()
        date = lot / f"fraicheur_{suffixe}"
        (root / "results").rename(date)
        (date / "index.html").write_text(page(diff, avant["bilan"], apres["bilan"]), encoding="utf-8")
        ecrire(date / "archives.json", manifeste, 2)
        ecrire(date / "bilan.json", traces(avant, apres), 2)
        for etat, nom in ((avant, "initial"), (apres, "final")):
            ecrire(date / f"controles_{nom}.json",
                   dict(fraicheur=horodatage, etat=etat["fraicheur"], couverture=etat["couverture"],
                        preuves=etat["preuves"], controle_xml=etat["controles"]), 2)
        ecrire(lot / f"diff_fraicheur_{suffixe}.json", diff, 2)
        csv_diff(lot / f"diff_fraicheur_{suffixe}.csv", diff["defauts"])
        espace(ROOT)
        sortie.mkdir(parents=True, exist_ok=True)
        for p in sorted(lot.iterdir()):
            if p.is_dir():
                shutil.copytree(p, sortie / p.name, dirs_exist_ok=True)
            else:
                shutil.copyfile(p, sortie / p.name)
        liste = []
        for p in sorted(lot.rglob("*")):
            if p.is_file():
                cible = sortie / p.relative_to(lot)
                valeur = sha(p)
                if valeur != sha(cible):
                    raise ValueError(f"Copie non conforme {cible}")
                liste.append(f"{valeur}  {p.relative_to(lot)}\n")
        if empreintes:
            empreintes.write_text("".join(liste), encoding="utf-8")
    print(f"Durée {time.monotonic()-debut:.2f} s, espace libre {espace(ROOT)/1024**3:.2f} Gio")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--legi", type=Path, default=Path.home() / "cgi-lean-data/legi")
    cli.add_argument("--sortie", type=Path, default=ROOT / "results")
    cli.add_argument("--empreintes", type=Path, help="Écrire la liste SHA-256 relative à la sortie")
    arguments = cli.parse_args()
    pipeline(arguments.legi, arguments.sortie, arguments.empreintes)
