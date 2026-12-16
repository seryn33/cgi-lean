"""Mesurer le projet Lean de la racine sans les expériences de développement."""
from collections import Counter
import json
from pathlib import Path
import re


def mesurer(root):
    couches, preuves = Counter(), Counter()
    sorry = natif = 0
    sources = root / "CgiLean"
    for chemin in sorted(sources.rglob("*.lean")):
        texte = chemin.read_text(encoding="utf-8")
        couche = chemin.relative_to(sources).parts[0]
        couches[couche] += 1
        preuves[couche] += len(re.findall(r"^theorem ", texte, re.M))
        sorry += len(re.findall(r"(?<!`)\bsorry\b(?!`)", texte))
        natif += len(re.findall(r"(?<![`\w])native_decide(?!`)", texte))
    return dict(lean_toolchain=(root / "lean-toolchain").read_text().strip(),
                lean_files=sum(couches.values()), lean_files_by_layer=couches,
                theorems=sum(preuves.values()), theorems_by_layer=preuves,
                sorry=sorry, native_decide=natif)


if __name__ == "__main__":
    racine = Path(__file__).resolve().parents[1]
    stats = mesurer(racine)
    (racine / "results/build_stats.json").write_text(json.dumps(stats, indent=2) + "\n")
    print(stats)
