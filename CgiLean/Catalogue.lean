-- Généré par tools/catalogue.py, état LEGI du 2026-12-13T21:27:49
import CgiLean.R.Idx

namespace CgiLean.Catalogue

/-- Clé des désignations ASCII normalisées. -/
def cle (s : String) : Nat := s.toList.foldl (fun k c => k * 256 + c.toNat) 0

/-- Écarts entre les clés du dépôt et celles des index LEGI datés. -/
def actualiser (origine : Bool) (k : Nat) (ajouts retraits : List Nat) : Bool :=
  ajouts.contains k || (origine && !retraits.contains k)

def present (jour : Nat) (c : Code) (k : Nat) : Bool :=
  let origine := (R.idx c).mem k
  match jour, c with
  | 20261108, .an3 => actualiser origine k [13849668266044721, 13849668266044722, 13849668266044723, 3760565256849273138, 3760565256849273139, 3760565256849273140, 3760565256849273141, 3760565256849273142, 3760565256849273399, 4137560042906814781062315334211, 4137560042906814781062315334212, 4137560042906814781062315334213, 4137560042906814781062315334214, 4137560042906814781062315334215, 4137560042906814781062315334216] [54100266664241, 54100266664242, 54100266664243, 14689708034568498, 14689708034568499, 14689708034568500, 14689708034568501, 14689708034568502, 14689708034568759]
  | 20261108, .cgi => actualiser origine k [825831476, 241729749996170856192583] [255521616834187443667179902343931251, 1141536469294375999721197589338824078326378803]
  | 20261108, .lpf => actualiser origine k [90354152975665, 5921451989912333617, 1515889451063289392433, 1515889451063289392434, 1515889451063289392435, 1515889451063289392436, 1515889451063289392437, 1515889451063289392438, 1515889451063289392439, 1515889451063289457969, 1515889451063289457970] [353113287985, 23143852940537137, 5922567998509493553, 5922567998509493554, 5922567998509493555, 5922567998509493556, 5922567998509493557, 5922567998509493558, 5922567998509493559, 5922567998509559089, 5922567998509559090]
  | 20261213, .an3 => actualiser origine k [13849668266044721, 13849668266044722, 13849668266044723, 3760565256849273138, 3760565256849273139, 3760565256849273140, 3760565256849273141, 3760565256849273142, 3760565256849273399] [54100266664241, 54100266664242, 54100266664243, 14689708034568498, 14689708034568499, 14689708034568500, 14689708034568501, 14689708034568502, 14689708034568759]
  | 20261213, .an4 => actualiser origine k [6890727733906776289446932211309071510411910336448957503493851065669, 6890727733906776290908433848639974428615595169165240523149783608645] []
  | 20261213, .cgi => actualiser origine k [241729749996170856192583] [255521616834187443667179902343931251, 1141536469294375999721197589338824078326378803]
  | 20261213, .lpf => actualiser origine k [90354152975665, 5921451989912333617, 1515889451063289392433, 1515889451063289392434, 1515889451063289392435, 1515889451063289392436, 1515889451063289392437, 1515889451063289392438, 1515889451063289392439, 1515889451063289457969, 1515889451063289457970] [353113287985, 23143852940537137, 5922567998509493553, 5922567998509493554, 5922567998509493555, 5922567998509493556, 5922567998509493557, 5922567998509493558, 5922567998509493559, 5922567998509559089, 5922567998509559090]
  | _, _ => origine

def aliasPresent (jour : Nat) (c : Code) (k : Nat) : Bool :=
  let origine := (R.ali c).mem k
  match jour, c with
  | 20261108, .an3 => actualiser origine k [63135446194522954705099331, 63135446194522954705099332, 63135446194522954705099333, 63135446194522954705099334, 63135446194522954705099335, 63135446194522954705099336, 4137560042906814781062315334211, 4137560042906814781062315334212, 4137560042906814781062315334213, 4137560042906814781062315334214, 4137560042906814781062315334215, 4137560042906814781062315334216] [54100266664241, 54100266664242, 54100266664243, 14689708034568498, 14689708034568499, 14689708034568500, 14689708034568501, 14689708034568502, 14689708034568759]
  | 20261108, .cgi => actualiser origine k [825831476] [998131316079738546361338792863091, 255521616834187443667179902343931251, 68040879951715869052506116134043529523, 1141536469294375999721197589338824078326378803]
  | 20261108, .lpf => actualiser origine k [] [353113287985, 23143852940537137, 5922567998509493553, 5922567998509493554, 5922567998509493555, 5922567998509493556, 5922567998509493557, 5922567998509493558, 5922567998509493559, 5922567998509559089, 5922567998509559090]
  | 20261213, .an3 => actualiser origine k [] [54100266664241, 54100266664242, 54100266664243, 14689708034568498, 14689708034568499, 14689708034568500, 14689708034568501, 14689708034568502, 14689708034568759]
  | 20261213, .an4 => actualiser origine k [24480782677140588532646003512363165066989298198261829, 24480782677140589861873999297279037970796358478606405, 6890727733906776289446932211309071510411910336448957503493851065669, 6890727733906776290908433848639974428615595169165240523149783608645] []
  | 20261213, .cgi => actualiser origine k [] [998131316079738546361338792863091, 255521616834187443667179902343931251, 68040879951715869052506116134043529523, 1141536469294375999721197589338824078326378803]
  | 20261213, .lpf => actualiser origine k [] [353113287985, 23143852940537137, 5922567998509493553, 5922567998509493554, 5922567998509493555, 5922567998509493556, 5922567998509493557, 5922567998509493558, 5922567998509493559, 5922567998509559089, 5922567998509559090]
  | _, _ => origine

/-- Date AAAAMMJJ dans l'intervalle de la version et article présent à l'index. -/
def source (jour debut fin : Nat) (c : Code) (article : String) : Bool :=
  Nat.ble debut jour && Nat.blt jour fin && present jour c (cle article)

/-- La désignation est absente des alias du code cible, même après retrait des tirets. -/
def absent (jour : Nat) (c : Code) (article : String) : Bool :=
  let existe := aliasPresent jour c
  !(existe (cle article) || existe (cle (String.ofList (article.toList.filter (· != '-')))))

-- HIE-01-0002 | LEGIARTI000038668407 | article 302 D
theorem hie_01_0002 :
    (source 20261213 20190608 29990101 .an2 "286-I" &&
     absent 20261213 .cgi "302-D") = true := by decide +kernel

-- HIE-01-0003 | LEGIARTI000038668407 | article 407
theorem hie_01_0003 :
    (source 20261213 20190608 29990101 .an2 "286-I" &&
     absent 20261213 .cgi "407") = true := by decide +kernel

-- HIE-01-0004 | LEGIARTI000038668407 | articles 302 M, 302 M bis et 302 M ter
theorem hie_01_0004 :
    (source 20261213 20190608 29990101 .an2 "286-I" &&
     absent 20261213 .cgi "302-M-ter") = true := by decide +kernel

-- HIE-01-0005 | LEGIARTI000038668387 | article 438
theorem hie_01_0005 :
    (source 20261213 20190608 29990101 .an2 "286-J" &&
     absent 20261213 .cgi "438") = true := by decide +kernel

-- HIE-01-0006 | LEGIARTI000038668387 | article 302 D
theorem hie_01_0006 :
    (source 20261213 20190608 29990101 .an2 "286-J" &&
     absent 20261213 .cgi "302-D") = true := by decide +kernel

-- HIE-01-0007 | LEGIARTI000038668387 | article 575 A
theorem hie_01_0007 :
    (source 20261213 20190608 29990101 .an2 "286-J" &&
     absent 20261213 .cgi "575-A") = true := by decide +kernel

-- HIE-01-0008 | LEGIARTI000038668387 | article 438
theorem hie_01_0008 :
    (source 20261213 20190608 29990101 .an2 "286-J" &&
     absent 20261213 .cgi "438") = true := by decide +kernel

-- HIE-01-0009 | LEGIARTI000038668387 | article 575 A
theorem hie_01_0009 :
    (source 20261213 20190608 29990101 .an2 "286-J" &&
     absent 20261213 .cgi "575-A") = true := by decide +kernel

-- HIE-01-0011 | LEGIARTI000038668387 | articles 302 M, 302 M bis et 302 M ter
theorem hie_01_0011 :
    (source 20261213 20190608 29990101 .an2 "286-J" &&
     absent 20261213 .cgi "302-M-ter") = true := by decide +kernel

-- HIE-01-0012 | LEGIARTI000038668387 | article 614
theorem hie_01_0012 :
    (source 20261213 20190608 29990101 .an2 "286-J" &&
     absent 20261213 .cgi "614") = true := by decide +kernel

-- HIE-01-0013 | LEGIARTI000006294733 | article 438
theorem hie_01_0013 :
    (source 20261213 20010331 29990101 .an2 "286-L" &&
     absent 20261213 .cgi "438") = true := by decide +kernel

-- HIE-01-0014 | LEGIARTI000032881388 | article 302 D
theorem hie_01_0014 :
    (source 20261213 20160710 29990101 .an2 "286-M" &&
     absent 20261213 .cgi "302-D") = true := by decide +kernel

-- HIE-01-0015 | LEGIARTI000033481507 | articles 302 M, 302 M bis et 302 M ter
theorem hie_01_0015 :
    (source 20261213 20170701 29990101 .an2 "286-P" &&
     absent 20261213 .cgi "302-M-ter") = true := by decide +kernel

-- HIE-01-0016 | LEGIARTI000033481501 | articles 302 M, 302 M bis et 302 M ter
theorem hie_01_0016 :
    (source 20261213 20170701 29990101 .an2 "286-Q" &&
     absent 20261213 .cgi "302-M-ter") = true := by decide +kernel

-- HIE-01-0017 | LEGIARTI000054363092 | article 302 K
theorem hie_01_0017 :
    (source 20261213 20260701 29990101 .an2 "289" &&
     absent 20261213 .cgi "302-K") = true := by decide +kernel

-- HIE-01-0018 | LEGIARTI000054363092 | article 306
theorem hie_01_0018 :
    (source 20261213 20260701 29990101 .an2 "289" &&
     absent 20261213 .cgi "306") = true := by decide +kernel

-- HIE-01-0019 | LEGIARTI000054363092 | article 309
theorem hie_01_0019 :
    (source 20261213 20260701 29990101 .an2 "289" &&
     absent 20261213 .cgi "309") = true := by decide +kernel

-- HIE-01-0020 | LEGIARTI000054363092 | articles 311 bis, 327 et 328
theorem hie_01_0020 :
    (source 20261213 20260701 29990101 .an2 "289" &&
     absent 20261213 .cgi "311-bis") = true := by decide +kernel

-- HIE-01-0021 | LEGIARTI000054363092 | articles 311 bis, 327 et 328
theorem hie_01_0021 :
    (source 20261213 20260701 29990101 .an2 "289" &&
     absent 20261213 .cgi "327") = true := by decide +kernel

-- HIE-01-0022 | LEGIARTI000054363092 | articles 302 M, 302 M bis et 302 M ter
theorem hie_01_0022 :
    (source 20261213 20260701 29990101 .an2 "289" &&
     absent 20261213 .cgi "302-M-ter") = true := by decide +kernel

-- HIE-01-0025 | LEGIARTI000006295668 | articles 199 undecies et 199 undecies A
theorem hie_01_0025 :
    (source 20261213 20020331 29990101 .an2 "294-A" &&
     absent 20261213 .cgi "199-undecies") = true := by decide +kernel

-- HIE-01-0026 | LEGIARTI000006294770 | articles 199 undecies et 199 undecies A
theorem hie_01_0026 :
    (source 20261213 20020331 29990101 .an2 "294-E" &&
     absent 20261213 .cgi "199-undecies") = true := by decide +kernel

-- HIE-01-0027 | LEGIARTI000022151697 | article 885 I bis
theorem hie_01_0027 :
    (source 20261213 20100501 29990101 .an2 "301-J" &&
     absent 20261213 .cgi "885-I-bis") = true := by decide +kernel

-- HIE-01-0028 | LEGIARTI000006294820 | article 1411
theorem hie_01_0028 :
    (source 20261213 19990331 29990101 .an2 "310-H" &&
     absent 20261213 .cgi "1411") = true := by decide +kernel

-- HIE-01-0029 | LEGIARTI000044174720 | article 1649 quater C
theorem hie_01_0029 :
    (source 20261213 20211009 29990101 .an2 "371-A-bis" &&
     absent 20261213 .cgi "1649-quater-C") = true := by decide +kernel

-- HIE-01-0030 | LEGIARTI000044176875 | article 1649 quater C
theorem hie_01_0030 :
    (source 20261213 20211009 29990101 .an2 "371-A" &&
     absent 20261213 .cgi "1649-quater-C") = true := by decide +kernel

-- HIE-01-0031 | LEGIARTI000033238661 | article 1649 quater E
theorem hie_01_0031 :
    (source 20261213 20190101 29990101 .an2 "371-B" &&
     absent 20261213 .cgi "1649-quater-E") = true := by decide +kernel

-- HIE-01-0032 | LEGIARTI000033238655 | article 1649 quater E
theorem hie_01_0032 :
    (source 20261213 20161014 29990101 .an2 "371-C" &&
     absent 20261213 .cgi "1649-quater-E") = true := by decide +kernel

-- HIE-01-0033 | LEGIARTI000033240703 | article 1649 quater C
theorem hie_01_0033 :
    (source 20261213 20190101 29990101 .an2 "371-E" &&
     absent 20261213 .cgi "1649-quater-C") = true := by decide +kernel

-- HIE-01-0035 | LEGIARTI000033240703 | article 1649 quater E
theorem hie_01_0035 :
    (source 20261213 20190101 29990101 .an2 "371-E" &&
     absent 20261213 .cgi "1649-quater-E") = true := by decide +kernel

-- HIE-01-0036 | LEGIARTI000033238633 | article 1649 quater E
theorem hie_01_0036 :
    (source 20261213 20161014 29990101 .an2 "371-EA" &&
     absent 20261213 .cgi "1649-quater-E") = true := by decide +kernel

-- HIE-01-0037 | LEGIARTI000033238602 | article 1649 quater E bis
theorem hie_01_0037 :
    (source 20261213 20161014 29990101 .an2 "371-LA" &&
     absent 20261213 .cgi "1649-quater-E-bis") = true := by decide +kernel

-- HIE-01-0038 | LEGIARTI000044174772 | article 1649 quater F
theorem hie_01_0038 :
    (source 20261213 20211009 29990101 .an2 "371-M-bis" &&
     absent 20261213 .cgi "1649-quater-F") = true := by decide +kernel

-- HIE-01-0039 | LEGIARTI000044176865 | article 1649 quater F
theorem hie_01_0039 :
    (source 20261213 20211009 29990101 .an2 "371-M" &&
     absent 20261213 .cgi "1649-quater-F") = true := by decide +kernel

-- HIE-01-0040 | LEGIARTI000033238577 | article 1649 quater H
theorem hie_01_0040 :
    (source 20261213 20190101 29990101 .an2 "371-N" &&
     absent 20261213 .cgi "1649-quater-H") = true := by decide +kernel

-- HIE-01-0041 | LEGIARTI000033238571 | article 1649 quater H
theorem hie_01_0041 :
    (source 20261213 20161014 29990101 .an2 "371-O" &&
     absent 20261213 .cgi "1649-quater-H") = true := by decide +kernel

-- HIE-01-0042 | LEGIARTI000033240761 | article 1649 quater F
theorem hie_01_0042 :
    (source 20261213 20190101 29990101 .an2 "371-Q" &&
     absent 20261213 .cgi "1649-quater-F") = true := by decide +kernel

-- HIE-01-0043 | LEGIARTI000033240761 | article 1649 quater H
theorem hie_01_0043 :
    (source 20261213 20190101 29990101 .an2 "371-Q" &&
     absent 20261213 .cgi "1649-quater-H") = true := by decide +kernel

-- HIE-01-0044 | LEGIARTI000033240761 | article 1649 quater H
theorem hie_01_0044 :
    (source 20261213 20190101 29990101 .an2 "371-Q" &&
     absent 20261213 .cgi "1649-quater-H") = true := by decide +kernel

-- HIE-01-0045 | LEGIARTI000006295081 | article 1649 quater F
theorem hie_01_0045 :
    (source 20261213 19790701 29990101 .an2 "371-X" &&
     absent 20261213 .cgi "1649-quater-F") = true := by decide +kernel

-- HIE-01-0046 | LEGIARTI000033238671 | article 1649 quater K ter
theorem hie_01_0046 :
    (source 20261213 20161014 29990101 .an2 "371-Z-bis" &&
     absent 20261213 .cgi "1649-quater-K-ter") = true := by decide +kernel

-- HIE-01-0047 | LEGIARTI000033238703 | article 1649 quater K ter
theorem hie_01_0047 :
    (source 20261213 20161014 29990101 .an2 "371-Z-quater" &&
     absent 20261213 .cgi "1649-quater-K-ter") = true := by decide +kernel

-- HIE-01-0048 | LEGIARTI000033238677 | article 1649 quater E bis
theorem hie_01_0048 :
    (source 20261213 20161014 29990101 .an2 "371-Z-quindecies" &&
     absent 20261213 .cgi "1649-quater-E-bis") = true := by decide +kernel

-- HIE-01-0049 | LEGIARTI000033238674 | article 1649 quater F
theorem hie_01_0049 :
    (source 20261213 20161014 29990101 .an2 "371-Z-sexdecies" &&
     absent 20261213 .cgi "1649-quater-F") = true := by decide +kernel

-- HIE-01-0050 | LEGIARTI000033238768 | article 1649 quater L
theorem hie_01_0050 :
    (source 20261213 20161014 29990101 .an2 "371-bis-A" &&
     absent 20261213 .cgi "1649-quater-L") = true := by decide +kernel

-- HIE-01-0051 | LEGIARTI000033230802 | articles 1649 quater L et 1649 quater M
theorem hie_01_0051 :
    (source 20261213 20190101 29990101 .an2 "371-bis-C-bis" &&
     absent 20261213 .cgi "1649-quater-L") = true := by decide +kernel

-- HIE-01-0052 | LEGIARTI000033230802 | articles 1649 quater L et 1649 quater M
theorem hie_01_0052 :
    (source 20261213 20190101 29990101 .an2 "371-bis-C-bis" &&
     absent 20261213 .cgi "1649-quater-M") = true := by decide +kernel

-- HIE-01-0053 | LEGIARTI000024182220 | article 1649 quater L
theorem hie_01_0053 :
    (source 20261213 20110612 29990101 .an2 "371-bis-D" &&
     absent 20261213 .cgi "1649-quater-L") = true := by decide +kernel

-- HIE-01-0054 | LEGIARTI000033238749 | articles 1649 quater E et 1649 quater H
theorem hie_01_0054 :
    (source 20261213 20161014 29990101 .an2 "371-bis-F" &&
     absent 20261213 .cgi "1649-quater-E") = true := by decide +kernel

-- HIE-01-0055 | LEGIARTI000033238749 | articles 1649 quater E et 1649 quater H
theorem hie_01_0055 :
    (source 20261213 20161014 29990101 .an2 "371-bis-F" &&
     absent 20261213 .cgi "1649-quater-H") = true := by decide +kernel

-- HIE-01-0056 | LEGIARTI000022006310 | article 1649 quater L
theorem hie_01_0056 :
    (source 20261213 20100322 29990101 .an2 "371-bis-J" &&
     absent 20261213 .cgi "1649-quater-L") = true := by decide +kernel

-- HIE-01-0057 | LEGIARTI000033238711 | article 1649 quater L
theorem hie_01_0057 :
    (source 20261213 20161014 29990101 .an2 "371-bis-L" &&
     absent 20261213 .cgi "1649-quater-L") = true := by decide +kernel

-- HIE-01-0058 | LEGIARTI000033230872 | article 1649 quater L
theorem hie_01_0058 :
    (source 20261213 20161014 29990101 .an2 "371-bis-M" &&
     absent 20261213 .cgi "1649-quater-L") = true := by decide +kernel

-- HIE-01-0059 | LEGIARTI000033231158 | article 1649 quater N
theorem hie_01_0059 :
    (source 20261213 20161014 29990101 .an2 "371-ter-A" &&
     absent 20261213 .cgi "1649-quater-N") = true := by decide +kernel

-- HIE-01-0060 | LEGIARTI000033231171 | article 1649 quater N
theorem hie_01_0060 :
    (source 20261213 20161014 29990101 .an2 "371-ter-C" &&
     absent 20261213 .cgi "1649-quater-N") = true := by decide +kernel

-- HIE-01-0061 | LEGIARTI000006299039 | article 502
theorem hie_01_0061 :
    (source 20261213 20020331 29990101 .an3 "111-0-A" &&
     absent 20261213 .cgi "502") = true := by decide +kernel

-- HIE-01-0062 | LEGIARTI000054364291 | article 302 D
theorem hie_01_0062 :
    (source 20261213 20260701 29990101 .an3 "111-0-B" &&
     absent 20261213 .cgi "302-D") = true := by decide +kernel

-- HIE-01-0063 | LEGIARTI000028026910 | article 302 D
theorem hie_01_0063 :
    (source 20261213 20131015 29990101 .an3 "111-0-C" &&
     absent 20261213 .cgi "302-D") = true := by decide +kernel

-- HIE-01-0064 | LEGIARTI000029043440 | article 407
theorem hie_01_0064 :
    (source 20261213 20140530 29990101 .an3 "111-0-D" &&
     absent 20261213 .cgi "407") = true := by decide +kernel

-- HIE-01-0065 | LEGIARTI000006298857 | article 438
theorem hie_01_0065 :
    (source 20261213 20050706 29990101 .an3 "111-0-G" &&
     absent 20261213 .cgi "438") = true := by decide +kernel

-- HIE-01-0066 | LEGIARTI000030256475 | article 302 F bis
theorem hie_01_0066 :
    (source 20261213 20150401 29990101 .an3 "111-0-HD" &&
     absent 20261213 .cgi "302-F-bis") = true := by decide +kernel

-- HIE-01-0067 | LEGIARTI000030256475 | article 302 F bis
theorem hie_01_0067 :
    (source 20261213 20150401 29990101 .an3 "111-0-HD" &&
     absent 20261213 .cgi "302-F-bis") = true := by decide +kernel

-- HIE-01-0068 | LEGIARTI000022327996 | article 302 C
theorem hie_01_0068 :
    (source 20261213 20100611 29990101 .an3 "111-H-quaterdecies" &&
     absent 20261213 .cgi "302-C") = true := by decide +kernel

-- HIE-01-0069 | LEGIARTI000022327920 | articles 302 M et 302 M ter
theorem hie_01_0069 :
    (source 20261213 20100611 29990101 .an3 "111-H-septies" &&
     absent 20261213 .cgi "302-M-ter") = true := by decide +kernel

-- HIE-01-0070 | LEGIARTI000022327920 | article 403
theorem hie_01_0070 :
    (source 20261213 20100611 29990101 .an3 "111-H-septies" &&
     absent 20261213 .cgi "403") = true := by decide +kernel

-- HIE-01-0071 | LEGIARTI000022327977 | article 302 M ter
theorem hie_01_0071 :
    (source 20261213 20100611 29990101 .an3 "111-M" &&
     absent 20261213 .cgi "302-M-ter") = true := by decide +kernel

-- HIE-01-0072 | LEGIARTI000022327977 | articles 302 D à 302 U bis
theorem hie_01_0072 :
    (source 20261213 20100611 29990101 .an3 "111-M" &&
     absent 20261213 .cgi "302-D") = true := by decide +kernel

-- HIE-01-0073 | LEGIARTI000006298918 | article 403
theorem hie_01_0073 :
    (source 20261213 19970411 29990101 .an3 "169-0-A" &&
     absent 20261213 .cgi "403") = true := by decide +kernel

-- HIE-01-0074 | LEGIARTI000006298919 | article 435
theorem hie_01_0074 :
    (source 20261213 20060101 29990101 .an3 "171" &&
     absent 20261213 .cgi "435") = true := by decide +kernel

-- HIE-01-0075 | LEGIARTI000006298923 | article 520 A
theorem hie_01_0075 :
    (source 20261213 20070101 29990101 .an3 "178-0-bis-A" &&
     absent 20261213 .cgi "520-A") = true := by decide +kernel

-- HIE-01-0076 | LEGIARTI000037100724 | article 520 A
theorem hie_01_0076 :
    (source 20261213 20180623 29990101 .an3 "178-0-bis-B" &&
     absent 20261213 .cgi "520-A") = true := by decide +kernel

-- HIE-01-0077 | LEGIARTI000037100724 | article 520 A
theorem hie_01_0077 :
    (source 20261213 20180623 29990101 .an3 "178-0-bis-B" &&
     absent 20261213 .cgi "520-A") = true := by decide +kernel

-- HIE-01-0078 | LEGIARTI000022327971 | article 302 D
theorem hie_01_0078 :
    (source 20261213 20100611 29990101 .an3 "178-0-bis" &&
     absent 20261213 .cgi "302-D") = true := by decide +kernel

-- HIE-01-0079 | LEGIARTI000022327971 | article 438
theorem hie_01_0079 :
    (source 20261213 20100611 29990101 .an3 "178-0-bis" &&
     absent 20261213 .cgi "438") = true := by decide +kernel

-- HIE-01-0080 | LEGIARTI000006299128 | article 527
theorem hie_01_0080 :
    (source 20261213 20060723 29990101 .an3 "209-0-A" &&
     absent 20261213 .cgi "527") = true := by decide +kernel

-- HIE-01-0081 | LEGIARTI000051821306 | article 444
theorem hie_01_0081 :
    (source 20261213 20250701 29990101 .an3 "350-quater" &&
     absent 20261213 .cgi "444") = true := by decide +kernel

-- HIE-01-0082 | LEGIARTI000051821306 | article 570
theorem hie_01_0082 :
    (source 20261213 20250701 29990101 .an3 "350-quater" &&
     absent 20261213 .cgi "570") = true := by decide +kernel

-- HIE-01-0083 | LEGIARTI000051821306 | article 625
theorem hie_01_0083 :
    (source 20261213 20250701 29990101 .an3 "350-quater" &&
     absent 20261213 .cgi "625") = true := by decide +kernel

-- HIE-01-0084 | LEGIARTI000054364269 | article 571
theorem hie_01_0084 :
    (source 20261213 20260701 29990101 .an3 "350-quinquies" &&
     absent 20261213 .cgi "571") = true := by decide +kernel

-- HIE-01-0085 | LEGIARTI000024182514 | article 83 bis
theorem hie_01_0085 :
    (source 20261213 20110612 29990101 .an3 "38-septdecies-G" &&
     absent 20261213 .cgi "83-bis") = true := by decide +kernel

-- HIE-01-0086 | LEGIARTI000024182514 | article 83 bis
theorem hie_01_0086 :
    (source 20261213 20110612 29990101 .an3 "38-septdecies-G" &&
     absent 20261213 .cgi "83-bis") = true := by decide +kernel

-- HIE-01-0087 | LEGIARTI000006299703 | article 1003
theorem hie_01_0087 :
    (source 20261213 19790701 29990101 .an3 "387" &&
     absent 20261213 .cgi "1003") = true := by decide +kernel

-- HIE-01-0088 | LEGIARTI000006299706 | article 1002
theorem hie_01_0088 :
    (source 20261213 20060101 29990101 .an3 "388" &&
     absent 20261213 .cgi "1002") = true := by decide +kernel

-- HIE-01-0089 | LEGIARTI000006299706 | article 1002
theorem hie_01_0089 :
    (source 20261213 20060101 29990101 .an3 "388" &&
     absent 20261213 .cgi "1002") = true := by decide +kernel

-- HIE-01-0090 | LEGIARTI000042160752 | article 575 C
theorem hie_01_0090 :
    (source 20261213 20200725 29990101 .an3 "406-undecies" &&
     absent 20261213 .cgi "575-C") = true := by decide +kernel

-- HIE-01-0091 | LEGIARTI000006298085 | article 199 undecies
theorem hie_01_0091 :
    (source 20261213 19920704 29990101 .an3 "46-AG-octies" &&
     absent 20261213 .cgi "199-undecies") = true := by decide +kernel

-- HIE-01-0092 | LEGIARTI000006298085 | article 199 undecies
theorem hie_01_0092 :
    (source 20261213 19920704 29990101 .an3 "46-AG-octies" &&
     absent 20261213 .cgi "199-undecies") = true := by decide +kernel

-- HIE-01-0093 | LEGIARTI000006298083 | article 199 undecies
theorem hie_01_0093 :
    (source 20261213 19920704 29990101 .an3 "46-AG-sexies" &&
     absent 20261213 .cgi "199-undecies") = true := by decide +kernel

-- HIE-01-0094 | LEGIARTI000022179709 | article 200 quaterdecies
theorem hie_01_0094 :
    (source 20261213 20100501 29990101 .an3 "46-AZA-septies" &&
     absent 20261213 .cgi "200-quaterdecies") = true := by decide +kernel

-- HIE-01-0095 | LEGIARTI000018663273 | article 200 quaterdecies
theorem hie_01_0095 :
    (source 20261213 20080419 29990101 .an3 "46-AZA-sexies" &&
     absent 20261213 .cgi "200-quaterdecies") = true := by decide +kernel

-- HIE-01-0096 | LEGIARTI000049642443 | articles 44 octies, 44 octies A, 44 duodecies et 44 terdecies
theorem hie_01_0096 :
    (source 20261213 20240602 29990101 .an3 "46-quater-0-ZL" &&
     absent 20261213 .cgi "44-octies") = true := by decide +kernel

-- HIE-01-0097 | LEGIARTI000037100804 | article 990 C
theorem hie_01_0097 :
    (source 20261213 20180623 29990101 .an3 "49-D" &&
     absent 20261213 .cgi "990-C") = true := by decide +kernel

-- HIE-01-0098 | LEGIARTI000037100779 | article 990 A
theorem hie_01_0098 :
    (source 20261213 20180623 29990101 .an3 "49-I-bis" &&
     absent 20261213 .cgi "990-A") = true := by decide +kernel

-- HIE-01-0100 | LEGIARTI000006300874 | article 1565
theorem hie_01_0100 :
    (source 20261213 19790701 29990101 .an4 "124" &&
     absent 20261213 .cgi "1565") = true := by decide +kernel

-- HIE-01-0101 | LEGIARTI000006301654 | article 1561
theorem hie_01_0101 :
    (source 20261213 20050531 29990101 .an4 "126-F" &&
     absent 20261213 .cgi "1561") = true := by decide +kernel

-- HIE-01-0102 | LEGIARTI000006300884 | article 1564
theorem hie_01_0102 :
    (source 20261213 20071007 29990101 .an4 "131-A" &&
     absent 20261213 .cgi "1564") = true := by decide +kernel

-- HIE-01-0103 | LEGIARTI000006300884 | article 1559
theorem hie_01_0103 :
    (source 20261213 20071007 29990101 .an4 "131-A" &&
     absent 20261213 .cgi "1559") = true := by decide +kernel

-- HIE-01-0104 | LEGIARTI000006301663 | article 1565 bis
theorem hie_01_0104 :
    (source 20261213 19850101 29990101 .an4 "138" &&
     absent 20261213 .cgi "1565-bis") = true := by decide +kernel

-- HIE-01-0105 | LEGIARTI000006301670 | article 1563
theorem hie_01_0105 :
    (source 20261213 20020331 29990101 .an4 "145" &&
     absent 20261213 .cgi "1563") = true := by decide +kernel

-- HIE-01-0106 | LEGIARTI000030684923 | article 1560
theorem hie_01_0106 :
    (source 20261213 20150606 29990101 .an4 "147" &&
     absent 20261213 .cgi "1560") = true := by decide +kernel

-- HIE-01-0107 | LEGIARTI000051757572 | article 1791
theorem hie_01_0107 :
    (source 20261213 20250619 29990101 .an4 "151" &&
     absent 20261213 .cgi "1791") = true := by decide +kernel

-- HIE-01-0108 | LEGIARTI000006301681 | articles 1700
theorem hie_01_0108 :
    (source 20261213 19930105 29990101 .an4 "152" &&
     absent 20261213 .cgi "1700") = true := by decide +kernel

-- HIE-01-0109 | LEGIARTI000054359528 | articles 302 D, 302 G et 302 M à 302 P
theorem hie_01_0109 :
    (source 20261213 20260701 29990101 .an4 "164-AU" &&
     absent 20261213 .cgi "302-D") = true := by decide +kernel

-- HIE-01-0110 | LEGIARTI000006301047 | article 1649 quater F
theorem hie_01_0110 :
    (source 20261213 19790701 29990101 .an4 "164-F-quatervicies" &&
     absent 20261213 .cgi "1649-quater-F") = true := by decide +kernel

-- HIE-01-0117 | LEGIARTI000035423127 | article 438
theorem hie_01_0117 :
    (source 20261213 20170814 29990101 .an4 "50-0-K" &&
     absent 20261213 .cgi "438") = true := by decide +kernel

-- HIE-01-0118 | LEGIARTI000035423129 | article 438
theorem hie_01_0118 :
    (source 20261213 20170814 29990101 .an4 "50-0-L" &&
     absent 20261213 .cgi "438") = true := by decide +kernel

-- HIE-01-0119 | LEGIARTI000037106129 | article 417 bis
theorem hie_01_0119 :
    (source 20261213 20180623 29990101 .an4 "50-0-M" &&
     absent 20261213 .cgi "417-bis") = true := by decide +kernel

-- HIE-01-0120 | LEGIARTI000035423135 | article 438
theorem hie_01_0120 :
    (source 20261213 20170814 29990101 .an4 "50-0-O" &&
     absent 20261213 .cgi "438") = true := by decide +kernel

-- HIE-01-0121 | LEGIARTI000032694368 | articles 302 M et 302 M ter
theorem hie_01_0121 :
    (source 20261213 20160613 29990101 .an4 "50-00-C" &&
     absent 20261213 .cgi "302-M-ter") = true := by decide +kernel

-- HIE-01-0122 | LEGIARTI000032694368 | article 403
theorem hie_01_0122 :
    (source 20261213 20160613 29990101 .an4 "50-00-C" &&
     absent 20261213 .cgi "403") = true := by decide +kernel

-- HIE-01-0123 | LEGIARTI000032694360 | article 407
theorem hie_01_0123 :
    (source 20261213 20160613 29990101 .an4 "50-00-E" &&
     absent 20261213 .cgi "407") = true := by decide +kernel

-- HIE-01-0124 | LEGIARTI000051821545 | article 438
theorem hie_01_0124 :
    (source 20261213 20250630 29990101 .an4 "50-00-G" &&
     absent 20261213 .cgi "438") = true := by decide +kernel

-- HIE-01-0125 | LEGIARTI000051821545 | article 302 D
theorem hie_01_0125 :
    (source 20261213 20250630 29990101 .an4 "50-00-G" &&
     absent 20261213 .cgi "302-D") = true := by decide +kernel

-- HIE-01-0126 | LEGIARTI000051821545 | article 302 M ter
theorem hie_01_0126 :
    (source 20261213 20250630 29990101 .an4 "50-00-G" &&
     absent 20261213 .cgi "302-M-ter") = true := by decide +kernel

-- HIE-01-0127 | LEGIARTI000006301349 | article 297
theorem hie_01_0127 :
    (source 20261213 19860701 29990101 .an4 "50-duodecies-A" &&
     absent 20261213 .cgi "297") = true := by decide +kernel

-- HIE-01-0128 | LEGIARTI000006301349 | article 297
theorem hie_01_0128 :
    (source 20261213 19860701 29990101 .an4 "50-duodecies-A" &&
     absent 20261213 .cgi "297") = true := by decide +kernel

-- HIE-01-0129 | LEGIARTI000020786757 | article 520 A
theorem hie_01_0129 :
    (source 20261213 20090625 29990101 .an4 "50-septies" &&
     absent 20261213 .cgi "520-A") = true := by decide +kernel

-- HIE-01-0130 | LEGIARTI000006300458 | article 311 bis
theorem hie_01_0130 :
    (source 20261213 19790701 29990101 .an4 "51-A" &&
     absent 20261213 .cgi "311-bis") = true := by decide +kernel

-- HIE-01-0131 | LEGIARTI000006301404 | articles 303 à 520
theorem hie_01_0131 :
    (source 20261213 20060101 29990101 .an4 "51-sexies" &&
     absent 20261213 .cgi "303") = true := by decide +kernel

-- HIE-01-0132 | LEGIARTI000006301404 | articles 1746, 1810 et 1815
theorem hie_01_0132 :
    (source 20261213 20060101 29990101 .an4 "51-sexies" &&
     absent 20261213 .cgi "1810") = true := by decide +kernel

-- HIE-01-0133 | LEGIARTI000006301404 | article 1810
theorem hie_01_0133 :
    (source 20261213 20060101 29990101 .an4 "51-sexies" &&
     absent 20261213 .cgi "1810") = true := by decide +kernel

-- HIE-01-0134 | LEGIARTI000006301404 | article 1810
theorem hie_01_0134 :
    (source 20261213 20060101 29990101 .an4 "51-sexies" &&
     absent 20261213 .cgi "1810") = true := by decide +kernel

-- HIE-01-0135 | LEGIARTI000006301406 | article 349
theorem hie_01_0135 :
    (source 20261213 19790311 29990101 .an4 "52" &&
     absent 20261213 .cgi "349") = true := by decide +kernel

-- HIE-01-0136 | LEGIARTI000006300480 | article 444
theorem hie_01_0136 :
    (source 20261213 20010331 29990101 .an4 "54-0-A" &&
     absent 20261213 .cgi "444") = true := by decide +kernel

-- HIE-01-0137 | LEGIARTI000006300607 | article 575
theorem hie_01_0137 :
    (source 20261213 19790701 29990101 .an4 "56-AB" &&
     absent 20261213 .cgi "575") = true := by decide +kernel

-- HIE-01-0138 | LEGIARTI000006300610 | article 570
theorem hie_01_0138 :
    (source 20261213 20060215 29990101 .an4 "56-AC" &&
     absent 20261213 .cgi "570") = true := by decide +kernel

-- HIE-01-1d64f94216fa4637 | LEGIARTI000006298592 | article 244 quater M
theorem hie_01_1d64f94216fa4637 :
    (source 20261108 20060825 20261123 .an3 "49-septies-ZF" &&
     absent 20261108 .cgi "244-quater-M") = true := by decide +kernel

-- HIE-01-2d657c692b4b6ff1 | LEGIARTI000006298593 | article 244 quater M
theorem hie_01_2d657c692b4b6ff1 :
    (source 20261108 20060825 20261123 .an3 "49-septies-ZG" &&
     absent 20261108 .cgi "244-quater-M") = true := by decide +kernel

-- HIE-01-39a193537b79e0fa | LEGIARTI000032362648 | articles 199 ter L, 220 N et 244 quater M
theorem hie_01_39a193537b79e0fa :
    (source 20261108 20160403 20261123 .an3 "49-septies-ZH" &&
     absent 20261108 .cgi "244-quater-M") = true := by decide +kernel

-- HIE-01-5a1fd02209fa51d7 | LEGIARTI000006298589 | article 244 quater M
theorem hie_01_5a1fd02209fa51d7 :
    (source 20261108 20060825 20261123 .an3 "49-septies-ZC" &&
     absent 20261108 .cgi "244-quater-M") = true := by decide +kernel

-- HIE-01-7955717ce0c40438 | LEGIARTI000051762558 | article 220 quater
theorem hie_01_7955717ce0c40438 :
    (source 20261108 20250619 20261123 .an3 "46-quater-0-W" &&
     absent 20261108 .cgi "220-quater") = true := by decide +kernel

-- HIE-01-9bd60b86146aeabc | LEGIARTI000051762566 | article 220 quater
theorem hie_01_9bd60b86146aeabc :
    (source 20261108 20250619 20261123 .an3 "46-quater-0-S" &&
     absent 20261108 .cgi "220-quater") = true := by decide +kernel

-- HIE-01-acbeaa0910d29c26 | LEGIARTI000032362648 | articles 199 ter L, 220 N et 244 quater M
theorem hie_01_acbeaa0910d29c26 :
    (source 20261108 20160403 20261123 .an3 "49-septies-ZH" &&
     absent 20261108 .cgi "199-ter-L") = true := by decide +kernel

-- HIE-01-c5368de861b9a43b | LEGIARTI000032362648 | articles 199 ter L, 220 N et 244 quater M
theorem hie_01_c5368de861b9a43b :
    (source 20261108 20160403 20261123 .an3 "49-septies-ZH" &&
     absent 20261108 .cgi "220-N") = true := by decide +kernel

-- LOG-01-0002 | LEGIARTI000006300790 | articles 164 L à 164 A
theorem log_01_0002 :
    (source 20261213 19790701 29990101 .an4 "73" &&
     Nat.blt 'A'.toNat 'L'.toNat && present 20261213 .an4 (cle "164-L") && absent 20261213 .an4 "164-A") = true := by decide +kernel

-- REF-01-0001 | LEGIARTI000006305820 | articles 199 undecies et 199 undecies A
theorem ref_01_0001 :
    (source 20261213 20020331 29990101 .cgi "1055-bis" &&
     absent 20261213 .cgi "199-undecies") = true := by decide +kernel

-- REF-01-0002 | LEGIARTI000049107087 | article 952
theorem ref_01_0002 :
    (source 20261213 19500430 22220222 .cgi "1167" &&
     absent 20261213 .cgi "952") = true := by decide +kernel

-- REF-01-0003 | LEGIARTI000048846633 | article 1385
theorem ref_01_0003 :
    (source 20261213 20231231 29990101 .cgi "1388-bis" &&
     absent 20261213 .cgi "1385") = true := by decide +kernel

-- REF-01-0004 | LEGIARTI000006306074 | articles 860 et 861
theorem ref_01_0004 :
    (source 20261213 19940902 29990101 .cgi "1402" &&
     absent 20261213 .cgi "861") = true := by decide +kernel

-- REF-01-0007 | LEGIARTI000006307388 | article 160
theorem ref_01_0007 :
    (source 20261213 20040101 29990101 .cgi "150-A-bis" &&
     absent 20261213 .cgi "160") = true := by decide +kernel

-- REF-01-0009 | LEGIARTI000042654123 | art. 310 ter à 310 vicies
theorem ref_01_0009 :
    (source 20261213 20201209 20270101 .cgi "1515" &&
     absent 20261213 .an2 "310-ter") = true := by decide +kernel

-- REF-01-0010 | LEGIARTI000042654123 | art. 310 ter à 310 vicies
theorem ref_01_0010 :
    (source 20261213 20201209 20270101 .cgi "1515" &&
     absent 20261213 .an2 "310-vicies") = true := by decide +kernel

-- Intervalle cible fourni pour 1609 bis | LEGIARTI000006312331
-- REF-01-0024 | LEGIARTI000034596360 | articles 1379,1586,1599 bis, 1609 bis, 1609 quinquies C, 1609 nonies B et 1609 nonies C
theorem ref_01_0024 :
    (source 20261213 20170505 29990101 .cgi "1640-B" &&
     Nat.ble 20000331 20100101 && Nat.blt 20100101 20110101 && Nat.ble 20000331 20101231 && Nat.blt 20101231 20110101) = true := by decide +kernel

-- REF-01-0025 | LEGIARTI000034596360 | articles 1379,1586,1599 bis, 1609 bis, 1609 quinquies C, 1609 nonies B et 1609 nonies C
theorem ref_01_0025 :
    (source 20261213 20170505 29990101 .cgi "1640-B" &&
     absent 20261213 .cgi "1609-nonies-B") = true := by decide +kernel

-- REF-01-0026 | LEGIARTI000034596360 | article 1599 quinquies
theorem ref_01_0026 :
    (source 20261213 20170505 29990101 .cgi "1640-B" &&
     absent 20261213 .cgi "1599-quinquies") = true := by decide +kernel

-- REF-01-0027 | LEGIARTI000034596360 | article 1599 quinquies
theorem ref_01_0027 :
    (source 20261213 20170505 29990101 .cgi "1640-B" &&
     absent 20261213 .cgi "1599-quinquies") = true := by decide +kernel

-- REF-01-0029 | LEGIARTI000047623370 | article 1648 D
theorem ref_01_0029 :
    (source 20261213 20230603 29990101 .cgi "1640-C" &&
     absent 20261213 .cgi "1648-D") = true := by decide +kernel

-- REF-01-0030 | LEGIARTI000047623370 | article 1648 D
theorem ref_01_0030 :
    (source 20261213 20230603 29990101 .cgi "1640-C" &&
     absent 20261213 .cgi "1648-D") = true := by decide +kernel

-- REF-01-0031 | LEGIARTI000047623370 | article 1648 D
theorem ref_01_0031 :
    (source 20261213 20230603 29990101 .cgi "1640-C" &&
     absent 20261213 .cgi "1648-D") = true := by decide +kernel

-- REF-01-0034 | LEGIARTI000053546085 | articles 1464,1464 A, 1464 F, 1464 H, 1464 İ, 1464 M, 1469 A quater, 1518 A, 1518 A ter, 1518 A quater et 1647 D
theorem ref_01_0034 :
    (source 20261213 20260221 29990101 .cgi "1640" &&
     absent 20261213 .cgi "1469-A-quater") = true := by decide +kernel

-- REF-01-0035 | LEGIARTI000053546085 | articles 1466 B, 1466 B bis, 1466 D, 1466 E, 1466 F et 1478 bis
theorem ref_01_0035 :
    (source 20261213 20260221 29990101 .cgi "1640" &&
     absent 20261213 .cgi "1466-E") = true := by decide +kernel

-- REF-01-0036 | LEGIARTI000053546085 | articles 1464, 1464 A, 1464 F, 1464 H, 1464 I, 1464 I bis, 1464 M, 1469 A quater, 1518 A et 1647 D
theorem ref_01_0036 :
    (source 20261213 20260221 29990101 .cgi "1640" &&
     absent 20261213 .cgi "1469-A-quater") = true := by decide +kernel

-- REF-01-0037 | LEGIARTI000048638140 | article 1810
theorem ref_01_0037 :
    (source 20261213 20250701 20290101 .cgi "1649-quater-0-B-bis" &&
     absent 20261213 .cgi "1810") = true := by decide +kernel

-- REF-01-0038 | LEGIARTI000029355581 | article 235 ter ZAA
theorem ref_01_0038 :
    (source 20261213 20150101 29990101 .cgi "1668-B" &&
     absent 20261213 .cgi "235-ter-ZAA") = true := by decide +kernel

-- REF-01-0039 | LEGIARTI000029355581 | article 235 ter ZAA
theorem ref_01_0039 :
    (source 20261213 20150101 29990101 .cgi "1668-B" &&
     absent 20261213 .cgi "235-ter-ZAA") = true := by decide +kernel

-- REF-01-0047 | LEGIARTI000046201218 | articles 1664 et 1681 A
theorem ref_01_0047 :
    (source 20261213 20230101 29990101 .cgi "1691-ter" &&
     absent 20261213 .cgi "1664") = true := by decide +kernel

-- REF-01-0049 | LEGIARTI000051803375 | article 302 D
theorem ref_01_0049 :
    (source 20261213 20250619 22220222 .cgi "1698-C" &&
     absent 20261213 .cgi "302-D") = true := by decide +kernel

-- REF-01-0050 | LEGIARTI000053546807 | art. 246, 252
theorem ref_01_0050 :
    (source 20261213 20260221 29990101 .cgi "1723-ter" &&
     absent 20261213 .an3 "246") = true := by decide +kernel

-- REF-01-0051 | LEGIARTI000053546807 | art. 246, 252
theorem ref_01_0051 :
    (source 20261213 20260221 29990101 .cgi "1723-ter" &&
     absent 20261213 .an3 "252") = true := by decide +kernel

-- REF-01-0052 | LEGIARTI000048834124 | article L. 38
theorem ref_01_0052 :
    (source 20261213 20231231 29990101 .cgi "1735-quater" &&
     absent 20261213 .lpf "L38") = true := by decide +kernel

-- REF-01-0053 | LEGIARTI000038314793 | art. 384 septies-0 A à 384 septies-0 D et 384 septies-0 I à 384 septies-0 K
theorem ref_01_0053 :
    (source 20261213 20190325 29990101 .cgi "1741-A" &&
     absent 20261213 .an2 "384-septies-0-K") = true := by decide +kernel

-- REF-01-0054 | LEGIARTI000047861093 | articles L. 286 B et L. 286 BA
theorem ref_01_0054 :
    (source 20261213 20230720 20290101 .cgi "1751-A" &&
     absent 20261213 .lpf "L286-BA") = true := by decide +kernel

-- REF-01-0055 | LEGIARTI000048639294 | articles 1789 et 1790,1810 et 1815
theorem ref_01_0055 :
    (source 20261213 20250701 29990101 .cgi "1753" &&
     absent 20261213 .cgi "1810") = true := by decide +kernel

-- REF-01-0056 | LEGIARTI000048639294 | articles 1789 et 1790,1810 et 1815
theorem ref_01_0056 :
    (source 20261213 20250701 29990101 .cgi "1753" &&
     absent 20261213 .cgi "1815") = true := by decide +kernel

-- REF-01-0057 | LEGIARTI000053881343 | article 1791
theorem ref_01_0057 :
    (source 20261213 20260501 20270101 .cgi "1791-bis" &&
     absent 20261213 .cgi "1791") = true := by decide +kernel

-- REF-01-0058 | LEGIARTI000048639271 | article 1791
theorem ref_01_0058 :
    (source 20261213 20250701 29990101 .cgi "1795-bis" &&
     absent 20261213 .cgi "1791") = true := by decide +kernel

-- Intervalle cible fourni pour 1594 I bis | LEGIARTI000030783679
-- REF-01-0059 | LEGIARTI000053543390 | article 1594
theorem ref_01_0059 :
    (source 20261213 20260221 29990101 .cgi "1840-G-ter" &&
     Nat.ble 20150606 20260221 && Nat.blt 20260221 29990101 && Nat.ble 20150606 20261213 && Nat.blt 20261213 29990101) = true := by decide +kernel

-- REF-01-0060 | LEGIARTI000049493915 | article 1666
theorem ref_01_0060 :
    (source 20261213 19541019 22220222 .cgi "1847" &&
     absent 20261213 .cgi "1666") = true := by decide +kernel

-- REF-01-0061 | LEGIARTI000049258033 | article 1898
theorem ref_01_0061 :
    (source 20261213 19500430 22220222 .cgi "1897" &&
     absent 20261213 .cgi "1898") = true := by decide +kernel

-- REF-01-0062 | LEGIARTI000044072896 | articles L. 196 et L. 197
theorem ref_01_0062 :
    (source 20261213 20230101 20270101 .cgi "1929-quater" &&
     absent 20261213 .lpf "L196") = true := by decide +kernel

-- REF-01-0063 | LEGIARTI000044072896 | articles L. 196 et L. 197
theorem ref_01_0063 :
    (source 20261213 20230101 20270101 .cgi "1929-quater" &&
     absent 20261213 .lpf "L197") = true := by decide +kernel

-- REF-01-0064 | LEGIARTI000046892900 | article 217 undecies et 66
theorem ref_01_0064 :
    source 20261213 20260101 29990101 .cgi "199-undecies-B" = true := by decide +kernel

-- REF-01-0065 | LEGIARTI000042912650 | article 244 quater Q
theorem ref_01_0065 :
    (source 20261213 20220101 29990101 .cgi "217-duodecies" &&
     absent 20261213 .cgi "244-quater-Q") = true := by decide +kernel

-- REF-01-0066 | LEGIARTI000046893133 | articles 199 undecies ou 199 undecies A
theorem ref_01_0066 :
    (source 20261213 20260101 29990101 .cgi "217-undecies" &&
     absent 20261213 .cgi "199-undecies") = true := by decide +kernel

-- REF-01-0068 | LEGIARTI000006304076 | art. 39 EA et 50 A
theorem ref_01_0068 :
    (source 20261213 19851231 29990101 .cgi "238-septies-C" &&
     absent 20261213 .an2 "39-EA") = true := by decide +kernel

-- REF-01-0069 | LEGIARTI000006309155 | art. 39 quinquies C, 40 quinquies et 93 ter
theorem ref_01_0069 :
    (source 20261213 20010331 29990101 .cgi "239-quater" &&
     absent 20261213 .cgi "40-quinquies") = true := by decide +kernel

-- REF-01-0072 | LEGIARTI000041535200 | article 564 undecies
theorem ref_01_0072 :
    (source 20261213 20260101 29990101 .cgi "302-B" &&
     absent 20261213 .cgi "564-undecies") = true := by decide +kernel

-- REF-01-0073 | LEGIARTI000041535200 | article 438
theorem ref_01_0073 :
    (source 20261213 20260101 29990101 .cgi "302-B" &&
     absent 20261213 .cgi "438") = true := by decide +kernel

-- REF-01-0074 | LEGIARTI000041535200 | articles 402 bis, 403,575 et 575 E
theorem ref_01_0074 :
    (source 20261213 20260101 29990101 .cgi "302-B" &&
     absent 20261213 .cgi "402-bis") = true := by decide +kernel

-- REF-01-0075 | LEGIARTI000041535200 | articles 402 bis, 403,575 et 575 E
theorem ref_01_0075 :
    (source 20261213 20260101 29990101 .cgi "302-B" &&
     absent 20261213 .cgi "403") = true := by decide +kernel

-- REF-01-0076 | LEGIARTI000041535200 | articles 402 bis, 403,575 et 575 E
theorem ref_01_0076 :
    (source 20261213 20260101 29990101 .cgi "302-B" &&
     absent 20261213 .cgi "575") = true := by decide +kernel

-- REF-01-0077 | LEGIARTI000041535200 | article 520 A
theorem ref_01_0077 :
    (source 20261213 20260101 29990101 .cgi "302-B" &&
     absent 20261213 .cgi "520-A") = true := by decide +kernel

-- REF-01-0078 | LEGIARTI000041472187 | articles 302 M et 508 à 513
theorem ref_01_0078 :
    (source 20261213 20210101 22220222 .cgi "302-D-bis" &&
     absent 20261213 .cgi "513") = true := by decide +kernel

-- REF-01-0079 | LEGIARTI000041472187 | articles 575, 575 E et 575 E bis
theorem ref_01_0079 :
    (source 20261213 20210101 22220222 .cgi "302-D-bis" &&
     absent 20261213 .cgi "575") = true := by decide +kernel

-- REF-01-0080 | LEGIARTI000041472187 | articles 575, 575 E et 575 E bis
theorem ref_01_0080 :
    (source 20261213 20210101 22220222 .cgi "302-D-bis" &&
     absent 20261213 .cgi "575-E-bis") = true := by decide +kernel

-- REF-01-0081 | LEGIARTI000043829226 | article 302 F bis
theorem ref_01_0081 :
    (source 20261213 20210721 22220222 .cgi "302-F-ter" &&
     absent 20261213 .cgi "302-F-bis") = true := by decide +kernel

-- REF-01-0082 | LEGIARTI000043829226 | article 302 D
theorem ref_01_0082 :
    (source 20261213 20210721 22220222 .cgi "302-F-ter" &&
     absent 20261213 .cgi "302-D") = true := by decide +kernel

-- REF-01-0084 | LEGIARTI000050085168 | article 302 M ter
theorem ref_01_0084 :
    (source 20261213 20220101 22220222 .cgi "302-G" &&
     absent 20261213 .cgi "302-M-ter") = true := by decide +kernel

-- REF-01-0085 | LEGIARTI000050085168 | article 302 M ter
theorem ref_01_0085 :
    (source 20261213 20220101 22220222 .cgi "302-G" &&
     absent 20261213 .cgi "302-M-ter") = true := by decide +kernel

-- REF-01-0086 | LEGIARTI000021664269 | article 302 L
theorem ref_01_0086 :
    (source 20261213 20100401 22220222 .cgi "302-H-quater" &&
     absent 20261213 .cgi "302-L") = true := by decide +kernel

-- REF-01-0087 | LEGIARTI000036365498 | articles 327 et 329 à 330
theorem ref_01_0087 :
    (source 20261213 20180101 22220222 .cgi "302-M-bis" &&
     absent 20261213 .cgi "327") = true := by decide +kernel

-- REF-01-0088 | LEGIARTI000042623631 | article 302 L
theorem ref_01_0088 :
    (source 20261213 20201205 22220222 .cgi "302-M" &&
     absent 20261213 .cgi "302-L") = true := by decide +kernel

-- REF-01-0089 | LEGIARTI000041472195 | article 302 M quater
theorem ref_01_0089 :
    (source 20261213 20200101 22220222 .cgi "302-V-bis" &&
     absent 20261213 .cgi "302-M-quater") = true := by decide +kernel

-- REF-01-0090 | LEGIARTI000053544761 | articles 199 nonies à 199 undecies A
theorem ref_01_0090 :
    (source 20261213 20260221 20270101 .cgi "31" &&
     absent 20261213 .cgi "199-nonies") = true := by decide +kernel

-- REF-01-0091 | LEGIARTI000053544761 | articles 199 undecies ou 199 undecies A
theorem ref_01_0091 :
    (source 20261213 20260221 20270101 .cgi "31" &&
     absent 20261213 .cgi "199-undecies") = true := by decide +kernel

-- REF-01-0092 | LEGIARTI000053544761 | articles 199 undecies ou 199 undecies A
theorem ref_01_0092 :
    (source 20261213 20260221 20270101 .cgi "31" &&
     absent 20261213 .cgi "199-undecies") = true := by decide +kernel

-- REF-01-0093 | LEGIARTI000006309757 | art. 57 à 63, 65, 91
theorem ref_01_0093 :
    (source 20261213 19921231 22220222 .cgi "312" &&
     absent 20261213 .an1 "91") = true := by decide +kernel

-- REF-01-0094 | LEGIARTI000006309757 | art. R. 32-1 et R. 32-2
theorem ref_01_0094 :
    (source 20261213 19921231 22220222 .cgi "312" &&
     absent 20261213 .lpf "R32-1") = true := by decide +kernel

-- REF-01-0095 | LEGIARTI000006309757 | art. R. 32-1 et R. 32-2
theorem ref_01_0095 :
    (source 20261213 19921231 22220222 .cgi "312" &&
     absent 20261213 .lpf "R32-2") = true := by decide +kernel

-- REF-01-0096 | LEGIARTI000031781366 | articles 302 M, 302 M bis ou 302 M ter
theorem ref_01_0096 :
    (source 20261213 20170701 22220222 .cgi "321" &&
     absent 20261213 .cgi "302-M-ter") = true := by decide +kernel

-- REF-01-0097 | LEGIARTI000006305011 | articles 315 et 316
theorem ref_01_0097 :
    (source 20261213 19500430 22220222 .cgi "332" &&
     absent 20261213 .cgi "315") = true := by decide +kernel

-- REF-01-0098 | LEGIARTI000006305011 | articles 315 et 316
theorem ref_01_0098 :
    (source 20261213 19500430 22220222 .cgi "332" &&
     absent 20261213 .cgi "316") = true := by decide +kernel

-- REF-01-0100 | LEGIARTI000048805546 | art. 16 C et 16 D
theorem ref_01_0100 :
    (source 20261213 20240101 22220222 .cgi "39-quinquies-G" &&
     absent 20261213 .an2 "16-D") = true := by decide +kernel

-- REF-01-0103 | LEGIARTI000031781361 | article 302 M ter
theorem ref_01_0103 :
    (source 20261213 20170701 22220222 .cgi "441" &&
     absent 20261213 .cgi "302-M-ter") = true := by decide +kernel

-- REF-01-0104 | LEGIARTI000031781342 | articles 302 M bis et 302 M ter
theorem ref_01_0104 :
    (source 20261213 20170701 22220222 .cgi "455" &&
     absent 20261213 .cgi "302-M-ter") = true := by decide +kernel

-- REF-01-0105 | LEGIARTI000006309990 | article 535
theorem ref_01_0105 :
    (source 20261213 20040701 22220222 .cgi "524" &&
     absent 20261213 .cgi "535") = true := by decide +kernel

-- REF-01-0106 | LEGIARTI000006309990 | article 535
theorem ref_01_0106 :
    (source 20261213 20040701 22220222 .cgi "524" &&
     absent 20261213 .cgi "535") = true := by decide +kernel

-- REF-01-0107 | LEGIARTI000006309990 | article 535
theorem ref_01_0107 :
    (source 20261213 20040701 22220222 .cgi "524" &&
     absent 20261213 .cgi "535") = true := by decide +kernel

-- REF-01-0108 | LEGIARTI000041469648 | article 302 C
theorem ref_01_0108 :
    (source 20261213 20200101 22220222 .cgi "575-E" &&
     absent 20261213 .cgi "302-C") = true := by decide +kernel

-- REF-01-0109 | LEGIARTI000041469648 | article 302 C
theorem ref_01_0109 :
    (source 20261213 20200101 22220222 .cgi "575-E" &&
     absent 20261213 .cgi "302-C") = true := by decide +kernel

-- REF-01-0111 | LEGIARTI000006310169 | art. 349
theorem ref_01_0111 :
    (source 20261213 19820101 29990101 .cgi "667" &&
     absent 20261213 .an3 "349") = true := by decide +kernel

-- REF-01-0112 | LEGIARTI000022200706 | art. 38 sexdecies A à 38 sexdecies J, 38 sexdecies JE à 38 sexdecies OD, 38 sexdecies P à 38 sexdecies RA
theorem ref_01_0112 :
    (source 20261213 20100501 29990101 .cgi "72" &&
     absent 20261213 .an3 "38-sexdecies-J") = true := by decide +kernel

-- REF-01-0113 | LEGIARTI000022200706 | art. 38 sexdecies A à 38 sexdecies J, 38 sexdecies JE à 38 sexdecies OD, 38 sexdecies P à 38 sexdecies RA
theorem ref_01_0113 :
    (source 20261213 20100501 29990101 .cgi "72" &&
     absent 20261213 .an3 "38-sexdecies-RA") = true := by decide +kernel

-- REF-01-0114 | LEGIARTI000051149498 | articles 199 undecies et 199 undecies A
theorem ref_01_0114 :
    (source 20261213 20250209 29990101 .cgi "793" &&
     absent 20261213 .cgi "199-undecies") = true := by decide +kernel

-- REF-01-0115 | LEGIARTI000051149498 | articles 199 undecies et 199 undecies A
theorem ref_01_0115 :
    (source 20261213 20250209 29990101 .cgi "793" &&
     absent 20261213 .cgi "199-undecies") = true := by decide +kernel

-- REF-01-0116 | LEGIARTI000051149498 | articles 710 et 711
theorem ref_01_0116 :
    (source 20261213 20250209 29990101 .cgi "793" &&
     absent 20261213 .cgi "710") = true := by decide +kernel

-- REF-01-0117 | LEGIARTI000051149498 | articles 710 et 711
theorem ref_01_0117 :
    (source 20261213 20250209 29990101 .cgi "793" &&
     absent 20261213 .cgi "711") = true := by decide +kernel

-- REF-01-0118 | LEGIARTI000051149498 | article 199 decies B
theorem ref_01_0118 :
    (source 20261213 20250209 29990101 .cgi "793" &&
     absent 20261213 .cgi "199-decies-B") = true := by decide +kernel

-- REF-01-0120 | LEGIARTI000051821246 | article R. 30-1
theorem ref_01_0120 :
    (source 20261213 20250701 29990101 .an1 "37" &&
     absent 20261213 .lpf "R30-1") = true := by decide +kernel

-- REF-01-0121 | LEGIARTI000006293313 | article R. 32-1
theorem ref_01_0121 :
    (source 20261213 20020331 29990101 .an1 "67" &&
     absent 20261213 .lpf "R32-1") = true := by decide +kernel

-- REF-01-0122 | LEGIARTI000032881261 | article R. 32-2
theorem ref_01_0122 :
    (source 20261213 20160710 29990101 .an1 "79" &&
     absent 20261213 .lpf "R32-2") = true := by decide +kernel

-- REF-01-0125 | LEGIARTI000024182260 | article 264
theorem ref_01_0125 :
    (source 20261213 20110612 29990101 .an2 "263" &&
     absent 20261213 .an2 "264") = true := by decide +kernel

-- REF-01-0126 | LEGIARTI000006295611 | article 204 quater
theorem ref_01_0126 :
    (source 20261213 20000331 29990101 .an2 "267-quinquies" &&
     absent 20261213 .an2 "204-quater") = true := by decide +kernel

-- REF-01-0127 | LEGIARTI000006295637 | article 281
theorem ref_01_0127 :
    (source 20261213 20070101 20270801 .an2 "276" &&
     absent 20261213 .an2 "281") = true := by decide +kernel

-- REF-01-0128 | LEGIARTI000038668407 | article 614
theorem ref_01_0128 :
    (source 20261213 20190608 29990101 .an2 "286-I" &&
     absent 20261213 .cgi "614") = true := by decide +kernel

-- REF-01-0129 | LEGIARTI000054363092 | article 178 AA
theorem ref_01_0129 :
    (source 20261213 20260701 29990101 .an2 "289" &&
     absent 20261213 .an3 "178-AA") = true := by decide +kernel

-- REF-01-0130 | LEGIARTI000054363092 | article 54 A
theorem ref_01_0130 :
    (source 20261213 20260701 29990101 .an2 "289" &&
     absent 20261213 .an4 "54-A") = true := by decide +kernel

-- REF-01-0131 | LEGIARTI000054363092 | article 164 AD bis
theorem ref_01_0131 :
    (source 20261213 20260701 29990101 .an2 "289" &&
     absent 20261213 .an4 "164-AD-bis") = true := by decide +kernel

-- REF-01-0133 | LEGIARTI000027518856 | art. 121 quinquies DB bis
theorem ref_01_0133 :
    (source 20261213 20130607 29990101 .an2 "310-HB-quater" &&
     absent 20261213 .an4 "121-quinquies-DB-bis") = true := by decide +kernel

-- REF-01-0134 | LEGIARTI000025622306 | art. 312 et 315
theorem ref_01_0134 :
    (source 20261213 20120401 29990101 .an2 "311-C" &&
     absent 20261213 .an2 "312") = true := by decide +kernel

-- REF-01-0135 | LEGIARTI000025622306 | art. 312 et 315
theorem ref_01_0135 :
    (source 20261213 20120401 29990101 .an2 "311-C" &&
     absent 20261213 .an2 "315") = true := by decide +kernel

-- REF-01-0136 | LEGIARTI000033238655 | art. 164 F vicies
theorem ref_01_0136 :
    (source 20261213 20161014 29990101 .an2 "371-C" &&
     absent 20261213 .an4 "164-F-vicies") = true := by decide +kernel

-- REF-01-0137 | LEGIARTI000033240703 | art. 164 F unvicies
theorem ref_01_0137 :
    (source 20261213 20190101 29990101 .an2 "371-E" &&
     absent 20261213 .an4 "164-F-unvicies") = true := by decide +kernel

-- REF-01-0138 | LEGIARTI000033238571 | art. 164 F duovicies
theorem ref_01_0138 :
    (source 20261213 20161014 29990101 .an2 "371-O" &&
     absent 20261213 .an4 "164-F-duovicies") = true := by decide +kernel

-- REF-01-0139 | LEGIARTI000033238558 | article 1649 quater H
theorem ref_01_0139 :
    (source 20261213 20161014 29990101 .an2 "371-QA" &&
     absent 20261213 .cgi "1649-quater-H") = true := by decide +kernel

-- REF-01-0140 | LEGIARTI000033238525 | art. 164 F quaterdecies à 164 F octovicies
theorem ref_01_0140 :
    (source 20261213 20161014 29990101 .an2 "371-Y" &&
     absent 20261213 .an4 "164-F-quaterdecies") = true := by decide +kernel

-- REF-01-0141 | LEGIARTI000033238703 | article 1649 quater C
theorem ref_01_0141 :
    (source 20261213 20161014 29990101 .an2 "371-Z-quater" &&
     absent 20261213 .cgi "1649-quater-C") = true := by decide +kernel

-- REF-01-0142 | LEGIARTI000033230802 | article 1649 quater L
theorem ref_01_0142 :
    (source 20261213 20190101 29990101 .an2 "371-bis-C-bis" &&
     absent 20261213 .cgi "1649-quater-L") = true := by decide +kernel

-- REF-01-0143 | LEGIARTI000033230802 | article 1649 quater L
theorem ref_01_0143 :
    (source 20261213 20190101 29990101 .an2 "371-bis-C-bis" &&
     absent 20261213 .cgi "1649-quater-L") = true := by decide +kernel

-- REF-01-0144 | LEGIARTI000033230802 | article 1649 quater L
theorem ref_01_0144 :
    (source 20261213 20190101 29990101 .an2 "371-bis-C-bis" &&
     absent 20261213 .cgi "1649-quater-L") = true := by decide +kernel

-- REF-01-0145 | LEGIARTI000024182220 | article 1649 quater L
theorem ref_01_0145 :
    (source 20261213 20110612 29990101 .an2 "371-bis-D" &&
     absent 20261213 .cgi "1649-quater-L") = true := by decide +kernel

-- REF-01-0148 | LEGIARTI000006299500 | article 334 G quater
theorem ref_01_0148 :
    (source 20261213 20070101 29990101 .an3 "344-G-quinquies" &&
     absent 20261213 .an3 "334-G-quater") = true := by decide +kernel

-- REF-01-0154 | LEGIARTI000024678964 | art. 71 à 75
theorem ref_01_0154 :
    (source 20261213 20111001 29990101 .an3 "405-B" &&
     absent 20261213 .an4 "75") = true := by decide +kernel

-- REF-01-0164 | LEGIARTI000050333145 | art. 4
theorem ref_01_0164 :
    source 20261213 20250501 29990101 .an4 "164-FC" = true := by decide +kernel

-- REF-01-0165 | LEGIARTI000043972143 | article 2
theorem ref_01_0165 :
    (source 20261213 20210826 29990101 .an4 "164-FG" &&
     absent 20261213 .an4 "2") = true := by decide +kernel

-- REF-01-0176 | LEGIARTI000051821545 | article 302 D
theorem ref_01_0176 :
    (source 20261213 20250630 29990101 .an4 "50-00-G" &&
     absent 20261213 .cgi "302-D") = true := by decide +kernel

-- REF-01-0177 | LEGIARTI000020786757 | articles 275 A à 275 G
theorem ref_01_0177 :
    (source 20261213 20090625 29990101 .an4 "50-septies" &&
     absent 20261213 .an2 "275-A") = true := by decide +kernel

-- REF-01-0178 | LEGIARTI000020786757 | articles 275 A à 275 G
theorem ref_01_0178 :
    (source 20261213 20090625 29990101 .an4 "50-septies" &&
     absent 20261213 .an2 "275-G") = true := by decide +kernel

-- REF-01-0179 | LEGIARTI000006300610 | article 281
theorem ref_01_0179 :
    (source 20261213 20060215 29990101 .an4 "56-AC" &&
     absent 20261213 .an2 "281") = true := by decide +kernel

-- REF-01-0181 | LEGIARTI000029012314 | articles L. 16 B et L. 38
theorem ref_01_0181 :
    (source 20261213 20140530 29990101 .lpf "L10-0-AA" &&
     absent 20261213 .lpf "L38") = true := by decide +kernel

-- REF-01-0194 | LEGIARTI000006314985 | art. 57 à 91
theorem ref_01_0194 :
    (source 20261213 19921231 20270501 .lpf "L32" &&
     absent 20261213 .an1 "91") = true := by decide +kernel

-- REF-01-0200 | LEGIARTI000032749505 | article L. 1
theorem ref_01_0200 :
    (source 20261213 20160613 29990101 .lpf "R1-1" &&
     absent 20261213 .lpf "L1") = true := by decide +kernel

-- REF-01-0201 | LEGIARTI000032749493 | article L. 2
theorem ref_01_0201 :
    (source 20261213 20160613 29990101 .lpf "R2-1" &&
     absent 20261213 .lpf "L2") = true := by decide +kernel

-- REF-01-0202 | LEGIARTI000032749493 | article L. 2
theorem ref_01_0202 :
    (source 20261213 20160613 29990101 .lpf "R2-1" &&
     absent 20261213 .lpf "L2") = true := by decide +kernel

-- REF-01-0203 | LEGIARTI000049635636 | article 1414
theorem ref_01_0203 :
    (source 20261213 20240602 29990101 .lpf "R211-2" &&
     absent 20261213 .cgi "1414") = true := by decide +kernel

-- REF-01-0207 | LEGIARTI000032749487 | article L. 4
theorem ref_01_0207 :
    (source 20261213 20160613 29990101 .lpf "R4-1" &&
     absent 20261213 .lpf "L4") = true := by decide +kernel

-- REF-01-0208 | LEGIARTI000037561474 | articles 302 D bis, 401,402 bis, 403,406,434,435,438,520 A, 1582,1613 bis, 1613 ter et 1613 quater
theorem ref_01_0208 :
    (source 20261213 20181102 29990101 .lpf "R80-B-14" &&
     absent 20261213 .cgi "401") = true := by decide +kernel

-- REF-01-0209 | LEGIARTI000037561474 | articles 302 D bis, 401,402 bis, 403,406,434,435,438,520 A, 1582,1613 bis, 1613 ter et 1613 quater
theorem ref_01_0209 :
    (source 20261213 20181102 29990101 .lpf "R80-B-14" &&
     absent 20261213 .cgi "402-bis") = true := by decide +kernel

-- REF-01-0210 | LEGIARTI000037561474 | articles 302 D bis, 401,402 bis, 403,406,434,435,438,520 A, 1582,1613 bis, 1613 ter et 1613 quater
theorem ref_01_0210 :
    (source 20261213 20181102 29990101 .lpf "R80-B-14" &&
     absent 20261213 .cgi "403") = true := by decide +kernel

-- REF-01-0211 | LEGIARTI000037561474 | articles 302 D bis, 401,402 bis, 403,406,434,435,438,520 A, 1582,1613 bis, 1613 ter et 1613 quater
theorem ref_01_0211 :
    (source 20261213 20181102 29990101 .lpf "R80-B-14" &&
     absent 20261213 .cgi "406") = true := by decide +kernel

-- REF-01-0212 | LEGIARTI000037561474 | articles 302 D bis, 401,402 bis, 403,406,434,435,438,520 A, 1582,1613 bis, 1613 ter et 1613 quater
theorem ref_01_0212 :
    (source 20261213 20181102 29990101 .lpf "R80-B-14" &&
     absent 20261213 .cgi "434") = true := by decide +kernel

-- REF-01-0213 | LEGIARTI000037561474 | articles 302 D bis, 401,402 bis, 403,406,434,435,438,520 A, 1582,1613 bis, 1613 ter et 1613 quater
theorem ref_01_0213 :
    (source 20261213 20181102 29990101 .lpf "R80-B-14" &&
     absent 20261213 .cgi "435") = true := by decide +kernel

-- REF-01-0214 | LEGIARTI000037561474 | articles 302 D bis, 401,402 bis, 403,406,434,435,438,520 A, 1582,1613 bis, 1613 ter et 1613 quater
theorem ref_01_0214 :
    (source 20261213 20181102 29990101 .lpf "R80-B-14" &&
     absent 20261213 .cgi "438") = true := by decide +kernel

-- REF-01-0215 | LEGIARTI000037561474 | articles 302 D bis, 401,402 bis, 403,406,434,435,438,520 A, 1582,1613 bis, 1613 ter et 1613 quater
theorem ref_01_0215 :
    (source 20261213 20181102 29990101 .lpf "R80-B-14" &&
     absent 20261213 .cgi "520-A") = true := by decide +kernel

-- REF-01-0216 | LEGIARTI000037561474 | article 564 decies
theorem ref_01_0216 :
    (source 20261213 20181102 29990101 .lpf "R80-B-14" &&
     absent 20261213 .cgi "564-decies") = true := by decide +kernel

-- REF-01-0217 | LEGIARTI000037561474 | articles 275 A à 275 G
theorem ref_01_0217 :
    (source 20261213 20181102 29990101 .lpf "R80-B-14" &&
     absent 20261213 .an2 "275-A") = true := by decide +kernel

-- REF-01-0218 | LEGIARTI000037561474 | articles 275 A à 275 G
theorem ref_01_0218 :
    (source 20261213 20181102 29990101 .lpf "R80-B-14" &&
     absent 20261213 .an2 "275-G") = true := by decide +kernel

-- REF-01-0c2b6b808e8fa5ca | LEGIARTI000046201218 | articles 1664 et 1681 A
theorem ref_01_0c2b6b808e8fa5ca :
    (source 20261213 20230101 29990101 .cgi "1691-ter" &&
     absent 20261213 .cgi "1681-A") = true := by decide +kernel

-- REF-01-59723858c7808b64 | LEGIARTI000036429140 | article 39 quinquies H
theorem ref_01_59723858c7808b64 :
    (source 20261213 20180101 29990101 .cgi "150-0-C" &&
     absent 20261213 .cgi "39-quinquies-H") = true := by decide +kernel

-- REF-01-66e73cb7d45fe7e1 | LEGIARTI000025092435 | article L. 212 A
theorem ref_01_66e73cb7d45fe7e1 :
    (source 20261213 20111230 20270501 .lpf "L26" &&
     absent 20261213 .lpf "L212-A") = true := by decide +kernel

-- TMP-01-0014 | LEGIARTI000037312447 | jusqu'au 31 décembre 2024
theorem tmp_01_0014 :
    (source 20261213 20180812 29990101 .cgi "1649-quater-B-quinquies" &&
     Nat.blt 20241231 20261213) = true := by decide +kernel

-- TMP-01-0015 | LEGIARTI000037312444 | jusqu'au 31 décembre 2024
theorem tmp_01_0015 :
    (source 20261213 20180812 29990101 .cgi "1738" &&
     Nat.blt 20241231 20261213) = true := by decide +kernel

-- TMP-01-0066 | LEGIARTI000053545671 | jusqu'au 31 décembre 2021
theorem tmp_01_0066 :
    (source 20261213 20260221 29990101 .cgi "881-L" &&
     Nat.blt 20211231 20261213) = true := by decide +kernel

end CgiLean.Catalogue
