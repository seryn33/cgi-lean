-- Fraîcheur LEGI 2026-12-13T21:27:49
import CgiLean.S.Cgi.Index
set_option maxRecDepth 200000
namespace CgiLean.S.Cgi.B012
open CgiLean
def arts : List Art := [
  { code := .cgi, desig := "302 septies A ter B", key := 1141536469382563700985100056069353462094245186, status := .inForce,
    src := { path := "code_et_TNC_en_vigueur/code_en_vigueur/LEGI/TEXT/00/00/06/06/95/LEGITEXT000006069577/article/LEGI/ARTI/00/00/44/87/33/LEGIARTI000044873325.xml", sha256 := "70e5f6c36d3f0ae7f68810a50c3fa65c6fc947dc56c0d7ba63fcb020f360f460" } },
  { code := .cgi, desig := "1649 quater B quater", key := 280949337306456526481798963417434654066160723314, status := .inForce,
    src := { path := "code_et_TNC_en_vigueur/code_en_vigueur/LEGI/TEXT/00/00/06/06/95/LEGITEXT000006069577/article/LEGI/ARTI/00/00/51/76/45/LEGIARTI000051764508.xml", sha256 := "9ee2b719bcdd89abb24bd959cfb984ad0c705cf33b16a4cae81f2fd2ab910256" } },
  { code := .cgi, desig := "199 terdecies-0 A bis", key := 71940267805287985568110795084788522556706032609651, status := .inForce,
    src := { path := "code_et_TNC_en_vigueur/code_en_vigueur/LEGI/TEXT/00/00/06/06/95/LEGITEXT000006069577/article/LEGI/ARTI/00/00/53/54/37/LEGIARTI000053543717.xml", sha256 := "3d3ddd1107ab20d37c7e599bd06af93e0740d11d8d1ebb1508daa41a79e20e28" } },
  { code := .cgi, desig := "199 terdecies-0 A ter", key := 71940267805287985568110795084788522556706033788274, status := .inForce,
    src := { path := "code_et_TNC_en_vigueur/code_en_vigueur/LEGI/TEXT/00/00/06/06/95/LEGITEXT000006069577/article/LEGI/ARTI/00/00/53/54/37/LEGIARTI000053543758.xml", sha256 := "c72e58be5d0b02c0515898ce401a35831912e7639f82bffd094271947d5c0e74" } },
  { code := .cgi, desig := "1649 quater B quinquies", key := 4713547717047279339394861277830399357155502000095978867, status := .inForce,
    src := { path := "code_et_TNC_en_vigueur/code_en_vigueur/LEGI/TEXT/00/00/06/06/95/LEGITEXT000006069577/article/LEGI/ARTI/00/00/37/31/24/LEGIARTI000037312447.xml", sha256 := "7d226279516ab80514a5d18033ba0139bd751dd365d98202b81e0b3222c2b1c9" } }]
/-- Chaque article de cette tranche figure à l'index, en vigueur, et les clés sont strictement croissantes. -/
theorem in_index : (arts.all (fun a => index.mem a.key && a.status == .inForce) && strictSorted (arts.map (·.key))) = true := by decide +kernel
def minKey : Nat := 1141536469382563700985100056069353462094245186
def lastKey : Nat := 4713547717047279339394861277830399357155502000095978867
end CgiLean.S.Cgi.B012
