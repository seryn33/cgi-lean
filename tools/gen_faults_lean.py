"""Génère CgiLean/F : défauts prouvés (avec théorème) et défauts mécaniques (données, jamais marqués prouvés)."""
import json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from corpus import ROOT, key_of
from refs import norm
F = [f for f in json.load(open(ROOT/"data/faults_final.json")) if f["screen"] != "rejete"]  # défauts rejetés en lecture ou par LEGI : hors couche F; R = json.load(open(ROOT/"data/refs.json"))
def s(x): return json.dumps(x or "", ensure_ascii=False)
def variants(d):
    n = norm(d); return sorted({key_of(n), key_of(n.replace("-", ""))})
d = ROOT/"CgiLean/F"; d.mkdir(parents=True, exist_ok=True)
for p in d.glob("*.lean"): p.unlink()
proved = [f for f in F if f["basis"] == "proved"]
mech = [f for f in F if f["basis"] != "proved"]
CH = 150; names = []
for i in range(0, len(proved), CH):
    ch = proved[i:i+CH]; nm = f"Proved{i//CH:02d}"; names.append(nm)
    lits = []
    for f in ch:
        r = f"some {{ srcCode := .{f['code']}, src := {key_of(f['stem'])}, tgtCode := .{f['target_code']}, tgts := {variants(f['target'])}, words := {s(f['quote'])} }}"
        lits.append(f"  {{ id := {s(f['id'])}, kind := {s(f['kind'])}, basis := .proved, code := .{f['code']}, article := {s(f['article'])}, quote := {s(f['quote'])},\n    ref := {r} }}")
    (d/f"{nm}.lean").write_text("import CgiLean.R.Idx\nset_option maxRecDepth 200000\nnamespace CgiLean.F." + nm + "\nopen CgiLean CgiLean.R\n"
        "def faults : List Fault := [\n" + ",\n".join(lits) + "]\n"
        "/-- Chaque défaut de cette liste est prouvé par le noyau sur la structure lue (renvoi sans cible en vigueur). -/\n"
        "theorem all_proved : faults.all (fun f => f.basis == .proved && refFaultHolds idx ali f) = true := by decide +kernel\n"
        f"end CgiLean.F.{nm}\n")
lits = [f"  {{ id := {s(f['id'])}, kind := {s(f['kind'])}, basis := .{f['basis']}, code := .{f['code']}, article := {s(f['article'])}, quote := {s(f.get('quote'))}, ref := none }}" for f in mech]
(d/"Mechanical.lean").write_text("import CgiLean.Kernel.Basic\nset_option maxRecDepth 200000\nnamespace CgiLean.F.Mechanical\nopen CgiLean\n"
    "def faults : List Fault := [\n" + ",\n".join(lits) + "]\n"
    "/-- ENF-07 : aucun défaut mécanique ou de lecture n'est marqué prouvé. -/\n"
    "theorem none_marked_proved : faults.all (fun f => f.basis != .proved) = true := by decide +kernel\n"
    "end CgiLean.F.Mechanical\n")
(d/"All.lean").write_text("\n".join(f"import CgiLean.F.{n}" for n in names + ["Mechanical"]) + "\n")
top = (ROOT/"CgiLean.lean").read_text()
if "CgiLean.F.All" not in top: (ROOT/"CgiLean.lean").write_text(top + "import CgiLean.F.All\n")
print(len(proved), "défauts prouvés en", len(names), "modules ;", len(mech), "mécaniques")
