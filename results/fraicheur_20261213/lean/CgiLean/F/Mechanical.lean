-- Fraîcheur LEGI 2026-12-13T21:27:49
import CgiLean.Kernel.Basic
set_option maxRecDepth 200000
namespace CgiLean.F.Mechanical
open CgiLean
def faults : List Fault := [
  { id := "TXT-02-0001", kind := "TXT-02", basis := .official, code := .cgi, article := "1382-0", quote := "1383 İ", ref := none },
  { id := "TXT-02-0002", kind := "TXT-02", basis := .official, code := .cgi, article := "1382-0", quote := "1383 İ", ref := none },
  { id := "TXT-02-0003", kind := "TXT-02", basis := .official, code := .cgi, article := "1383 H", quote := "1383 İ", ref := none },
  { id := "TXT-02-0004", kind := "TXT-02", basis := .official, code := .cgi, article := "1464 F", quote := "1464 İ", ref := none },
  { id := "TXT-02-0005", kind := "TXT-02", basis := .official, code := .cgi, article := "1464 F", quote := "1464 İ", ref := none },
  { id := "TXT-02-0006", kind := "TXT-02", basis := .official, code := .cgi, article := "1639 A quater", quote := "1383 İ", ref := none },
  { id := "TXT-02-0007", kind := "TXT-02", basis := .official, code := .cgi, article := "1640", quote := "1383 İ", ref := none },
  { id := "TXT-02-0008", kind := "TXT-02", basis := .official, code := .cgi, article := "1640", quote := "1464 İ", ref := none },
  { id := "TXT-02-0009", kind := "TXT-02", basis := .official, code := .cgi, article := "1647 B sexies", quote := "1609 İ", ref := none },
  { id := "TXT-02-0010", kind := "TXT-02", basis := .official, code := .cgi, article := "1681 septies", quote := "990 İ", ref := none },
  { id := "TXT-02-0011", kind := "TXT-02", basis := .official, code := .cgi, article := "1758 bis", quote := "1609 İ", ref := none },
  { id := "TXT-02-0012", kind := "TXT-02", basis := .official, code := .cgi, article := "199 tricies", quote := "199 decies İ", ref := none },
  { id := "TXT-02-0013", kind := "TXT-02", basis := .official, code := .cgi, article := "223 R", quote := "223 İ", ref := none },
  { id := "TMP-01-0014", kind := "TMP-01", basis := .reading, code := .cgi, article := "1649 quater B quinquies", quote := "jusqu'au 31 décembre 2024", ref := none },
  { id := "TMP-01-0015", kind := "TMP-01", basis := .reading, code := .cgi, article := "1738", quote := "jusqu'au 31 décembre 2024", ref := none },
  { id := "TMP-01-0066", kind := "TMP-01", basis := .reading, code := .cgi, article := "881 L", quote := "jusqu'au 31 décembre 2021", ref := none },
  { id := "LOG-01-0002", kind := "LOG-01", basis := .reading, code := .an4, article := "73", quote := "articles 164 L à 164 A", ref := none }]
/-- ENF-07 : aucun défaut mécanique ou de lecture n'est marqué prouvé. -/
theorem none_marked_proved : faults.all (fun f => f.basis != .proved) = true := by decide +kernel
end CgiLean.F.Mechanical
