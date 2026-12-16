-- Fraîcheur LEGI 2026-12-13T21:27:49
import CgiLean.R.Idx
set_option maxRecDepth 200000
namespace CgiLean.R.An3018
open CgiLean CgiLean.R
def ok : List Ref := [
  { srcCode := .an3, src := 959851855, tgtCode := .cgi, tgts := [3979116685718366192100079920499], words := "articles 298 bis, 298 quater et 298 quinquies" },
  { srcCode := .an3, src := 959851856, tgtCode := .cgi, tgts := [3291441], words := "article 291" },
  { srcCode := .an3, src := 959851856, tgtCode := .an3, tgts := [959786306], words := "article 95 B" },
  { srcCode := .an3, src := 959851856, tgtCode := .cgi, tgts := [215691636033], words := "article 289 A" },
  { srcCode := .an3, src := 959851856, tgtCode := .cgi, tgts := [14133337974400370], words := "article 262 ter" },
  { srcCode := .an3, src := 959851856, tgtCode := .cgi, tgts := [14133337974400370], words := "article 262 ter" },
  { srcCode := .an3, src := 62909147408755, tgtCode := .cgi, tgts := [260775391117581416518161856029994310], words := "article 298 sexdecies F" },
  { srcCode := .an3, src := 62909148587378, tgtCode := .cgi, tgts := [260775391117581416518161856029994312], words := "article 298 sexdecies H" },
  { srcCode := .an3, src := 959982914, tgtCode := .cgi, tgts := [260775391117581416518161856029994305], words := "article 298 sexdecies A" },
  { srcCode := .an3, src := 959982915, tgtCode := .cgi, tgts := [215641304386], words := "article 259 B" },
  { srcCode := .an3, src := 62913442376051, tgtCode := .cgi, tgts := [14136662277908851], words := "articles 298 bis, 298 quater et 298 quinquies" },
  { srcCode := .an3, src := 62913442376051, tgtCode := .cgi, tgts := [237173836572072741201266], words := "articles 298 bis, 298 quater et 298 quinquies" },
  { srcCode := .an3, src := 62913442376051, tgtCode := .cgi, tgts := [3979116685718366192100079920499], words := "articles 298 bis, 298 quater et 298 quinquies" },
  { srcCode := .an3, src := 62913442376051, tgtCode := .an2, tgts := [3290678], words := "article 266" },
  { srcCode := .an3, src := 62913442376051, tgtCode := .cgi, tgts := [14136627918170483], words := "article 290 bis" },
  { srcCode := .an3, src := 62913442376051, tgtCode := .cgi, tgts := [14136627918170483], words := "article 290 bis" },
  { srcCode := .an3, src := 62913442376051, tgtCode := .lpf, tgts := [83774145703234], words := "article L. 102 B" }]
def missing : List Ref := [
]
/-- Chaque renvoi de `ok` part d'un article en vigueur et vise un article qui existe et est en vigueur. -/
theorem ok_resolve : ok.all (fun r => (idx r.srcCode).mem r.src && r.tgts.all (fun k => (idx r.tgtCode).mem k)) = true := by decide +kernel
/-- Chaque renvoi de `missing` part d'un article en vigueur et aucune écriture de la désignation citée
  ne correspond à un article en vigueur du code visé (défaut REF-01 prouvé sur la structure lue). -/
theorem missing_absent : missing.all (fun r => (idx r.srcCode).mem r.src && r.tgts.all (fun k => !(ali r.tgtCode).mem k)) = true := by decide +kernel
end CgiLean.R.An3018
