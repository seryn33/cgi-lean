import CgiLean.R.Idx
namespace CgiLean.N
open CgiLean
inductive PKind where | taux | montant | duree_ans | duree_mois | duree_jours
  deriving DecidableEq, Repr
/-- Paramètre : valeur rationnelle exacte num/den dans l'unité de son genre (% , €, ans, mois, jours). -/
structure Param where
  kind : PKind
  num : Nat
  den : Nat
  text : String
  deriving Repr
/-- Phrase chiffrée typée. `read = false` : règle non encore typée par une lecture confirmée. -/
structure Norm where
  code : Code
  key : Nat
  subdiv : String
  quote : String
  roles : List String
  params : List Param
  read : Bool
  deriving Repr
end CgiLean.N
