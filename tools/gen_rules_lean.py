"""Génère CgiLean/T : subdivisions (unités) en Lean et règles typées (L1 EF-04, L4 EF-11/EF-12).
Les citations elles-mêmes sont vérifiées mot pour mot en Python (tools/rules.py) ; en Lean, chaque règle porte sa position
(unité, début, longueur) et l'empreinte de l'unité, et les théorèmes vérifient bornes, rattachement et couverture."""
import json, pathlib, sys, collections
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from corpus import ROOT, key_of
U = json.load(open(ROOT/"data/units.json")); R = json.load(open(ROOT/"data/rules.json"))
CAT = dict(regle="regle", enumeration="enumeration", tableau="tableau", tableau_separateur="tableauSeparateur", etiquette="etiquette", intitule="intitule", note="note", non_type="nonType", element_orphelin="elementOrphelin", abroge="abroge", regle_non_type_v6="regle", non_type_lu_sans_regle="nonType")
CODES = dict(cgi="Cgi", an1="An1", an2="An2", an3="An3", an4="An4", lpf="Lpf", cibs="Cibs")
d = ROOT/"CgiLean/T"
import shutil
if d.exists(): shutil.rmtree(d)
d.mkdir(parents=True)
(d/"Defs.lean").write_text('''import CgiLean.Kernel.Basic
/-! Couche T : subdivisions (unités = alinéas rattachés à leur chemin I/A/1/1°/a) et règles typées. -/
namespace CgiLean.T
open CgiLean
inductive RKind where
  | assiette | taux | exoneration | condition | delai | obligation | sanction | definition | effet
  | procedure | renvoi | redevable | fait_generateur | renvoi_texte | bareme
  deriving DecidableEq, Repr
inductive UCat where
  | regle | enumeration | tableau | tableauSeparateur | etiquette | intitule | note | nonType | elementOrphelin | abroge
  deriving DecidableEq, Repr
structure Rule where
  unit : Nat
  kind : RKind
  start : Nat
  len : Nat
  element : Bool  -- élément d'une énumération introduite par une règle
  deriving Repr
structure Unit where
  idx : Nat
  path : List Nat   -- clés des étiquettes de subdivision (octets UTF-8)
  inForce : Bool
  len : Nat
  read : Bool       -- false : unité sans règle typée (comptée, jamais cachée)
  cat : UCat        -- catégorie de lecture de l'unité
  deriving Repr
structure ArtT where
  key : Nat
  units : List Unit
  rules : List Rule
  deriving Repr
/-- La règle pointe vers une unité en vigueur de l'article et sa citation tient dans l'unité. -/
def ArtT.ruleOk (a : ArtT) (r : Rule) : Bool :=
  a.units.any (fun u => u.idx == r.unit && u.inForce && r.start + r.len ≤ u.len && r.len > 0)
/-- EF-12 : chaque unité en vigueur est couverte par au moins une règle, ou marquée non lue. -/
def ArtT.covered (a : ArtT) : Bool :=
  a.units.all (fun u => !u.inForce || (if u.read then a.rules.any (fun r => r.unit == u.idx) else !(a.rules.any (fun r => r.unit == u.idx))))
/-- Les unités sont dans l'ordre du texte, sans doublon. -/
def ArtT.unitsSorted (a : ArtT) : Bool := strictSorted (a.units.map (·.idx))
/-- Catégorie cohérente : une unité typée est une règle, un élément ou une ligne de tableau ; une unité non typée est classée. -/
def ArtT.catOk (a : ArtT) : Bool :=
  a.units.all (fun u => !u.inForce || (if u.read then (u.cat == .regle || u.cat == .enumeration || u.cat == .tableau) else !(u.cat == .regle || u.cat == .enumeration || u.cat == .tableau)))
def ArtT.ok (idx : Tree) (a : ArtT) : Bool := idx.mem a.key && a.rules.all a.ruleOk && a.covered && a.unitsSorted && a.catOk
end CgiLean.T
''')
byart = collections.defaultdict(list); rules = collections.defaultdict(list)
for u in U: byart[(u["code"], u["stem"])].append(u)
for r in R: rules[(r["code"], r["stem"])].append(r)
mods = []; stats = collections.Counter()
for code, Nm in CODES.items():
    arts = sorted([k for k in byart if k[0] == code], key=lambda k: key_of(k[1]))
    # pièces : un article de plus de 120 unités est découpé en pièces de 120 unités avec leurs règles (vérification identique, coût quadratique borné)
    pieces = []
    for k in arts:
        us = byart[k]
        for q in range(0, max(1, len(us)), 120):
            part = us[q:q+120]; ids = {u["idx"] for u in part}
            pieces.append((k, part, [r for r in rules[k] if r["unit"] in ids]))
    chunks = []; cur = []; w = 0
    for pc in pieces:
        sz = len(pc[1]) + len(pc[2])
        if cur and (len(cur) >= 150 or w + sz > 1500): chunks.append(cur); cur = []; w = 0
        cur.append(pc); w += sz
    if cur: chunks.append(cur)
    (d/Nm).mkdir(exist_ok=True)
    for p_ in (d/Nm).glob("B*.lean"): p_.unlink()
    for j, ch in enumerate(chunks):
        nm = f"{Nm}.B{j:03d}"; mods.append(nm); lines = []
        for k, part, prs in ch:
            us = ", ".join(f"⟨{u['idx']}, {[key_of(p) for p in u['path']]}, {str(u['status']=='inForce').lower()}, {u['length']}, {str(u['typed']).lower()}, .{CAT[u.get('category') or 'abroge']}⟩" for u in part)
            rs = ", ".join(f"⟨{r['unit']}, .{r['kind']}, {r['start']}, {r['len']}, {str(r.get('role')=='element').lower()}⟩" for r in prs)
            lines.append(f"  ⟨{key_of(k[1])}, [{us}], [{rs}]⟩")
            stats["units"] += len(part); stats["rules"] += len(prs)
        (d/Nm/f"B{j:03d}.lean").write_text(f"import CgiLean.T.Defs\nimport CgiLean.S.{Nm}.Index\nset_option maxRecDepth 400000\nset_option maxHeartbeats 0\nnamespace CgiLean.T.{nm}\nopen CgiLean CgiLean.T\n"
            "def arts : List ArtT := [\n" + ",\n".join(lines) + "]\n"
            f"/-- Rattachement à l'index S, bornes des citations, couverture EF-12, ordre des unités. -/\n"
            f"theorem all_ok : arts.all (ArtT.ok CgiLean.S.{Nm}.index) = true := by decide +kernel\n"
            f"theorem counts : (arts.map (·.units.length)).sum = {sum(len(pc[1]) for pc in ch)} ∧ (arts.map (·.rules.length)).sum = {sum(len(pc[2]) for pc in ch)} := by decide +kernel\n"
            f"end CgiLean.T.{nm}\n")
(d/"All.lean").write_text("import CgiLean.T.Defs\n" + "\n".join(f"import CgiLean.T.{m}" for m in mods) + "\n")
top = (ROOT/"CgiLean.lean").read_text()
if "CgiLean.T.All" not in top: (ROOT/"CgiLean.lean").write_text(top + "import CgiLean.T.All\n")
print(len(mods), "modules T ;", dict(stats))
