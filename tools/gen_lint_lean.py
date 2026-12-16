"""L7 / EF-25 : couche Lint. Les instructions modificatives de la LF 2026, appliquées par tools/lf_apply.py, donnent des
substitutions concrètes (position, ancien, nouveau) sur le texte canonique (un alinéa par ligne). Lean vérifie que leur
application à la version LEGI antérieure donne exactement la version consolidée (decide +kernel, codage entier des textes).
Les réécritures intégrales d'article ne sont pas comptées comme preuves (égalité triviale)."""
import json, pathlib, sys, re
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from corpus import ROOT
R = json.load(open(ROOT/"data/lf2026_apply.json"))
D = ROOT/"CgiLean/Lint"; D.mkdir(exist_ok=True)
for p in D.glob("*.lean"): p.unlink()
def enc(t):
    # Blocs de 21 bits, caractère initial au poids faible. Une seule
    # conversion linéaire évite de recopier chaque préfixe de ce grand Nat.
    return int("".join(f"{ord(ch):021b}" for ch in reversed(t)) or "0", 2)

def lean_hex(digits):
    """Borner le coût quadratique de lecture des grands littéraux par Lean."""
    if len(digits) <= 4096:
        return "0x" + digits
    middle = len(digits) // 2
    high, low = digits[:middle], digits[middle:]
    # Chaque chiffre du bloc bas occupe quatre bits, y compris les zéros en tête.
    return f"(Nat.add (Nat.shiftLeft {lean_hex(high)} {4 * len(low)}) {lean_hex(low)})"

def lean_text(t):
    return lean_hex(format(enc(t), "x"))

def lit(s): return '"' + s.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n") + '"'
cases = []
for r in R:
    if r["status"] != "identique" or r.get("whole_rewrite") or not r.get("subs"): continue
    t = r["pre"]
    for kd, m, a, b in r["subs"]:
        assert t[m:m+len(a)] == a and a != ""
        t = t[:m] + b + t[m+len(a):]
    if t == r["post"] and r["pre"] != r["post"]:
        cases.append((r, [tuple(x) for x in r["subs"]]))
defs = '''/-! Couche Lint (L7, EF-25) : application des instructions modificatives de la LF 2026.
Un texte (espaces normalisés) est codé par l'entier `enc t = Σ code(t[i]) · B^i`, B = 2^21 (aucun caractère n'a le code 0,
le codage est donc injectif). Chaque instruction est réduite à une substitution `⟨k, |a|, a, |b|, b⟩` : à la position `k`
figure le mot `a`, remplacé par `b`. La position est un certificat calculé hors de Lean ; Lean vérifie que `a` y figure.
Suppression : b vide ; insertion après `a` : b = a ++ ajout ; portée plurielle : une substitution par occurrence.
L'arithmétique entière est accélérée dans le noyau (GMP), d'où des preuves `decide +kernel` rapides sur des textes longs.
Le lien entre les chaînes `pre_*_txt` / `post_*_txt` et leur codage est établi par le générateur (tools/gen_lint_lean.py). -/
namespace CgiLean.Lint
inductive Kind where | remplacement | suppression | insertion
deriving Repr
def B : Nat := 2 ^ 21
structure Sub where
  kind : Kind
  k : Nat
  la : Nat
  a : Nat
  lb : Nat
  b : Nat
def step (t : Nat) (s : Sub) : Option Nat :=
  if 0 < s.la ∧ (t / B ^ s.k) % B ^ s.la = s.a then
    some (t % B ^ s.k + s.b * B ^ s.k + (t / B ^ (s.k + s.la)) * B ^ (s.k + s.lb))
  else none
def apply (t : Nat) (ops : List Sub) : Option Nat := ops.foldlM step t
/-- Exemple témoin : remplacer « 25 » par « 26 » dans « en 2025 ». -/
def encS (s : String) : Nat := s.toList.foldr (fun c acc => c.toNat + B * acc) 0
theorem witness : apply (encS "en 2025") [⟨.remplacement, 5, 2, encS "25", 2, encS "26"⟩] = some (encS "en 2026") := by decide +kernel
theorem refuse : apply (encS "en 2025") [⟨.remplacement, 5, 2, encS "24", 2, encS "26"⟩] = none := by decide +kernel
end CgiLean.Lint
'''
(D/"Defs.lean").write_text(defs)
mods = []
per = 4
for k in range(0, len(cases), per):
    name = f"B{k//per:03d}"; mods.append(name)
    body = ["import CgiLean.Lint.Defs", "namespace CgiLean.Lint", ""]
    for r, ops in cases[k:k+per]:
        ident = re.sub(r"[^A-Za-z0-9]+", "_", f"{r['code']}_{r['article']}_{r['post_id'][-6:]}").strip("_")
        body.append(f"/-- {r['code'].upper()} art. {r['article']} : LF 2026 art. {r['lf']} ; LEGI {r.get('pre_id')} → {r['post_id']} (en vigueur {r['post_debut']}). -/")
        body.append(f"def pre_{ident}_txt : String := {lit(r['pre'])}")
        body.append(f"def post_{ident}_txt : String := {lit(r['post'])}")
        body.append(f"def pre_{ident} : Nat := {lean_text(r['pre'])}")
        body.append(f"def post_{ident} : Nat := {lean_text(r['post'])}")
        body.append(f"def ops_{ident} : List Sub := [" + ", ".join(f"⟨.{kd}, {m}, {len(a)}, {lean_text(a)}, {len(b)}, {lean_text(b)}⟩" for kd, m, a, b in ops) + "]")
        body.append(f"theorem lf2026_{ident} : apply pre_{ident} ops_{ident} = some post_{ident} := by decide +kernel")
        body.append("")
    body.append("end CgiLean.Lint")
    (D/f"{name}.lean").write_text("\n".join(body))
(D/"All.lean").write_text("import CgiLean.Lint.Defs\n" + "".join(f"import CgiLean.Lint.{m}\n" for m in mods))
json.dump(dict(proved=[dict(code=r["code"], article=r["article"], lf=r["lf"], pre_id=r.get("pre_id"), post_id=r["post_id"], n_ops=len(o)) for r, o in cases]),
          open(ROOT/"results/lint_lean_cases.json", "w"), ensure_ascii=False, indent=1)
print("cas prouvables :", len(cases), "modules :", len(mods))
