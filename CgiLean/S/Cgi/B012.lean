import CgiLean.S.Cgi.Index
set_option maxRecDepth 200000
namespace CgiLean.S.Cgi.B012
open CgiLean
def arts : List Art := [
  { code := .cgi, desig := "302 septies A ter A", key := 1141536469382563700985100056069353462094245185, status := .inForce,
    src := { path := "codes/code-general-des-impots-cgi/302-septies-A-ter-A.md", sha256 := "d06c11ae72ac88fa2f567efee952e5528832a74281aca9802e89198c50b61907" } },
  { code := .cgi, desig := "302 septies A ter B", key := 1141536469382563700985100056069353462094245186, status := .inForce,
    src := { path := "codes/code-general-des-impots-cgi/302-septies-A-ter-B.md", sha256 := "a31a1ecb720d3106d6a69ea9bf52e4a5d5c42840620c2bb1cc217399671e4bb8" } },
  { code := .cgi, desig := "1649 quater B quater", key := 280949337306456526481798963417434654066160723314, status := .inForce,
    src := { path := "codes/code-general-des-impots-cgi/1649-quater-B-quater.md", sha256 := "29525e3b167e1c80b1b72e6eaff3ed34a3e49649ea5949e4a74017155b61a5ed" } },
  { code := .cgi, desig := "199 terdecies-0 A bis", key := 71940267805287985568110795084788522556706032609651, status := .inForce,
    src := { path := "codes/code-general-des-impots-cgi/199-terdecies-0-A-bis.md", sha256 := "68502472eefc9dad5e05cc83c39220552767d443a5601b639551a3fd741b30f4" } },
  { code := .cgi, desig := "199 terdecies-0 A ter", key := 71940267805287985568110795084788522556706033788274, status := .inForce,
    src := { path := "codes/code-general-des-impots-cgi/199-terdecies-0-A-ter.md", sha256 := "8871db5806b2c6559285da32884535e750289b5cb4f8e179e8c9a5825ccd4505" } },
  { code := .cgi, desig := "1649 quater B quinquies", key := 4713547717047279339394861277830399357155502000095978867, status := .inForce,
    src := { path := "codes/code-general-des-impots-cgi/1649-quater-B-quinquies.md", sha256 := "a66838fa57ddd02cff31aff4ae4a3bfa08c707b57a9009bf768896f9220f6420" } }]
/-- Chaque article de cette tranche figure à l'index, en vigueur, et les clés sont strictement croissantes. -/
theorem in_index : (arts.all (fun a => index.mem a.key && a.status == .inForce) && strictSorted (arts.map (·.key))) = true := by decide +kernel
def firstKey : Nat := 1141536469382563700985100056069353462094245185
def lastKey : Nat := 4713547717047279339394861277830399357155502000095978867
end CgiLean.S.Cgi.B012
