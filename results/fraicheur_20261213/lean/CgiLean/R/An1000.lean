-- Fraîcheur LEGI 2026-12-13T21:27:49
import CgiLean.R.Idx
set_option maxRecDepth 200000
namespace CgiLean.R.An1000
open CgiLean CgiLean.R
def ok : List Ref := [
  { srcCode := .an1, src := 3225141, tgtCode := .cgi, tgts := [944256835792685656435], words := "article 302 D bis" },
  { srcCode := .an1, src := 3225145, tgtCode := .an1, tgts := [3225143], words := "articles 167 et 168" },
  { srcCode := .an1, src := 3225145, tgtCode := .an1, tgts := [3225144], words := "articles 167 et 168" },
  { srcCode := .an1, src := 3225653, tgtCode := .an1, tgts := [3225141], words := "articles 165 à 170 et 173 à 175" },
  { srcCode := .an1, src := 3225653, tgtCode := .an1, tgts := [3225392], words := "articles 165 à 170 et 173 à 175" },
  { srcCode := .an1, src := 3225653, tgtCode := .an1, tgts := [3225395], words := "articles 165 à 170 et 173 à 175" },
  { srcCode := .an1, src := 3225653, tgtCode := .an1, tgts := [3225397], words := "articles 165 à 170 et 173 à 175" },
  { srcCode := .an1, src := 3225654, tgtCode := .an1, tgts := [3225141], words := "article 165" },
  { srcCode := .an1, src := 3225657, tgtCode := .an1, tgts := [3225656], words := "article 188" },
  { srcCode := .an1, src := 3289142, tgtCode := .an1, tgts := [3289140], words := "articles 204 et 205" },
  { srcCode := .an1, src := 3289142, tgtCode := .an1, tgts := [3289141], words := "articles 204 et 205" },
  { srcCode := .an1, src := 3289144, tgtCode := .an1, tgts := [3289140], words := "article 204" },
  { srcCode := .an1, src := 3289144, tgtCode := .an1, tgts := [3289392], words := "article 210" },
  { srcCode := .an1, src := 3289397, tgtCode := .an1, tgts := [3289395], words := "article 213" },
  { srcCode := .an1, src := 13111, tgtCode := .an1, tgts := [13112], words := "articles 38 à 41,44 à 56" },
  { srcCode := .an1, src := 13111, tgtCode := .an1, tgts := [13361], words := "articles 38 à 41,44 à 56" },
  { srcCode := .an1, src := 13111, tgtCode := .an1, tgts := [13364], words := "articles 38 à 41,44 à 56" },
  { srcCode := .an1, src := 13111, tgtCode := .an1, tgts := [13622], words := "articles 38 à 41,44 à 56" },
  { srcCode := .an1, src := 13111, tgtCode := .an1, tgts := [13623], words := "articles 57 à 87" },
  { srcCode := .an1, src := 13111, tgtCode := .an1, tgts := [14391], words := "articles 57 à 87" },
  { srcCode := .an1, src := 13111, tgtCode := .cgi, tgts := [219851926855], words := "article 302 G" },
  { srcCode := .an1, src := 13113, tgtCode := .cgi, tgts := [3354930], words := "article 312" },
  { srcCode := .an1, src := 13360, tgtCode := .cgi, tgts := [219851926855], words := "article 302 G" },
  { srcCode := .an1, src := 13361, tgtCode := .an1, tgts := [13112], words := "articles 38 à 40" },
  { srcCode := .an1, src := 13361, tgtCode := .an1, tgts := [13360], words := "articles 38 à 40" },
  { srcCode := .an1, src := 13361, tgtCode := .an1, tgts := [13360], words := "article 40" },
  { srcCode := .an1, src := 13364, tgtCode := .an1, tgts := [13113], words := "article 39" },
  { srcCode := .an1, src := 13616, tgtCode := .an1, tgts := [13368], words := "article 48" },
  { srcCode := .an1, src := 13616, tgtCode := .cgi, tgts := [219851926855], words := "article 302 G" },
  { srcCode := .an1, src := 13616, tgtCode := .an1, tgts := [13112], words := "article 38" },
  { srcCode := .an1, src := 13616, tgtCode := .an1, tgts := [13369], words := "article 49" },
  { srcCode := .an1, src := 13618, tgtCode := .an1, tgts := [13112], words := "article 38" },
  { srcCode := .an1, src := 13620, tgtCode := .an1, tgts := [13113], words := "article 39" },
  { srcCode := .an1, src := 13623, tgtCode := .cibs, tgts := [21448384635023669], words := "article L. 313-15" },
  { srcCode := .an1, src := 13623, tgtCode := .cibs, tgts := [21448384601469753], words := "article L. 311-39" },
  { srcCode := .an1, src := 13623, tgtCode := .lpf, tgts := [4993842], words := "article L. 32" },
  { srcCode := .an1, src := 13624, tgtCode := .an1, tgts := [13623], words := "article 57" },
  { srcCode := .an1, src := 13625, tgtCode := .cibs, tgts := [21448384635023669], words := "article L. 313-15" },
  { srcCode := .an1, src := 13874, tgtCode := .an1, tgts := [13623], words := "article 57" },
  { srcCode := .an1, src := 13875, tgtCode := .an1, tgts := [13623], words := "article 57" },
  { srcCode := .an1, src := 13879, tgtCode := .an1, tgts := [13873], words := "articles 61 et 62" },
  { srcCode := .an1, src := 13879, tgtCode := .an1, tgts := [13874], words := "articles 61 et 62" },
  { srcCode := .an1, src := 13879, tgtCode := .an1, tgts := [13623], words := "article 57" },
  { srcCode := .an1, src := 14137, tgtCode := .an1, tgts := [13623], words := "article 57" },
  { srcCode := .an1, src := 14137, tgtCode := .an1, tgts := [13624], words := "articles 58, 59\n\n, 70, 71, 74 et 76" },
  { srcCode := .an1, src := 14137, tgtCode := .an1, tgts := [13625], words := "articles 58, 59\n\n, 70, 71, 74 et 76" },
  { srcCode := .an1, src := 14137, tgtCode := .an1, tgts := [14128], words := "articles 58, 59\n\n, 70, 71, 74 et 76" },
  { srcCode := .an1, src := 14137, tgtCode := .an1, tgts := [14129], words := "articles 58, 59\n\n, 70, 71, 74 et 76" },
  { srcCode := .an1, src := 14137, tgtCode := .an1, tgts := [14132], words := "articles 58, 59\n\n, 70, 71, 74 et 76" },
  { srcCode := .an1, src := 14137, tgtCode := .an1, tgts := [14134], words := "articles 58, 59\n\n, 70, 71, 74 et 76" },
  { srcCode := .an1, src := 14137, tgtCode := .an1, tgts := [14384], words := "articles 80 à 85 et 87" },
  { srcCode := .an1, src := 14137, tgtCode := .an1, tgts := [14389], words := "articles 80 à 85 et 87" },
  { srcCode := .an1, src := 14137, tgtCode := .an1, tgts := [14391], words := "articles 80 à 85 et 87" },
  { srcCode := .an1, src := 14385, tgtCode := .an1, tgts := [13877], words := "article 65" },
  { srcCode := .an1, src := 14388, tgtCode := .an1, tgts := [14386], words := "articles 82 et 83" },
  { srcCode := .an1, src := 14388, tgtCode := .an1, tgts := [14387], words := "articles 82 et 83" },
  { srcCode := .an1, src := 14391, tgtCode := .an1, tgts := [14129], words := "article 71" }]
def missing : List Ref := [
  { srcCode := .an1, src := 13111, tgtCode := .lpf, tgts := [1379086385, 353046113585], words := "article R. 30-1" },
  { srcCode := .an1, src := 13879, tgtCode := .lpf, tgts := [1379086897, 353046244657], words := "article R. 32-1" },
  { srcCode := .an1, src := 14137, tgtCode := .lpf, tgts := [1379086898, 353046244658], words := "article R. 32-2" }]
/-- Chaque renvoi de `ok` part d'un article en vigueur et vise un article qui existe et est en vigueur. -/
theorem ok_resolve : ok.all (fun r => (idx r.srcCode).mem r.src && r.tgts.all (fun k => (idx r.tgtCode).mem k)) = true := by decide +kernel
/-- Chaque renvoi de `missing` part d'un article en vigueur et aucune écriture de la désignation citée
  ne correspond à un article en vigueur du code visé (défaut REF-01 prouvé sur la structure lue). -/
theorem missing_absent : missing.all (fun r => (idx r.srcCode).mem r.src && r.tgts.all (fun k => !(ali r.tgtCode).mem k)) = true := by decide +kernel
end CgiLean.R.An1000
