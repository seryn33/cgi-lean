-- Fraîcheur LEGI 2026-12-13T21:27:49
import CgiLean.S.Cgi.Index
import CgiLean.S.An1.Index
import CgiLean.S.An2.Index
import CgiLean.S.An3.Index
import CgiLean.S.An4.Index
import CgiLean.S.Lpf.Index
import CgiLean.S.Cibs.Index
namespace CgiLean.R
open CgiLean
def idx : Code → Tree
  | .cgi => CgiLean.S.Cgi.index
  | .an1 => CgiLean.S.An1.index
  | .an2 => CgiLean.S.An2.index
  | .an3 => CgiLean.S.An3.index
  | .an4 => CgiLean.S.An4.index
  | .lpf => CgiLean.S.Lpf.index
  | .cibs => CgiLean.S.Cibs.index
def ali : Code → Tree
  | .cgi => CgiLean.S.Cgi.aliases
  | .an1 => CgiLean.S.An1.aliases
  | .an2 => CgiLean.S.An2.aliases
  | .an3 => CgiLean.S.An3.aliases
  | .an4 => CgiLean.S.An4.aliases
  | .lpf => CgiLean.S.Lpf.aliases
  | .cibs => CgiLean.S.Cibs.aliases
end CgiLean.R
