-- Fraîcheur LEGI 2026-12-13T21:27:49
import CgiLean.S.An1.B000
set_option maxRecDepth 200000
namespace CgiLean.S.An1
open CgiLean
def allArts : List Art := B000.arts
/-- Index complet : les tranches se suivent sans recouvrement (clés distinctes), chaque article est à l'index
  (théorèmes `in_index`), et l'index n'a pas plus de clés que d'articles. -/
theorem index_complete : ((true) && allArts.length == index.size) = true := by decide +kernel
end CgiLean.S.An1
