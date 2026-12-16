-- Fraîcheur LEGI 2026-12-13T21:27:49
import CgiLean.S.An3.B000
import CgiLean.S.An3.B001
import CgiLean.S.An3.B002
import CgiLean.S.An3.B003
import CgiLean.S.An3.B004
import CgiLean.S.An3.B005
set_option maxRecDepth 200000
namespace CgiLean.S.An3
open CgiLean
def allArts : List Art := B000.arts ++ B001.arts ++ B002.arts ++ B003.arts ++ B004.arts ++ B005.arts
/-- Index complet : les tranches se suivent sans recouvrement (clés distinctes), chaque article est à l'index
  (théorèmes `in_index`), et l'index n'a pas plus de clés que d'articles. -/
theorem index_complete : ((Nat.blt B000.lastKey B001.minKey && Nat.blt B001.lastKey B002.minKey && Nat.blt B002.lastKey B003.minKey && Nat.blt B003.lastKey B004.minKey && Nat.blt B004.lastKey B005.minKey) && allArts.length == index.size) = true := by decide +kernel
end CgiLean.S.An3
