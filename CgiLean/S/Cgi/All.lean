import CgiLean.S.Cgi.B000
import CgiLean.S.Cgi.B001
import CgiLean.S.Cgi.B002
import CgiLean.S.Cgi.B003
import CgiLean.S.Cgi.B004
import CgiLean.S.Cgi.B005
import CgiLean.S.Cgi.B006
import CgiLean.S.Cgi.B007
import CgiLean.S.Cgi.B008
import CgiLean.S.Cgi.B009
import CgiLean.S.Cgi.B010
import CgiLean.S.Cgi.B011
import CgiLean.S.Cgi.B012
set_option maxRecDepth 200000
namespace CgiLean.S.Cgi
open CgiLean
def allArts : List Art := B000.arts ++ B001.arts ++ B002.arts ++ B003.arts ++ B004.arts ++ B005.arts ++ B006.arts ++ B007.arts ++ B008.arts ++ B009.arts ++ B010.arts ++ B011.arts ++ B012.arts
/-- Index complet : les tranches se suivent sans recouvrement (clés distinctes), chaque article est à l'index
  (théorèmes `in_index`), et l'index n'a pas plus de clés que d'articles. -/
theorem index_complete : ((Nat.blt B000.lastKey B001.firstKey && Nat.blt B001.lastKey B002.firstKey && Nat.blt B002.lastKey B003.firstKey && Nat.blt B003.lastKey B004.firstKey && Nat.blt B004.lastKey B005.firstKey && Nat.blt B005.lastKey B006.firstKey && Nat.blt B006.lastKey B007.firstKey && Nat.blt B007.lastKey B008.firstKey && Nat.blt B008.lastKey B009.firstKey && Nat.blt B009.lastKey B010.firstKey && Nat.blt B010.lastKey B011.firstKey && Nat.blt B011.lastKey B012.firstKey) && allArts.length == index.size) = true := by decide +kernel
end CgiLean.S.Cgi
