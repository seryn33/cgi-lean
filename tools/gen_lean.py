"""Génère les couches Lean S (structure) et R (renvois) à partir de data/corpus.json et data/refs.json."""
import json, pathlib, shutil, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from corpus import ROOT, key_of
from refs import norm
D = json.load(open(ROOT / "data/corpus.json")); R = json.load(open(ROOT / "data/refs.json"))
CODES = D["codes"]; MOD = {c: c.capitalize() for c in CODES}
BUCKET, RCHUNK = 200, 150
def s(x): return json.dumps(x, ensure_ascii=False)
def tree(keys):
    if not keys: return ".leaf"
    m = len(keys) // 2
    return f"(.node {tree(keys[:m])} {keys[m]} {tree(keys[m+1:])})"
def variants(stem_or_des, title=None):
    out = set()
    for f in filter(None, [stem_or_des, title]):
        n = norm(f); out.add(n); out.add(n.replace("-", ""))
    return sorted(key_of(v) for v in out)

source = "LEGI " + D["fraicheur"] if "fraicheur" in D else "france-law " + D["france_law_commit"][:10]
min_key = "minKey" if "fraicheur" in D else "firstKey"
base = ROOT / "CgiLean"
for sub in ("S", "R"):
    shutil.rmtree(base / sub, ignore_errors=True)
stats = dict(modules=0, art_theorems=0, ref_theorems=0)
for c in CODES:
    arts = sorted([a for a in D["articles"] if a["code"] == c], key=lambda a: a["key"])
    d = base / "S" / MOD[c]; d.mkdir(parents=True, exist_ok=True)
    keys = [a["key"] for a in arts]
    assert len(set(keys)) == len(keys)
    alias = sorted({k for a in arts for k in variants(a["stem"], a["title"])})
    (d / "Index.lean").write_text(
        f"import CgiLean.Kernel.Basic\n/-! Index généré : {len(keys)} articles de `{c}` ({source}). -/\n"
        f"set_option maxRecDepth 200000\nnamespace CgiLean.S.{MOD[c]}\nopen CgiLean\n"
        f"/-- Clés des articles en vigueur. -/\ndef index : Tree :=\n  {tree(keys)}\n"
        f"/-- Clés de toutes les écritures admises (désignation du fichier, titre, sans tirets). -/\ndef aliases : Tree :=\n  {tree(alias)}\n"
        f"theorem index_ordered : (index.ordered && aliases.ordered) = true := by decide +kernel\n"
        f"theorem index_size : index.size = {len(keys)} := by decide +kernel\nend CgiLean.S.{MOD[c]}\n")
    names = []
    for i in range(0, len(arts), BUCKET):
        b = arts[i:i+BUCKET]; nm = f"B{i//BUCKET:03d}"; names.append(nm)
        lines = ",\n".join(f"  {{ code := .{c}, desig := {s(a['title'] or a['stem'])}, key := {a['key']}, status := .{a['status']},\n    src := {{ path := {s(a['path'])}, sha256 := {s(a['sha256'])} }} }}" for a in b)
        (d / f"{nm}.lean").write_text(
            f"import CgiLean.S.{MOD[c]}.Index\nset_option maxRecDepth 200000\nnamespace CgiLean.S.{MOD[c]}.{nm}\nopen CgiLean\n"
            f"def arts : List Art := [\n{lines}]\n"
            f"/-- Chaque article de cette tranche figure à l'index, en vigueur, et les clés sont strictement croissantes. -/\n"
            f"theorem in_index : (arts.all (fun a => index.mem a.key && a.status == .inForce) && strictSorted (arts.map (·.key))) = true := by decide +kernel\n"
            f"def {min_key} : Nat := {b[0]['key']}\ndef lastKey : Nat := {b[-1]['key']}\nend CgiLean.S.{MOD[c]}.{nm}\n")
        stats["modules"] += 1; stats["art_theorems"] += 1
    imps = "\n".join(f"import CgiLean.S.{MOD[c]}.{n}" for n in names)
    allx = " ++ ".join(f"{n}.arts" for n in names)
    chain = " && ".join(f"Nat.blt {names[j]}.lastKey {names[j+1]}.{min_key}" for j in range(len(names)-1)) or "true"
    (d / "All.lean").write_text(
        f"{imps}\nset_option maxRecDepth 200000\nnamespace CgiLean.S.{MOD[c]}\nopen CgiLean\ndef allArts : List Art := {allx}\n"
        f"/-- Index complet : les tranches se suivent sans recouvrement (clés distinctes), chaque article est à l'index\n  (théorèmes `in_index`), et l'index n'a pas plus de clés que d'articles. -/\n"
        f"theorem index_complete : (({chain}) && allArts.length == index.size) = true := by decide +kernel\nend CgiLean.S.{MOD[c]}\n")
    stats["modules"] += 2
# --- renvois
(base / "R").mkdir(exist_ok=True)
(base / "R" / "Idx.lean").write_text("\n".join(f"import CgiLean.S.{MOD[c]}.Index" for c in CODES) +
  "\nnamespace CgiLean.R\nopen CgiLean\ndef idx : Code → Tree\n" + "\n".join(f"  | .{c} => CgiLean.S.{MOD[c]}.index" for c in CODES) +
  "\ndef ali : Code → Tree\n" + "\n".join(f"  | .{c} => CgiLean.S.{MOD[c]}.aliases" for c in CODES) + "\nend CgiLean.R\n")
srcstem = {(a["code"], a["stem"]): a for a in D["articles"]}
rmods = []; refcount = dict(ok=0, missing=0)
for c in CODES:
    rs = [r for r in R if r["src_code"] == c and r["status"] in ("ok", "missing")]
    for i in range(0, len(rs), RCHUNK):
        ch = rs[i:i+RCHUNK]; nm = f"{MOD[c]}{i//RCHUNK:03d}"; rmods.append(nm)
        def lit(r):
            sk = key_of(r["src"])
            tg = [key_of(r["tgt"])] if r["status"] == "ok" else variants(r["tgt"])
            return f"  {{ srcCode := .{c}, src := {sk}, tgtCode := .{r['tgt_code']}, tgts := {tg}, words := {s(r['words'])} }}"
        ok = [r for r in ch if r["status"] == "ok"]; ms = [r for r in ch if r["status"] == "missing"]
        refcount["ok"] += len(ok); refcount["missing"] += len(ms)
        body = (f"import CgiLean.R.Idx\nset_option maxRecDepth 200000\nnamespace CgiLean.R.{nm}\nopen CgiLean CgiLean.R\n"
                f"def ok : List Ref := [\n" + ",\n".join(lit(r) for r in ok) + "]\n"
                f"def missing : List Ref := [\n" + ",\n".join(lit(r) for r in ms) + "]\n"
                f"/-- Chaque renvoi de `ok` part d'un article en vigueur et vise un article qui existe et est en vigueur. -/\n"
                f"theorem ok_resolve : ok.all (fun r => (idx r.srcCode).mem r.src && r.tgts.all (fun k => (idx r.tgtCode).mem k)) = true := by decide +kernel\n"
                f"/-- Chaque renvoi de `missing` part d'un article en vigueur et aucune écriture de la désignation citée\n  ne correspond à un article en vigueur du code visé (défaut REF-01 prouvé sur la structure lue). -/\n"
                f"theorem missing_absent : missing.all (fun r => (idx r.srcCode).mem r.src && r.tgts.all (fun k => !(ali r.tgtCode).mem k)) = true := by decide +kernel\n"
                f"end CgiLean.R.{nm}\n")
        (base / "R" / f"{nm}.lean").write_text(body); stats["ref_theorems"] += 2
(base / "R" / "All.lean").write_text("\n".join(f"import CgiLean.R.{n}" for n in rmods) + "\n")
(ROOT / "CgiLean.lean").write_text("import CgiLean.Kernel.Basic\n" + "\n".join(f"import CgiLean.S.{MOD[c]}.All" for c in CODES) + "\nimport CgiLean.R.All\n")
print(stats, refcount, len(rmods), "modules de renvois")
