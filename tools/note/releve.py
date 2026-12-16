"""Conserver une attestation locale compacte et vérifiable du build et de l'audit."""
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[2]
SORTIE = ROOT / "tools/note/verification.json"


def empreinte():
    h = sha256()
    fichiers = sorted((ROOT / "CgiLean").rglob("*.lean"))
    for nom in ("CgiLean.lean", "lean-toolchain", "lakefile.toml", "lake-manifest.json",
                "tools/audit.sh", "tools/mutation.sh"):
        fichiers.append(ROOT / nom)
    for p in fichiers:
        h.update(p.relative_to(ROOT).as_posix().encode() + b"\0" + sha256(p.read_bytes()).digest())
    return h.hexdigest()


def controle_catalogue():
    noms = [r["theoreme"] for r in json.loads((ROOT / "catalogue/defauts.json").read_bytes())]
    with TemporaryDirectory(dir=ROOT / ".lake") as tmp:
        fichier = Path(tmp) / "verification.lean"
        fichier.write_text("import CgiLean\n" + "".join(f"#print axioms {n}\n" for n in noms))
        sortie = subprocess.check_output(["lake", "env", "lean", fichier], cwd=ROOT, text=True)
    lignes = re.findall(r"^'([^']+)' depends on axioms: \[([^\]]+)\]$", sortie, re.M)
    if [n for n, _ in lignes] != noms or len(set(noms)) != len(noms):
        raise ValueError("Réponses du noyau à vérifier")
    profils = {tuple(sorted(v.split(", "))) for _, v in lignes}
    if len(profils) != 1:
        raise ValueError("Les déclarations du catalogue ne partagent plus un même profil")
    return dict(nombre=len(lignes), axiomes=list(profils.pop()),
                sha256=sha256(sortie.encode()).hexdigest())


def relever():
    def lancer(*cmd):
        return subprocess.check_output(cmd, cwd=ROOT, text=True).splitlines()

    build = lancer("lake", "build")[-1]
    audit = lancer("bash", "tools/audit.sh")
    mutations = lancer("bash", "tools/mutation.sh")[-1]
    if audit[-1] != "AUDIT OK" or not re.fullmatch(r"Build completed successfully \(\d+ jobs\)\.", build):
        raise ValueError("Build ou audit incomplet")
    return dict(sha256_sources=empreinte(), build=build, catalogue=controle_catalogue(),
                audit=[" ".join(l.split()) for l in audit], mutations=mutations)


def calculer():
    v = json.loads(SORTIE.read_bytes())
    if empreinte() != v["sha256_sources"]:
        raise ValueError("Sources modifiées, relancer python3 tools/note/releve.py")
    audit = v["audit"]
    valeurs = {l.split(":")[0]: int(l.split()[-1]) for l in audit[:4]}
    declarations = sum(len(re.findall(rb"^theorem ", p.read_bytes(), re.M))
                       for p in (ROOT / "CgiLean").rglob("*.lean"))
    if (declarations != valeurs["théorèmes"] or audit[-1] != "AUDIT OK"
            or any(v for k, v in valeurs.items() if k != "théorèmes")
            or any(re.search("sorryAx|ofReduceBool|trustCompiler", l) for l in audit)):
        raise ValueError("Désaccord avec l’audit")
    temoins = [l for l in audit if l.startswith("1 'CgiLean.")]
    axiomes = sorted({a for l in temoins if "[" in l for a in l.split("[")[1][:-1].split(", ")})
    if (v["catalogue"]["axiomes"] != axiomes or v["catalogue"]["nombre"]
            != len(json.loads((ROOT / "catalogue/defauts.json").read_bytes()))):
        raise ValueError("Relevé des dépendances du catalogue à actualiser")
    tests = json.loads((ROOT / "results/mutation_results.json").read_bytes())
    attendus = sum(t["got"] == t["expected"] for t in tests)
    if (attendus != len(tests) or not all(t["as_expected"] for t in tests)
            or v["mutations"] != f"{attendus} / {len(tests)} conformes"):
        raise ValueError("Mutations incohérentes")
    return dict(chaine=(ROOT / "lean-toolchain").read_text().strip(),
                taches=int(re.search(r"\d+", v["build"])[0]), theoremes=declarations,
                audit=audit[-1], sorry=valeurs["sorry/admit"], natif=valeurs["native_decide"],
                declarations=valeurs["axiom/unsafe/implemented_by/extern"],
                temoins=len(temoins), axiomes=axiomes, catalogue=v["catalogue"]["nombre"],
                mutations=len(tests), conformes=attendus,
                alteres=sum(t["expected"] == "fail" for t in tests),
                intacts=sum(t["expected"] == "pass" for t in tests))


if __name__ == "__main__":
    SORTIE.write_text(json.dumps(relever(), ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(calculer())
