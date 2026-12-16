#!/bin/bash
# ENF-03 : tests de mutation. Chaque mutant doit faire échouer la vérification, chaque témoin doit passer.
export PATH=$HOME/.elan/bin:$PATH
cd "$(dirname "$0")/.." || exit 1
# Un seul environnement Lake, un processus Lean isolé par test.
exec lake env python3 - <<'P'
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory

s = Path("CgiLean/R/Cgi000.lean").read_text()
b = Path("CgiLean/S/Cgi/B000.lean").read_text()
a = Path("CgiLean/S/Cgi/All.lean").read_text()
cases = [
    ("temoin_renvois", "pass", "ctl_r", s),
    ("temoin_tranche", "pass", "ctl_b", b),
    ("temoin_index_complet", "pass", "ctl_a", a),
]
# M1 : un renvoi « ok » vise une clé inexistante (désignation suivie de « ~ »)
m=re.search(r"tgts := \[(\d+)\]", s); k=int(m.group(1))
cases.append(("M1_renvoi_vers_cle_inexistante", "fail", "m1",
              s.replace(m.group(0), f"tgts := [{k*256+126}]",1)))
# M2 : un renvoi « missing » vise une clé qui existe (celle d'un renvoi ok)
i=s.index("def missing"); mm=re.search(r"tgts := \[([\d, ]+)\]", s[i:])
cases.append(("M2_renvoi_casse_vers_article_existant", "fail", "m2",
              s[:i]+s[i:].replace(mm.group(0), f"tgts := [{k}]",1)))
# M3 : un article de la tranche marqué abrogé
cases.append(("M3_article_abroge_dans_tranche", "fail", "m3",
              b.replace("status := .inForce","status := .repealedMention",1)))
# M4 : deux articles de la tranche échangés (ordre strict rompu)
arts=re.findall(r"  \{ code := .*?\} \}", b, re.S)
b2=b.replace(arts[0],"@@0@@",1).replace(arts[1],arts[0],1).replace("@@0@@",arts[1],1)
cases.append(("M4_ordre_des_cles_rompu", "fail", "m4", b2))
# M5 : un article dont la clé est absente de l'index (clé + 1)
m5=re.search(r"key := (\d+)", b)
cases.append(("M5_article_hors_index", "fail", "m5",
              b.replace(m5.group(0), f"key := {int(m5.group(1))*256+126}",1)))
# M6 : index complet avec une tranche en moins (taille différente)
cases.append(("M6_index_complet_tranche_manquante", "fail", "m6",
              a.replace("B000.arts ++ ","",1)))
# M7 : désignation dupliquée (clé d'un article recopiée sur le suivant)
keys=re.findall(r"key := (\d+)", b)
cases.append(("M7_designation_dupliquee", "fail", "m7",
              b.replace(f"key := {keys[1]}", f"key := {keys[0]}",1)))

def check(case):
    name, expected, suffix, text = case
    source = Path(directory) / f"mut_{suffix}.lean"
    source.write_text(text)
    result = subprocess.run(["lean", str(source)], stdout=subprocess.DEVNULL,
                            stderr=subprocess.STDOUT)
    got = "pass" if result.returncode == 0 else "fail"
    return dict(mutant=name, expected=expected, got=got, as_expected=got == expected)

# map restitue les résultats dans l'ordre des cas, même si les durées diffèrent.
with TemporaryDirectory(prefix="cgi-mut-") as directory, ThreadPoolExecutor(max_workers=4) as pool:
    rows = list(pool.map(check, cases))
for row in rows:
    print("{mutant} expected={expected} got={got}".format(**row))
lines = [json.dumps(row, separators=(",", ":")) for row in rows]
Path("results/mutation_results.json").write_text("[\n" + "\n,\n".join(lines) + "\n]\n")
print(sum(row["as_expected"] for row in rows), "/", len(rows), "conformes")
P
