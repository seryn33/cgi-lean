"""Générer T dans un dossier vide et recopier uniquement les modules modifiés."""
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]


def generer():
    with tempfile.TemporaryDirectory(dir=ROOT) as temp:
        t = Path(temp)
        for rep in ("CgiLean", "data", "tools"):
            (t / rep).mkdir()
        for nom in ("CgiLean.lean", "tools/gen_rules_lean.py", "tools/corpus.py",
                    "data/rules.json", "data/units.json"):
            shutil.copyfile(ROOT / nom, t / nom)
        subprocess.run([sys.executable, "-B", "tools/gen_rules_lean.py"], cwd=t, check=True)
        def modules(base):
            return {p.relative_to(base) for p in (base / "CgiLean/T").rglob("*.lean")}
        if modules(t) != modules(ROOT):
            raise ValueError("Liste de modules différente, vérifier le découpage")
        for nom in sorted(modules(t)):
            if (t / nom).read_bytes() != (ROOT / nom).read_bytes():
                shutil.copyfile(t / nom, ROOT / nom)


if __name__ == "__main__":
    generer()
