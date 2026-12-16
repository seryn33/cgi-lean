import CgiLean.Kernel.Basic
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
