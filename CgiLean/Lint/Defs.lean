/-! Couche Lint (L7, EF-25) : application des instructions modificatives de la LF 2026.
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
