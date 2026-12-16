-- Fraîcheur LEGI 2026-12-13T21:27:49
/-!
# Noyau de cgi-lean (écrit à la main)

Types de base : codes du périmètre, statut d'un article, arbre binaire de recherche
sur des clés naturelles (clé = octets UTF-8 de la désignation normalisée, gros-boutiste),
article, renvoi. Les preuves des couches générées sont des `decide +kernel` sur ces
définitions, sans `sorry`, sans `native_decide`, sans axiome ajouté.
-/
namespace CgiLean

inductive Code where
  | cgi | an1 | an2 | an3 | an4 | lpf | cibs
  deriving DecidableEq, Repr

inductive Status where
  | inForce | repealedMention
  deriving DecidableEq, Repr

/-- Arbre binaire de recherche ; `ordered` vérifie l'ordre strict (donc des clés distinctes). -/
inductive Tree where
  | leaf
  | node (l : Tree) (k : Nat) (r : Tree)
  deriving Repr

namespace Tree
def mem : Tree → Nat → Bool
  | leaf, _ => false
  | node l k r, x =>
    if Nat.beq x k then true else if Nat.blt x k then mem l x else mem r x

def size : Tree → Nat
  | leaf => 0
  | node l _ r => size l + 1 + size r

/-- Toutes les clés de l'arbre sont dans l'intervalle ouvert (lo, hi) ; `hi = none` : pas de borne. -/
def boundedBy : Tree → Nat → Option Nat → Bool
  | leaf, _, _ => true
  | node l k r, lo, hi =>
    Nat.blt lo k && (match hi with | none => true | some h => Nat.blt k h) &&
    boundedBy l lo (some k) && boundedBy r k hi

/-- Ordre strict (les clés sont toutes ≥ 1, une désignation n'étant jamais vide). -/
def ordered (t : Tree) : Bool := boundedBy t 0 none
end Tree

/-- Liste strictement croissante (garantit des clés distinctes). -/
def strictSorted : List Nat → Bool
  | [] => true
  | [_] => true
  | a :: b :: t => Nat.blt a b && strictSorted (b :: t)

structure Provenance where
  path : String     -- chemin relatif à legi/global
  sha256 : String   -- empreinte du fichier lu
  deriving Repr

structure Art where
  code : Code
  desig : String    -- désignation telle que publiée (titre « Article … »)
  key : Nat
  status : Status
  src : Provenance
  deriving Repr

/-- Renvoi d'article. `tgts` : clés candidates (variantes d'écriture de la désignation citée). -/
structure Ref where
  srcCode : Code
  src : Nat
  tgtCode : Code
  tgts : List Nat
  words : String    -- mots exacts du texte
  deriving Repr

/-- Comment un défaut est connu (PRD, §7.3). -/
inductive Basis where
  | proved | mechanical | official | reading
  deriving DecidableEq, Repr

/-- Défaut. `ref` porte le renvoi pour les défauts de renvoi prouvés. -/
structure Fault where
  id : String
  kind : String       -- code stable de la taxonomie (REF-01, HIE-01, TXT-02…)
  basis : Basis
  code : Code
  article : String
  quote : String      -- mots exacts du texte (vide si le défaut porte sur la structure)
  ref : Option Ref
  deriving Repr

/-- Un défaut de renvoi est prouvé si l'article source est en vigueur et qu'aucune écriture de la cible
  n'est un article en vigueur du code visé (index `idx`, alias `ali`). -/
def refFaultHolds (idx ali : Code → Tree) (f : Fault) : Bool :=
  match f.ref with
  | some r => (idx r.srcCode).mem r.src && r.tgts.all (fun k => !(ali r.tgtCode).mem k)
  | none => false

end CgiLean
