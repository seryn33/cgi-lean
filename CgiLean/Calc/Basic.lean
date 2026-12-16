/-! Couche Calc (L6) : barèmes progressifs en centimes, taux en points de base (1/10 000). Cœur Lean seul. -/
namespace CgiLean.Calc

/-- Une tranche : borne basse, borne haute (none = pas de plafond), taux en points de base. -/
structure Br where
  lo : Nat
  hi : Option Nat
  bp : Nat
  deriving Repr

/-- Part de `x` comprise dans la tranche. -/
def seg (b : Br) (x : Nat) : Nat :=
  match b.hi with
  | none => x - b.lo
  | some h => if x ≤ h then x - b.lo else h - b.lo

/-- Impôt exact en centimes × points de base (sans arrondi). -/
def progS : List Br → Nat → Nat
  | [], _ => 0
  | b :: bs, x => seg b x * b.bp + progS bs x

/-- Impôt en centimes, arrondi à l'inférieur. -/
def prog (bs : List Br) (x : Nat) : Nat := progS bs x / 10000

theorem seg_mono (b : Br) {x y : Nat} (h : x ≤ y) : seg b x ≤ seg b y := by
  unfold seg
  cases b.hi with
  | none => simp only; omega
  | some k => simp only; split <;> split <;> omega

theorem progS_mono (bs : List Br) {x y : Nat} (h : x ≤ y) : progS bs x ≤ progS bs y := by
  induction bs with
  | nil => simp [progS]
  | cons b bs ih =>
    simp only [progS]
    exact Nat.add_le_add (Nat.mul_le_mul_right _ (seg_mono b h)) ih

/-- Un barème progressif ne fait jamais baisser l'impôt quand la base augmente. -/
theorem prog_mono (bs : List Br) {x y : Nat} (h : x ≤ y) : prog bs x ≤ prog bs y :=
  Nat.div_le_div_right (progS_mono bs h)

/-- Montant à taux proportionnel, arrondi à l'inférieur. -/
def pct (bp x : Nat) : Nat := x * bp / 10000

theorem pct_mono (bp : Nat) {x y : Nat} (h : x ≤ y) : pct bp x ≤ pct bp y :=
  Nat.div_le_div_right (Nat.mul_le_mul_right _ h)

/-- Paramètre rattaché à son article : désignation, identifiant LEGI, mots exacts (vérifiés en Python sur LEGI). -/
structure Src where
  article : String
  legi : String
  quote : String
  deriving Repr

end CgiLean.Calc
