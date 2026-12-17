import CgiLean.Calc.Basic
/-! L6 : modèles de calcul rattachés aux articles (paramètres vérifiés sur LEGI, archive du 8 novembre 2026). Montants en centimes. -/
namespace CgiLean.Calc.Taxes
open CgiLean.Calc

/-! ## Impôt sur les sociétés (art. 219) -/
def src_is : List Src := [⟨"219", "LEGIARTI000053542939", "Le taux normal de l'impôt est fixé à 25 %."⟩, ⟨"219", "LEGIARTI000053542939", "dans la limite de 42 500 € de bénéfice imposable par période de douze mois, à 25 % pour les exercices ouverts en 2001 et à 15 % pour les exercices ouverts à compter du 1er janvier 2002"⟩, ⟨"219", "LEGIARTI000053542939", "chiffre d'affaires n'excédant pas 10 millions d'euros"⟩]
/-- `pme` : conditions du b du I de l'article 219 remplies (chiffre d'affaires, capital). -/
def is (benef : Nat) (pme : Bool) : Nat :=
  if pme then pct 1500 (min benef 4250000) + pct 2500 (benef - 4250000) else pct 2500 benef
theorem is_mono (pme : Bool) {x y : Nat} (h : x ≤ y) : is x pme ≤ is y pme := by
  unfold is; cases pme <;> simp only [Bool.false_eq_true, ite_false, ite_true]
  · exact pct_mono _ h
  · exact Nat.add_le_add (pct_mono _ (by omega)) (pct_mono _ (by omega))
/-- Exemple : 100 000 € de bénéfice, PME : 6 375 € + 14 375 € = 20 750 €. -/
theorem is_ex1 : is 10000000 true = 2075000 := by decide
theorem is_ex2 : is 10000000 false = 2500000 := by decide

/-! ## TVA (art. 278, 278-0 bis, 279, 281 quater) -/
def src_tva : List Src := [⟨"278", "LEGIARTI000026950057", "Le taux normal de la taxe sur la valeur ajoutée est fixé à 20 %."⟩, ⟨"278-0 bis", "LEGIARTI000053562844", "La taxe sur la valeur ajoutée est perçue au taux réduit de 5,5 % en ce qui concerne :"⟩, ⟨"279", "LEGIARTI000053562872", "La taxe sur la valeur ajoutée est perçue au taux réduit de 10 % en ce qui concerne :"⟩, ⟨"281 quater", "LEGIARTI000028416981", "La taxe sur la valeur ajoutée est perçue au taux de 2,10 %"⟩]
inductive TvaRate where | normal | inter | reduit | particulier
def TvaRate.bp : TvaRate → Nat | .normal => 2000 | .inter => 1000 | .reduit => 550 | .particulier => 210
def tva (r : TvaRate) (ht : Nat) : Nat := pct r.bp ht
theorem tva_ex : tva .normal 100000 = 20000 ∧ tva .reduit 100000 = 5500 ∧ tva .inter 100000 = 10000 ∧ tva .particulier 100000 = 2100 := by decide
/-- Ordre des taux : particulier < réduit < intermédiaire < normal. -/
theorem tva_order : TvaRate.particulier.bp < TvaRate.reduit.bp ∧ TvaRate.reduit.bp < TvaRate.inter.bp ∧ TvaRate.inter.bp < TvaRate.normal.bp := by decide

/-! ## Droits de mutation à titre onéreux d'immeubles (art. 683, 1594 D, 1584, 1647) -/
def src_dmto : List Src := [⟨"1594 D", "LEGIARTI000030024636", "le taux de la taxe de publicité foncière ou du droit d'enregistrement prévu à l'article 683 est fixé à 3,80 %."⟩, ⟨"1584", "LEGIARTI000044073354", "est fixée à 1,20 %."⟩, ⟨"1647", "LEGIARTI000054373998", "2,37 % en sus du montant de la taxe de publicité foncière ou des droits d'enregistrement perçus au profit"⟩]
/-- Taux départemental de droit commun (1594 D, sans délibération du département), taxe communale (1584), frais d'assiette (1647, a). -/
def dmto (prix : Nat) : Nat := let d := pct 380 prix; d + pct 120 prix + pct 237 d
/-- Exemple : 200 000 € : 7 600 € + 2 400 € + 180,12 € = 10 180,12 €. -/
theorem dmto_ex : dmto 20000000 = 1018012 := by decide
theorem dmto_mono {x y : Nat} (h : x ≤ y) : dmto x ≤ dmto y := by
  unfold dmto; simp only
  have h1 := pct_mono 380 h
  exact Nat.add_le_add (Nat.add_le_add h1 (pct_mono 120 h)) (pct_mono 237 h1)

/-! ## Droits de mutation à titre gratuit en ligne directe (art. 777 tableau I, 779 I) -/
def src_dmtg : List Src := [⟨"777", "LEGIARTI000030061736", "Tarif des droits applicables en ligne directe :"⟩, ⟨"779", "LEGIARTI000026292566", "il est effectué un abattement de 100 000 € sur la part de chacun des ascendants et sur la part de chacun des enfants vivants ou représentés"⟩]
def dmtgLD : List Br := [⟨0, some 807200, 500⟩, ⟨807200, some 1210900, 1000⟩, ⟨1210900, some 1593200, 1500⟩, ⟨1593200, some 55232400, 2000⟩, ⟨55232400, some 90283800, 3000⟩, ⟨90283800, some 180567700, 4000⟩, ⟨180567700, none, 4500⟩]
def dmtgEnfant (part : Nat) : Nat := prog dmtgLD (part - 10000000)
theorem dmtg_mono {x y : Nat} (h : x ≤ y) : dmtgEnfant x ≤ dmtgEnfant y := prog_mono _ (by omega)
/-- Exemple : part de 300 000 € pour un enfant : 200 000 € taxables, droits de 38 194,35 €. -/
theorem dmtg_ex : dmtgEnfant 30000000 = 3819435 := by decide

/-! ## Impôt sur la fortune immobilière (art. 964, 977) -/
def src_ifi : List Src := [⟨"964", "LEGIARTI000036384999", "lorsque la valeur de leurs actifs mentionnés à l'article 965 est supérieure à 1 300 000 €"⟩, ⟨"977", "LEGIARTI000036385041", "1. Le tarif de l'impôt est fixé à :"⟩, ⟨"977", "LEGIARTI000036385041", "est réduit d'une somme égale à 17 500 €-1,25 % P, où P est la valeur nette taxable du patrimoine."⟩]
def ifiBareme : List Br := [⟨80000000, some 130000000, 50⟩, ⟨130000000, some 257000000, 70⟩, ⟨257000000, some 500000000, 100⟩, ⟨500000000, some 1000000000, 125⟩, ⟨1000000000, none, 150⟩]
/-- Décote du 2 de l'article 977, en centimes : 17 500 € - 1,25 % P pour 1,3 M€ ≤ P < 1,4 M€. -/
def decote (p : Nat) : Nat := if 130000000 ≤ p ∧ p < 140000000 then 1750000 - pct 125 p else 0
def ifi (p : Nat) : Nat := if p ≤ 130000000 then 0 else prog ifiBareme p - decote p
/-- 1 350 000 € : 2 850 € - décote 625 € = 2 225 € ; 3 000 000 € : 15 690 €. -/
theorem ifi_ex : ifi 135000000 = 222500 ∧ ifi 300000000 = 1569000 := by decide
/-- EF-23, effet de seuil : un centime de patrimoine au-delà de 1 300 000 € fait passer l'IFI de 0 € à plus de 1 249 €. -/
theorem ifi_seuil : ifi 130000000 = 0 ∧ ifi (130000000 + 1) > 124900 := by decide
/-- Taux marginal dans la zone de décote : 1,95 % (0,70 % du barème + 1,25 % de décote qui fond) sur 10 000 €. -/
theorem ifi_marginal_decote : ifi 136000000 - ifi 135000000 = 19500 := by decide

/-! ## IFI : abattement de 30 % sur la résidence principale (art. 973 I) et plafonnement (art. 979) -/
def src_ifi2 : List Src := [⟨"973", "LEGIARTI000048806768", "un abattement de 30 % est effectué sur la valeur vénale réelle de l'immeuble lorsque celui-ci est occupé à titre de résidence principale"⟩, ⟨"979", "LEGIARTI000037993664", "et, d'autre part, 75 % du total des revenus mondiaux nets de frais professionnels de l'année précédente"⟩]
/-- Valeur nette taxable : actifs immobiliers moins 30 % de la valeur de la résidence principale (comprise dans `actifs`). Passif non modélisé. -/
def ifiBase (actifs rp : Nat) : Nat := actifs - pct 3000 rp
/-- Plafonnement (979) : l'IFI est réduit de l'excédent de (IFI + impôts sur les revenus) sur 75 % des revenus. -/
def plaf (ifiDu impotsRev revenus : Nat) : Nat := ifiDu - ((ifiDu + impotsRev) - pct 7500 revenus)
theorem plaf_le (i a r : Nat) : plaf i a r ≤ i := Nat.sub_le _ _
/-- Le plafonnement n'agit que si IFI + impôts dépassent 75 % des revenus. -/
theorem plaf_inactif (i a r : Nat) (h : i + a ≤ pct 7500 r) : plaf i a r = i := by unfold plaf; omega
/-- Résidence principale de 1 000 000 € dans 1 500 000 € d'actifs : base 1 200 000 €, hors champ ; sans abattement l'IFI serait de 3 900 €. -/
theorem ifi_rp_ex : ifi (ifiBase 150000000 100000000) = 0 ∧ ifi 150000000 = 390000 := by decide
/-- BOFiP BOI-PAT-IFI-40-30-10-20181122 § 220 : IFI théorique sur 5 000 000 € = 35 690 € ; plafonnement inopérant (17 392 + 35 333 ≤ 60 000). -/
theorem bofip_ifi_220 : ifi 500000000 = 3569000 ∧ plaf 3533300 1739200 8000000 = 3533300 := by decide
/-- BOFiP § 230 : IFI théorique sur 9 000 000 € = 85 690 € ; IFI plafonné : 84 619 - (89 763 - 56 250) = 51 106 €. -/
theorem bofip_ifi_230 : ifi 900000000 = 8569000 ∧ plaf 8461900 514400 7500000 = 5110600 := by decide

/-! ## IS : contribution sociale de 3,3 % (art. 235 ter ZC) -/
def src_csb : List Src := [⟨"235 ter ZC", "LEGIARTI000031011715", "diminué d'un abattement qui ne peut excéder 763 000 euros par période de douze mois"⟩, ⟨"235 ter ZC", "LEGIARTI000031011715", "La fraction mentionnée au premier alinéa est égale à 3,3 % pour les exercices clos à compter du 1er janvier 2000."⟩]
/-- Contribution sociale sur l'IS (exonération des PME du même article non modélisée). -/
def csb (impot : Nat) : Nat := pct 330 (impot - 76300000)
theorem csb_ex : csb 200000000 = 4082100 ∧ csb 76300000 = 0 := by decide
theorem csb_mono {x y : Nat} (h : x ≤ y) : csb x ≤ csb y := pct_mono _ (by omega)

/-! ## DMTG hors ligne directe (art. 777 tableau III, 779 II, IV, V, 788 IV, 790 E, 796-0 bis) -/
def src_dmtg2 : List Src := [⟨"777", "LEGIARTI000030061736", "Entre frères et sœurs vivants ou représentés : N'excédant pas 24 430 € 35 Supérieure à 24 430 € 45 Entre parents jusqu'au 4e degré inclusivement 55"⟩, ⟨"779", "LEGIARTI000026292566", "un abattement de 15 932 € sur la part de chacun des frères ou sœurs vivants ou représentés"⟩, ⟨"779", "LEGIARTI000026292566", "il est effectué un abattement de 7 967 € sur la part de chacun des neveux et nièces."⟩, ⟨"779", "LEGIARTI000026292566", "il est effectué un abattement de 159 325 € sur la part de tout héritier, légataire ou donataire, incapable de travailler"⟩, ⟨"788", "LEGIARTI000042194220", "A défaut d'autre abattement, à l'exception de celui mentionné au III, un abattement de 1 594 € est opéré sur chaque part successorale."⟩, ⟨"790 E", "LEGIARTI000026292592", "il est effectué un abattement de 80 724 € sur la part du conjoint du donateur."⟩, ⟨"796-0 bis", "LEGIARTI000006305480", "Sont exonérés de droits de mutation par décès le conjoint survivant et le partenaire lié au défunt par un pacte civil de solidarité."⟩]
def dmtgFS : List Br := [⟨0, some 2443000, 3500⟩, ⟨2443000, none, 4500⟩]
/-- Frère ou sœur (succession sans exonération du 796-0 ter, ou donation). `handi` : abattement du 779 II, cumulable. -/
def dmtgFrere (part : Nat) (handi : Bool) : Nat := prog dmtgFS (part - 1593200 - (if handi then 15932500 else 0))
def dmtgNeveu (part : Nat) : Nat := pct 5500 (part - 796700)
def dmtgTiers (part : Nat) : Nat := pct 6000 (part - 159400)
/-- Époux ou partenaire : donation, abattement de 80 724 € et barème du tableau II (mêmes tranches que la ligne directe) ; succession exonérée. -/
def dmtgEpoux (part : Nat) (deces : Bool) : Nat := if deces then 0 else prog dmtgLD (part - 8072400)
/-- 100 000 € à un frère : 84 068 € taxables, 8 550,50 € + 26 837,10 € = 35 387,60 €. -/
theorem dmtg_frere_ex : dmtgFrere 10000000 false = 3538760 := by decide
theorem dmtg_frere_handi : dmtgFrere 10000000 true = 0 := by decide
/-- 100 000 € à un neveu : 92 033 € taxables à 55 % = 50 618,15 € ; à un tiers : 98 406 € à 60 % = 59 043,60 €. -/
theorem dmtg_neveu_tiers_ex : dmtgNeveu 10000000 = 5061815 ∧ dmtgTiers 10000000 = 5904360 := by decide
theorem dmtg_epoux_ex : dmtgEpoux 30000000 true = 0 ∧ dmtgEpoux 10000000 false = 204955 ∧ dmtgEpoux 20000000 false = 2204955 := by decide
/-- Ordre des charges pour une même part de 100 000 € : enfant < frère < neveu < tiers. -/
theorem dmtg_ordre : dmtgEnfant 10000000 < dmtgFrere 10000000 false ∧ dmtgFrere 10000000 false < dmtgNeveu 10000000 ∧ dmtgNeveu 10000000 < dmtgTiers 10000000 := by decide
theorem dmtg_frere_mono (h' : Bool) {x y : Nat} (h : x ≤ y) : dmtgFrere x h' ≤ dmtgFrere y h' := prog_mono _ (by omega)


/-! ## Réductions et crédits d'impôt (IR : art. 200, 199 sexdecies ; IS : art. 244 quater B, 238 bis) -/
def src_credits : List Src := [⟨"200", "LEGIARTI000053543932", "Ouvrent droit à une réduction d'impôt sur le revenu égale à 66 % de leur montant les sommes prises dans la limite de 20 % du revenu imposable"⟩, ⟨"199 sexdecies", "LEGIARTI000054251333", "Le crédit d'impôt est égal à 50 % des dépenses mentionnées au 3"⟩, ⟨"199 sexdecies", "LEGIARTI000054251333", "La limite de 12 000 € est majorée de 1 500 € par enfant à charge"⟩, ⟨"199 sexdecies", "LEGIARTI000054251333", "La limite de 12 000 € augmentée de ces majorations ne peut excéder 15 000 €."⟩, ⟨"244 quater B", "LEGIARTI000053544409", "Le taux du crédit d'impôt est de 30 % pour la fraction des dépenses de recherche inférieure ou égale à 100 millions d'euros et de 5 % pour la fraction des dépenses de recherche supérieure à ce montant."⟩, ⟨"238 bis", "LEGIARTI000054402913", "la fraction inférieure ou égale à 2 millions d'euros ouvre droit à une réduction d'impôt au taux de 60 % et la fraction supérieure à ce montant ouvre droit à une réduction d'impôt au taux de 40 %."⟩, ⟨"238 bis", "LEGIARTI000054402913", "sont retenus dans la limite de 20 000 € ou de 5 pour mille du chiffre d'affaires lorsque ce dernier montant est plus élevé."⟩]
/-- Dons des particuliers (200, 1) : 66 % des sommes retenues dans la limite de 20 % du revenu imposable (report des excédents non modélisé). -/
def reducDons (dons rimp : Nat) : Nat := pct 6600 (min dons (pct 2000 rimp))
/-- Emploi à domicile (199 sexdecies) : 50 % des dépenses, plafond 12 000 € + 1 500 € par personne ouvrant majoration, au plus 15 000 € (cas général). -/
def plafSap (n : Nat) : Nat := min (1200000 + n * 150000) 1500000
def creditSap (dep n : Nat) : Nat := pct 5000 (min dep (plafSap n))
/-- Crédit d'impôt recherche (244 quater B, I) : 30 % jusqu'à 100 M€ de dépenses, 5 % au-delà. -/
def cirBareme : List Br := [⟨0, some 10000000000, 3000⟩, ⟨10000000000, none, 500⟩]
def cir (dep : Nat) : Nat := prog cirBareme dep
/-- Mécénat des entreprises (238 bis, 2 et 3) : versements retenus dans la limite de 20 000 € ou 5 ‰ du chiffre d'affaires ; 60 % jusqu'à 2 M€, 40 % au-delà. -/
def mecenatBareme : List Br := [⟨0, some 200000000, 6000⟩, ⟨200000000, none, 4000⟩]
def mecenat (vers ca : Nat) : Nat := prog mecenatBareme (min vers (max 2000000 (ca * 5 / 1000)))
theorem dons_ex : reducDons 100000 3000000 = 66000 ∧ reducDons 1000000 3000000 = 396000 := by decide
theorem sap_ex : creditSap 2000000 0 = 600000 ∧ creditSap 2000000 2 = 750000 ∧ creditSap 2000000 5 = 750000 := by decide
/-- Le plafond de l'emploi à domicile ne dépasse jamais 15 000 €, donc le crédit jamais 7 500 €. -/
theorem sap_max (dep n : Nat) : creditSap dep n ≤ 750000 := by
  unfold creditSap plafSap pct; omega
theorem cir_ex : cir 100000000 = 30000000 ∧ cir 15000000000 = 3250000000 := by decide
theorem cir_mono {x y : Nat} (h : x ≤ y) : cir x ≤ cir y := prog_mono _ h
/-- Chiffre d'affaires de 10 M€ : plafond 50 000 € ; 100 000 € versés donnent 30 000 € de réduction. -/
theorem mecenat_ex : mecenat 10000000 1000000000 = 3000000 ∧ mecenat 500000 100000000 = 300000 := by decide

/-! ## Régimes sectoriels : micro-entreprises (50-0, 102 ter), micro-BA (64 bis), micro-foncier (32), outre-mer (197 I 3) -/
def src_secteurs : List Src := [⟨"50-0", "LEGIARTI000054373853", "diminué d'un abattement de 71 % pour le chiffre d'affaires provenant d'activités de la catégorie mentionnée au 1°, d'un abattement de 50 % pour le chiffre d'affaires provenant d'activités de la catégorie mentionnée au 2° et d'un abattement de 30 % pour le chiffre d'affaires provenant d'activités de la catégorie mentionnée au 1° bis. Ces abattements ne peuvent être inférieurs à 305 €."⟩, ⟨"102 ter", "LEGIARTI000054373747", "est égal au montant brut des recettes annuelles diminué d'un abattement forfaitaire de 34 %. Cet abattement ne peut être inférieur à 305 €."⟩, ⟨"64 bis", "LEGIARTI000044978423", "diminuée d'un abattement de 87 %. Cet abattement ne peut être inférieur à 305 €."⟩, ⟨"32", "LEGIARTI000053544766", "lorsque le montant du revenu brut annuel défini aux articles 29 et 30 n'excède pas 15 000 €, le revenu imposable correspondant est fixé à une somme égale au montant de ce revenu brut diminué d'un abattement de 30 %."⟩, ⟨"197", "LEGIARTI000053542636", "est réduit de 30 %, dans la limite de 2 450 €, pour les contribuables domiciliés dans les départements de la Guadeloupe, de la Martinique et de la Réunion ; cette réduction est égale à 40 %, dans la limite de 4 050 €"⟩]
/-- Abattement forfaitaire avec minimum de 305 €, sans pouvoir dépasser les recettes (résultat jamais négatif). -/
def microNet (bp rec : Nat) : Nat := rec - max (pct bp rec) 30500
inductive MicroBic where | vente | service | meubleNonClasse
def MicroBic.bp : MicroBic → Nat | .vente => 7100 | .service => 5000 | .meubleNonClasse => 3000
def microBic (c : MicroBic) (ca : Nat) : Nat := microNet c.bp ca
def microBnc (rec : Nat) : Nat := microNet 3400 rec
/-- Micro-BA : moyenne des recettes des trois dernières années, abattement de 87 %. -/
def microBa (r1 r2 r3 : Nat) : Nat := microNet 8700 ((r1 + r2 + r3) / 3)
/-- Micro-foncier : none si le revenu brut dépasse 15 000 € (régime réel). -/
def microFoncier (brut : Nat) : Option Nat := if brut ≤ 1500000 then some (brut - pct 3000 brut) else none
inductive Dom where | antillesReunion | guyaneMayotte
def reducDom : Dom → Nat → Nat
  | .antillesReunion, i => min (pct 3000 i) 245000
  | .guyaneMayotte, i => min (pct 4000 i) 405000
theorem micro_ex : microBic .vente 10000000 = 2900000 ∧ microBic .service 5000000 = 2500000 ∧ microBic .meubleNonClasse 1000000 = 700000 ∧ microBnc 5000000 = 3300000 ∧ microBnc 50000 = 19500 := by decide
theorem microBa_ex : microBa 6000000 9000000 12000000 = 1170000 := by decide
theorem microFoncier_ex : microFoncier 1200000 = some 840000 ∧ microFoncier 1500100 = none := by decide
theorem dom_ex : reducDom .antillesReunion 500000 = 150000 ∧ reducDom .antillesReunion 2000000 = 245000 ∧ reducDom .guyaneMayotte 2000000 = 405000 := by decide
/-- Le résultat micro ne dépasse jamais les recettes. -/
theorem microNet_le (bp rec : Nat) : microNet bp rec ≤ rec := Nat.sub_le _ _
/-- Ordre des abattements : à recettes égales (au moins 1 000 €), vente ≤ service ≤ BNC. -/
theorem micro_ordre : microBic .vente 8000000 ≤ microBic .service 8000000 ∧ microBic .service 8000000 ≤ microBnc 8000000 := by decide
theorem reducDom_le (z : Dom) (i : Nat) : reducDom z i ≤ 405000 := by
  cases z <;> simp only [reducDom] <;> omega
/-! ## Régimes réels BIC (50-0, 302 septies A bis, CIBS L. 162-4) et agricoles (69, 73, 75-0 B) -/
def src_reels : List Src := [⟨"50-0", "LEGIARTI000054373853", "1° 203 100 € s'il s'agit d'entreprises dont le commerce principal est de vendre des marchandises"⟩, ⟨"50-0", "LEGIARTI000054373853", "1° bis 15 000 € s'il s'agit d'entreprises dont l'activité principale est de louer directement ou indirectement des meublés de tourisme"⟩, ⟨"50-0", "LEGIARTI000054373853", "2° 83 600 € s'il s'agit d'autres entreprises."⟩, ⟨"L162-4", "LEGIARTI000051216656", "1° 818 000 € pour les activités de vente de biens corporels, de restauration ou de mise à disposition de logement"⟩, ⟨"L162-4", "LEGIARTI000051216656", "2° 247 000 € pour les autres activités."⟩, ⟨"302 septies A bis", "LEGIARTI000054374027", "n'excède pas les seuils prévus aux 1° et 2° de l'article L. 162-4 du code des impositions sur les biens et services"⟩, ⟨"69", "LEGIARTI000054373846", "dépasse 129 200 €, hors taxes, sur trois années consécutives, l'intéressé est obligatoirement imposé d'après un régime réel d'imposition"⟩, ⟨"69", "LEGIARTI000054373846", "n'excède pas 421 000 €, hors taxes."⟩, ⟨"73", "LEGIARTI000055114361", "a) A 100 % du bénéfice imposable, s'il est inférieur à 33 234 €"⟩, ⟨"73", "LEGIARTI000055114361", "b) A la somme de 33 234 € majorée de 30 % du bénéfice excédant cette limite, lorsqu'il est supérieur ou égal à 33 234 € et inférieur à 61 544 €"⟩, ⟨"73", "LEGIARTI000055114361", "c) A la somme de 41 728 € majorée de 20 % du bénéfice excédant 61 544 €, lorsqu'il est supérieur ou égal à 61 544 € et inférieur à 92 317 €"⟩, ⟨"73", "LEGIARTI000055114361", "d) A la somme de 47 881 € majorée de 10 % du bénéfice excédant 92 317 €, lorsqu'il est supérieur ou égal à 92 317 € et inférieur à 123 088 €"⟩, ⟨"73", "LEGIARTI000055114361", "e) A la somme de 50 959 €, lorsque le bénéfice imposable est supérieur ou égal à 123 088 €."⟩, ⟨"73", "LEGIARTI000054373816", "1° Pour les exploitants individuels, à la différence positive entre la somme de 150 000 € et le montant de déductions pratiquées et non encore rapportées au résultat"⟩, ⟨"75-0 B", "LEGIARTI000044988603", "le bénéfice agricole retenu pour l'assiette de l'impôt progressif est égal à la moyenne des bénéfices de l'année d'imposition et des deux années précédentes"⟩]
def src_rsi_index : List Src := [⟨"L162-4", "LEGIARTI000051216656", "Pour les années suivantes, elles sont indexées sur l'inflation dans les conditions prévues par le chapitre II du titre III, avec une évolution tous les trois ans. Les valeurs révisées sont arrondies au millier d'euros."⟩, ⟨"L162-5", "LEGIARTI000051216648", "1° 901 000 € pour les activités de vente de biens corporels, de restauration ou de mise à disposition de logements"⟩, ⟨"L162-5", "LEGIARTI000051216648", "2° 279 000 € pour les autres activités."⟩, ⟨"L132-2", "LEGIARTI000053562617", "en fonction de l'évolution annuelle de l'indice des prix à la consommation de l'ensemble des ménages en France sur l'ensemble hors tabac"⟩, ⟨"A162-6", "LEGIARTI000053410096", "Indice des prix à la consommation de l'ensemble des ménages en France sur l'ensemble hors tabac publié par l'Institut national de la statistique et des études économiques pour 2021 : 105,6"⟩, ⟨"A162-6", "JORFTEXT000053407616", "Indice des prix à la consommation de l'ensemble des ménages en France sur l'ensemble hors tabac publié par l'Institut national de la statistique et des études économiques pour 2024 : 118,76"⟩, ⟨"BOI-BAREME-000036", "BOI-BAREME-000036-20260701", "Seuils 2023-2025 : 840 000 € et 925 000 € ; 254 000 € et 287 000 €"⟩, ⟨"A162-7", "LEGIARTI000053410100", "SEUIL POUR L'ANNÉE 2026 (€) : 945 000 (1° de L. 162-4), 1 040 000 (1° de L. 162-5), 286 000 (2° de L. 162-4), 323 000 (2° de L. 162-5)"⟩]
inductive Regime where | micro | simplifie | normal
  deriving DecidableEq, Repr
/-- Seuils du micro-BIC (50-0, 1) : 203 100 € (vente, hébergement), 15 000 € (meublés de tourisme non classés), 83 600 € (autres). -/
def MicroBic.seuil : MicroBic → Nat | .vente => 20310000 | .service => 8360000 | .meubleNonClasse => 1500000
/-- Actualisation triennale des seuils du régime simplifié (CIBS L. 162-4 et L. 162-5, quatrième alinéa ; L. 132-2) : la valeur de la période
précédente est multipliée par le rapport des indices des prix hors tabac (indice de l'année N-2 sur celui de l'année N-5), puis arrondie au
millier d'euros le plus proche. Montants en centimes, indices multipliés par 100. -/
def indexeMillier (v num den : Nat) : Nat := (v * num / den + 50000) / 100000 * 100000
/-- Indices A. 162-6 : 2021 = 105,6 ; 2024 = 118,76. -/
def ipc2021 : Nat := 10560
def ipc2024 : Nat := 11876
/-- Valeurs de base 2020-2022 écrites dans la loi (L. 162-4 : 818 000 € et 247 000 € ; L. 162-5 : 901 000 € et 279 000 €). -/
def MicroBic.seuilRsiBase : MicroBic → Nat | .service => 24700000 | _ => 81800000
def MicroBic.seuilRsiMajBase : MicroBic → Nat | .service => 27900000 | _ => 90100000
/-- Valeurs constatées pour 2023 à 2025 (BOFiP BOI-BAREME-000036) : 840 000 € et 254 000 € ; seuils majorés 925 000 € et 287 000 €. -/
def MicroBic.seuilRsi2023 : MicroBic → Nat | .service => 25400000 | _ => 84000000
def MicroBic.seuilRsiMaj2023 : MicroBic → Nat | .service => 28700000 | _ => 92500000
/-- Seuils 2026 calculés par la règle d'actualisation à partir des valeurs 2023 à 2025. -/
def MicroBic.seuilRsi (c : MicroBic) : Nat := indexeMillier c.seuilRsi2023 ipc2024 ipc2021
def MicroBic.seuilRsiMaj (c : MicroBic) : Nat := indexeMillier c.seuilRsiMaj2023 ipc2024 ipc2021
/-- La règle encodée redonne exactement les quatre seuils 2026 constatés par l'arrêté du 27 janvier 2026 (A. 162-7) :
945 000 €, 286 000 €, 1 040 000 €, 323 000 €. -/
theorem seuilRsi_2026 : MicroBic.seuilRsi .vente = 94500000 ∧ MicroBic.seuilRsi .service = 28600000 ∧
    MicroBic.seuilRsiMaj .vente = 104000000 ∧ MicroBic.seuilRsiMaj .service = 32300000 := by decide
/-- L'actualisation est croissante en la valeur actualisée. -/
theorem indexeMillier_mono (num den : Nat) {x y : Nat} (h : x ≤ y) : indexeMillier x num den ≤ indexeMillier y num den := by
  unfold indexeMillier
  exact Nat.mul_le_mul_right _ (Nat.div_le_div_right (Nat.add_le_add_right (Nat.div_le_div_right (Nat.mul_le_mul_right _ h)) _))
/-- Le résultat est toujours un multiple de 1 000 €. -/
theorem indexeMillier_millier (v num den : Nat) : indexeMillier v num den % 100000 = 0 := by
  unfold indexeMillier; exact Nat.mul_mod_left _ _
/-- Régime BIC (2026) : micro jusqu'aux seuils du 50-0, réel simplifié (302 septies A bis III b) jusqu'aux seuils actualisés de L. 162-4. -/
def regimeBic (c : MicroBic) (ca : Nat) : Regime := if ca ≤ c.seuil then .micro else if ca ≤ c.seuilRsi then .simplifie else .normal
/-- Bénéfices agricoles (69) : réel obligatoire au-delà de 129 200 € de recettes moyennes sur trois ans ; simplifié jusqu'à 421 000 €. -/
def regimeBa (moy : Nat) : Regime := if moy ≤ 12920000 then .micro else if moy ≤ 42100000 then .simplifie else .normal
/-- Plafond de la déduction pour épargne de précaution (73, I, 1), exercice de douze mois, exploitant individuel. Montants de la version en vigueur
depuis le 21 novembre 2026 (LEGIARTI000055114361, identique au BOFiP BOI-BA-BASE-30-45-20 pour 2026) ; la version du 1er juillet au
21 novembre 2026 (archive LEGI du 8 novembre) portait 33 287 € et 51 040 €. Le plafond cumulatif de 150 000 € (73, I, 2) est encodé par `depCumul`. -/
def depPlafond (b : Nat) : Nat :=
  if b < 3323400 then b
  else if b < 6154400 then 3323400 + pct 3000 (b - 3323400)
  else if b < 9231700 then 4172800 + pct 2000 (b - 6154400)
  else if b < 12308800 then 4788100 + pct 1000 (b - 9231700)
  else 5095900
/-- Option pour la moyenne triennale (75-0 B) : bénéfice retenu = moyenne de l'année et des deux précédentes. -/
def baMoyenne (b0 b1 b2 : Nat) : Nat := (b0 + b1 + b2) / 3
theorem regimeBic_ex : regimeBic .vente 15000000 = .micro ∧ regimeBic .vente 50000000 = .simplifie ∧ regimeBic .vente 94000000 = .simplifie ∧ regimeBic .vente 95000000 = .normal ∧ regimeBic .service 9000000 = .simplifie ∧ regimeBic .service 28000000 = .simplifie ∧ regimeBic .service 30000000 = .normal ∧ regimeBic .meubleNonClasse 2000000 = .simplifie := by decide
theorem regimeBa_ex : regimeBa 10000000 = .micro ∧ regimeBa 20000000 = .simplifie ∧ regimeBa 50000000 = .normal := by decide
theorem dep_ex : depPlafond 2000000 = 2000000 ∧ depPlafond 5000000 = 3826380 ∧ depPlafond 20000000 = 5095900 := by decide
/-- La déduction ne dépasse jamais 50 959 € (a à e), ni le bénéfice. -/
theorem dep_le_max (b : Nat) : depPlafond b ≤ 5095900 := by
  unfold depPlafond pct; split <;> (try split) <;> (try split) <;> (try split) <;> omega
theorem dep_le_benef (b : Nat) : depPlafond b ≤ b := by
  unfold depPlafond pct; split <;> (try split) <;> (try split) <;> (try split) <;> omega
/-- Plafond cumulatif de la DEP (73, I, 2) : différence positive entre 150 000 € (multipliés par le nombre d'associés exploitants, dans la limite
de quatre, pour un GAEC ou une EARL à l'IR ; `k = 1` pour un exploitant individuel) et les déductions pratiquées non encore rapportées au résultat.
La soustraction tronquée de `Nat` donne exactement la « différence positive ». -/
def depCumul (k encours : Nat) : Nat := 15000000 * min (max k 1) 4 - encours
/-- Déduction admise = plafond annuel (73, I, 1, calculé par ailleurs) borné par le plafond cumulatif (73, I, 2). -/
def depAdmise (annuel k encours : Nat) : Nat := min annuel (depCumul k encours)
/-- Exploitant individuel : plafond annuel de `depPlafond` puis plafond cumulatif. -/
def depIndividuel (b encours : Nat) : Nat := depAdmise (depPlafond b) 1 encours
theorem depCumul_ex : depCumul 1 12000000 = 3000000 ∧ depCumul 1 16000000 = 0 ∧ depCumul 3 20000000 = 25000000 ∧ depCumul 6 0 = 60000000 ∧ depCumul 0 0 = 15000000 := by decide
theorem depIndividuel_ex : depIndividuel 20000000 0 = 5095900 ∧ depIndividuel 20000000 13000000 = 2000000 ∧ depIndividuel 20000000 15000000 = 0 := by decide
/-- La déduction admise ne dépasse ni le plafond annuel ni le plafond cumulatif. -/
theorem depAdmise_le (a k e : Nat) : depAdmise a k e ≤ a ∧ depAdmise a k e ≤ depCumul k e := by
  unfold depAdmise; omega
/-- Après la déduction, l'encours ne dépasse pas 150 000 € pour un exploitant individuel, sauf s'il les dépassait déjà (aucune déduction alors). -/
theorem depIndividuel_encours (b e : Nat) : e + depIndividuel b e ≤ max e 15000000 := by
  have h : depCumul 1 e = 15000000 - e := by unfold depCumul; rfl
  unfold depIndividuel depAdmise; rw [h]; omega
theorem baMoyenne_ex : baMoyenne 3000000 6000000 9000000 = 6000000 := by decide

/-! ## Crédits et réductions d'IR : garde d'enfants (200 quater B), cotisations syndicales (199 quater C), scolarité (199 quater F), dons « Coluche » (200, 1 ter) -/
def src_credits2 : List Src := [⟨"200 quater B", "LEGIARTI000051213135", "crédit d'impôt égal à 50 % des dépenses effectivement supportées pour la garde des enfants âgés de moins de six ans"⟩, ⟨"200 quater B", "LEGIARTI000051213135", "dans la limite d'un plafond fixé à 3 500 € par enfant à charge et à la moitié de ce montant lorsque l'enfant est réputé à charge égale"⟩, ⟨"199 quater C", "LEGIARTI000030949107", "Le crédit d'impôt est égal à 66 % des cotisations versées prises dans la limite de 1 % du montant du revenu brut désigné à l'article 83"⟩, ⟨"199 quater F", "LEGIARTI000006303194", "61 € par enfant fréquentant un collège"⟩, ⟨"199 quater F", "LEGIARTI000006303194", "153 € par enfant fréquentant un lycée"⟩, ⟨"199 quater F", "LEGIARTI000006303194", "183 € par enfant suivant une formation d'enseignement supérieur."⟩, ⟨"200", "LEGIARTI000053543932", "Le taux de la réduction d'impôt visée au 1 est porté à 75 %"⟩, ⟨"200", "LEGIARTI000053543932", "Ces versements sont retenus dans la limite de 2 000 €."⟩]
/-- Par enfant de moins de six ans : 50 % des dépenses dans la limite de 3 500 € (1 750 € en résidence alternée). -/
def creditGarde (dep : Nat) (alterne : Bool) : Nat := pct 5000 (min dep (if alterne then 175000 else 350000))
/-- 66 % des cotisations retenues dans la limite de 1 % du revenu brut (salaires). -/
def creditSyndical (cot brut : Nat) : Nat := pct 6600 (min cot (pct 100 brut))
/-- Forfaits par enfant : 61 € (collège), 153 € (lycée), 183 € (supérieur). -/
def reducScolarite (col lyc sup : Nat) : Nat := col * 6100 + lyc * 15300 + sup * 18300
/-- Dons aux organismes d'aide aux personnes en difficulté : 75 % dans la limite de 2 000 €, l'excédent rejoignant les dons à 66 % (dans la limite de 20 % du revenu imposable). -/
def reducDonsTotal (d75 d66 rimp : Nat) : Nat := pct 7500 (min d75 200000) + reducDons (d66 + (d75 - 200000)) rimp
theorem garde_ex : creditGarde 500000 false = 175000 ∧ creditGarde 500000 true = 87500 ∧ creditGarde 100000 false = 50000 := by decide
theorem garde_max (dep : Nat) (a : Bool) : creditGarde dep a ≤ 175000 := by
  unfold creditGarde pct; cases a <;> simp <;> omega
theorem syndical_ex : creditSyndical 30000 4000000 = 19800 ∧ creditSyndical 60000 4000000 = 26400 := by decide
theorem scolarite_ex : reducScolarite 1 1 1 = 39700 := by decide
theorem donsTotal_ex : reducDonsTotal 100000 0 3000000 = 75000 ∧ reducDonsTotal 300000 0 3000000 = 216000 := by decide

/-! ## Réductions d'IR (v10) : dons aux partis politiques (200, 3), dépendance en établissement (199 quindecies), prestation compensatoire en capital (199 octodecies) -/
def src_credits3 : List Src := [⟨"200", "LEGIARTI000053543932", "Les dons et cotisations mentionnés à la seconde phrase du premier alinéa du présent 3 sont retenus dans la limite de 15 000 €."⟩, ⟨"199 quindecies", "LEGIARTI000049641796", "bénéficient d'une réduction d'impôt égale à 25 % du montant des dépenses qu'ils supportent effectivement tant au titre de la dépendance que de l'hébergement"⟩, ⟨"199 quindecies", "LEGIARTI000049641796", "Le montant annuel des dépenses ouvrant droit à la réduction d'impôt ne peut pas excéder 10 000 € par personne hébergée."⟩, ⟨"199 octodecies", "LEGIARTI000042907654", "La réduction d'impôt est égale à 25 % du montant des versements effectués"⟩, ⟨"199 octodecies", "LEGIARTI000042907654", "dans la limite d'un plafond égal à 30 500 € apprécié par rapport à la période mentionnée au premier alinéa"⟩, ⟨"199 octodecies", "LEGIARTI000042907654", "le montant ouvrant droit à réduction d'impôt au titre de la première année ne peut excéder le montant du plafond mentionné au deuxième alinéa multiplié par le rapport existant entre le montant des versements de sommes d'argent, des biens ou des droits attribués au cours de l'année considérée, et le montant total du capital"⟩]
/-- Dons et cotisations aux partis politiques retenus dans la limite de 15 000 € par foyer, puis réduction à 66 % avec les autres dons dans la limite de 20 % du revenu imposable. -/
def reducDonsPartis (d66 partis rimp : Nat) : Nat := reducDons (d66 + min partis 1500000) rimp
/-- 25 % des dépenses de dépendance et d'hébergement, dans la limite de 10 000 € par personne hébergée (deux personnes au plus ici). -/
def reducEhpad (d1 d2 : Nat) : Nat := pct 2500 (min d1 1000000 + min d2 1000000)
/-- Prestation compensatoire en capital versée sur l'année : 25 % des versements, le plafond de 30 500 € étant proratisé au rapport versements / capital total
    lorsque le capital dépasse le plafond (cas sans substitution de rente ni report). -/
def reducPrestComp (vers total : Nat) : Nat := pct 2500 (if total ≤ 3050000 then vers else 3050000 * vers / total)
/-- v12 : plafond de 7 500 € par personne physique (loi n° 88-227, art. 11-4, hors CGI, citation relevée sur Légifrance) combiné au plafond CGI de 15 000 € par foyer :
    foyer d'une personne seule plafonné à 7 500 €, couple à 2 × 7 500 € = 15 000 €. -/
def src_partis_pers : List Src := [⟨"Loi n° 88-227 du 11 mars 1988, art. 11-4", "LEGIARTI000035588686", "Les dons consentis et les cotisations versées en qualité d'adhérent d'un ou de plusieurs partis ou groupements politiques par une personne physique dûment identifiée à une ou plusieurs associations agréées en qualité d'association de financement ou à un ou plusieurs mandataires financiers d'un ou de plusieurs partis ou groupements politiques ne peuvent annuellement excéder 7 500 euros."⟩]
def reducDonsPartisFoyer (seul : Bool) (d66 partis rimp : Nat) : Nat := reducDons (d66 + min partis (if seul then 750000 else 1500000)) rimp
theorem partis_pers_ex : reducDonsPartisFoyer true 0 1000000 20000000 = 495000 ∧ reducDonsPartisFoyer false 0 2000000 20000000 = 990000 := by decide
theorem partis_pers_le (d p r : Nat) : reducDonsPartisFoyer true d p r ≤ reducDonsPartisFoyer false d p r := by
  unfold reducDonsPartisFoyer reducDons pct
  simp only [Bool.false_eq_true, ite_true, ite_false]
  apply Nat.div_le_div_right
  apply Nat.mul_le_mul_right
  omega
theorem partis_ex : reducDonsPartis 0 2000000 20000000 = 990000 ∧ reducDonsPartis 100000 50000 3000000 = 99000 ∧ reducDonsPartis 0 1500000 3000000 = 396000 := by decide
theorem ehpad_ex : reducEhpad 800000 800000 = 400000 ∧ reducEhpad 1200000 0 = 250000 := by decide
theorem ehpad_max (a b : Nat) : reducEhpad a b ≤ 500000 := by
  unfold reducEhpad pct; omega
theorem prestComp_ex : reducPrestComp 2000000 2000000 = 500000 ∧ reducPrestComp 3000000 6000000 = 381200 + 50 := by decide
theorem prestComp_max (v t : Nat) (h : v ≤ t) : reducPrestComp v t ≤ 762500 := by
  unfold reducPrestComp pct
  split
  · omega
  · have : 3050000 * v / t ≤ 3050000 := Nat.div_le_of_le_mul (by rw [Nat.mul_comm t]; exact Nat.mul_le_mul_left _ h)
    omega
/-- v15 : SOFICA (199 unvicies) : sommes retenues dans la limite de 25 % du revenu net global et de 18 000 € ; taux 30 %, 36 % ou 48 % selon l'engagement de la société.
    Le texte fixe une limite commune ; l'ordre d'imputation entre taux n'est pas écrit, le modèle impute d'abord le taux le plus élevé (choix le plus favorable, aussi celui d'OpenFisca). -/
def src_sofica : List Src := [⟨"199 unvicies", "LEGIARTI000048806438", "La réduction d'impôt s'applique aux sommes effectivement versées pour les souscriptions mentionnées au 1, retenues dans la limite de 25 % du revenu net global et de 18 000 €."⟩,
  ⟨"199 unvicies", "LEGIARTI000048806438", "La réduction d'impôt est égale à 30 % des sommes retenues au 2."⟩]
def plafSofica (rng : Nat) : Nat := min (pct 2500 rng) 1800000
def reducSofica (e48 g36 f30 rng : Nat) : Nat :=
  let m := plafSofica rng
  let a := min e48 m
  let b := min g36 (m - a)
  let c := min f30 (m - a - b)
  pct 4800 a + pct 3600 b + pct 3000 c
theorem sofica_ex : reducSofica 0 0 1000000 10000000 = 300000 ∧ reducSofica 0 0 3000000 10000000 = 540000 ∧ reducSofica 1000000 1000000 1000000 10000000 = 768000 := by decide
theorem sofica_base_le (e g f r : Nat) : min e (plafSofica r) + min g (plafSofica r - min e (plafSofica r)) + min f (plafSofica r - min e (plafSofica r) - min g (plafSofica r - min e (plafSofica r))) ≤ 1800000 := by
  unfold plafSofica; omega
/-- v15 : souscription au capital de PME (199 terdecies-0 A, I et II) : 18 % des versements retenus dans la limite annuelle de 50 000 € (personne seule) ou 100 000 € (couple). -/
def src_pme : List Src := [⟨"199 terdecies-0 A", "LEGIARTI000053543691", "Les versements ouvrant droit à la réduction d'impôt mentionnée au I sont retenus dans la limite annuelle de 50 000 € pour les contribuables célibataires, veufs ou divorcés et de 100 000 € pour les contribuables mariés ou liés par un pacte civil de solidarité soumis à imposition commune."⟩]
def reducPme (seul : Bool) (vers : Nat) : Nat := pct 1800 (min vers (if seul then 5000000 else 10000000))
theorem pme_ex : reducPme true 3000000 = 540000 ∧ reducPme true 8000000 = 900000 ∧ reducPme false 8000000 = 1440000 := by decide
theorem pme_max (s : Bool) (v : Nat) : reducPme s v ≤ 1800000 := by
  unfold reducPme pct; cases s <;> simp only [Bool.false_eq_true, ite_true, ite_false] <;> omega


/-! v16 : FIP Corse et outre-mer (VI de l'article 199 terdecies-0 A, rédaction en vigueur au 21/02/2026) et FCPI investis en
jeunes entreprises innovantes (dernier alinéa du I et C de l'article 199 terdecies-0 A bis). Versements retenus après frais
d'entrée et à proportion du quota d'investissement : l'appelant fournit le montant déjà proratisé. -/
def src_fip : List Src := [⟨"199 terdecies-0 A", "LEGIARTI000053543691", "Les contribuables domiciliés fiscalement en France peuvent bénéficier d'une réduction de leur impôt sur le revenu égale à 30 % des versements effectués au titre de souscriptions en numéraire de parts de fonds d'investissement de proximité"⟩,
  ⟨"199 terdecies-0 A", "LEGIARTI000053543691", "dans les limites annuelles de 12 000 € pour les contribuables célibataires, veufs ou divorcés et de 24 000 € pour les contribuables mariés ou pour ceux liés par un pacte civil de solidarité et soumis à imposition commune."⟩]
/-- Plafond commun aux FIP Corse et outre-mer : le B du VI vise « les versements ouvrant droit à la réduction d'impôt mentionnée au A », qui couvre les deux. -/
def reducFip (seul : Bool) (corse om : Nat) : Nat := pct 3000 (min (corse + om) (if seul then 1200000 else 2400000))
theorem fip_ex : reducFip true 1000000 0 = 300000 ∧ reducFip true 2000000 0 = 360000 ∧ reducFip false 0 3000000 = 720000 ∧ reducFip true 1000000 1000000 = 360000 := by decide
theorem fip_max (s : Bool) (c o : Nat) : reducFip s c o ≤ 720000 := by
  unfold reducFip pct; cases s <;> simp only [Bool.false_eq_true, ite_true, ite_false] <;> omega
def src_fcpi_jei : List Src := [⟨"199 terdecies-0 A bis", "LEGIARTI000053543717", "le taux de la réduction d'impôt est porté à 30 % pour les souscriptions mentionnées au I du présent article."⟩,
  ⟨"199 terdecies-0 A bis", "LEGIARTI000053543717", "Les versements mentionnés au I du présent article sont retenus dans la limite d'un montant de 75 000 € pour les contribuables célibataires, veufs ou divorcés et de 150 000 € pour les contribuables mariés ou liés par un pacte civil de solidarité et soumis à imposition commune."⟩]
def reducFcpiJei (seul : Bool) (vers : Nat) : Nat := pct 3000 (min vers (if seul then 7500000 else 15000000))
theorem fcpi_jei_ex : reducFcpiJei true 5000000 = 1500000 ∧ reducFcpiJei true 10000000 = 2250000 ∧ reducFcpiJei false 10000000 = 3000000 := by decide
/-- III de l'article 199 terdecies-0 A bis : l'avantage cumulé ne dépasse pas 50 000 € sur 2024-2028 ; le cumul reste à la charge de l'appelant. -/
def plafFcpiJeiPeriode (dejaObtenu reduc : Nat) : Nat := min reduc (5000000 - dejaObtenu)
theorem fcpi_jei_periode (d r : Nat) : d + plafFcpiJeiPeriode d r ≤ max d 5000000 := by unfold plafFcpiJeiPeriode; omega
/-! v17 : rentes de survie et contrats d'épargne handicap (199 septies, I) : 25 % des primes, plafond global de 1 525 € majoré de 300 € par personne à charge. -/
def src_rente_survie : List Src := [⟨"199 septies", "LEGIARTI000048806424", "ouvrent droit à une réduction d'impôt sur le revenu de 25 % dans la limite d'un plafond global de versements annuels égal à 1 525 € majoré de 300 € par personne à charge"⟩]
def reducRenteSurvie (nPac primes : Nat) : Nat := pct 2500 (min primes (152500 + 30000 * nPac))
theorem rente_survie_ex : reducRenteSurvie 0 200000 = 38125 ∧ reducRenteSurvie 2 300000 = 53125 ∧ reducRenteSurvie 2 100000 = 25000 := by decide
theorem rente_survie_mono (n p : Nat) : reducRenteSurvie n p ≤ reducRenteSurvie (n + 1) p := by
  unfold reducRenteSurvie; exact pct_mono _ (by omega)

/-! ## v18 : défense des forêts contre l'incendie (200 decies A) -/
def src_dfci : List Src := [⟨"200 decies A", "LEGIARTI000028447536", "La réduction d'impôt est égale à 50 % des cotisations versées prises dans la limite de 1 000 € par foyer fiscal."⟩]
/-- 50 % des cotisations versées aux associations syndicales autorisées de défense des forêts contre l'incendie, retenues dans la limite de 1 000 € par foyer. -/
def reducDfci (cot : Nat) : Nat := pct 5000 (min cot 100000)
theorem dfci_ex : reducDfci 50000 = 25000 ∧ reducDfci 100000 = 50000 ∧ reducDfci 250000 = 50000 := by decide
theorem dfci_max (c : Nat) : reducDfci c ≤ 50000 :=
  calc reducDfci c ≤ pct 5000 100000 := pct_mono 5000 (Nat.min_le_right c 100000)
    _ = 50000 := by decide

def src_aidper : List Src := [⟨"200 quater A", "LEGIARTI000051765119", "a. 25 % du montant des dépenses mentionnées au 1 ;"⟩, ⟨"200 quater A", "LEGIARTI000051765119", "la somme de 5 000 € pour une personne célibataire, veuve ou divorcée et de 10 000 € pour un couple marié soumis à imposition commune. Cette somme est majorée de 400 € par personne à charge"⟩,
  ⟨"200 quater A", "LEGIARTI000051765119", "a bis. 40 % du montant des dépenses mentionnées au 1 bis."⟩, ⟨"200 quater A", "LEGIARTI000051765119", "Payés entre le 1er janvier 2005 et le 31 décembre 2025"⟩, ⟨"200 quater A", "LEGIARTI000051765119", "ne peut excéder la somme de 20 000 €"⟩]
/-- 200 quater A : équipements d'adaptation au handicap ou à la perte d'autonomie (1, payés au plus tard le 31/12/2025 ; 25 % dans la limite de 5 000 € ou 10 000 €, majorée de 400 € par personne à charge et 200 € par enfant en résidence alternée)
et travaux de prévention des risques technologiques (1 bis, payés au plus tard le 31/12/2026 ; 40 % dans la limite de 20 000 €). Montants en centimes, une seule année de la période de cinq ans. -/
def plafAidePers (seul : Bool) (nPac nAlt : Nat) : Nat := (if seul then 500000 else 1000000) + 40000 * nPac + 20000 * nAlt
def creditAidePers (annee : Nat) (seul : Bool) (nPac nAlt dep pprt : Nat) : Nat :=
  (if annee ≤ 2025 then pct 2500 (min dep (plafAidePers seul nPac nAlt)) else 0) + (if annee ≤ 2026 then pct 4000 (min pprt 2000000) else 0)
theorem aidper_ex : creditAidePers 2025 true 0 0 300000 0 = 75000 ∧ creditAidePers 2025 true 0 0 800000 0 = 125000 ∧
    creditAidePers 2025 false 2 0 1200000 0 = 270000 ∧ creditAidePers 2025 true 0 0 0 2500000 = 800000 := by decide
theorem aidper_2026 (s : Bool) (n m d p : Nat) : creditAidePers 2026 s n m d p = pct 4000 (min p 2000000) := by simp [creditAidePers]
theorem aidper_pprt_max (a : Nat) (s : Bool) (n m p : Nat) : creditAidePers a s n m 0 p ≤ 800000 := by
  unfold creditAidePers
  have h1 : pct 4000 (min p 2000000) ≤ 800000 := calc pct 4000 (min p 2000000) ≤ pct 4000 2000000 := pct_mono 4000 (Nat.min_le_right p 2000000)
      _ = 800000 := by decide
  have h0 : pct 2500 (min 0 (plafAidePers s n m)) = 0 := by simp [pct]
  split <;> split <;> simp_all

/-! ## v20 : objets mobiliers classés monuments historiques (199 duovicies) -/
def src_mohist : List Src := [⟨"199 duovicies", "LEGIARTI000037099626", "La réduction d'impôt est égale à 18 % des sommes effectivement versées et restant à la charge du propriétaire, retenues dans la limite annuelle de 20 000 € par contribuable."⟩]
/-- 18 % des dépenses de conservation ou de restauration d'objets mobiliers classés, retenues dans la limite annuelle de 20 000 € par contribuable (foyer). -/
def reducMonHist (dep : Nat) : Nat := pct 1800 (min dep 2000000)
theorem mohist_ex : reducMonHist 1000000 = 180000 ∧ reducMonHist 2000000 = 360000 ∧ reducMonHist 3500000 = 360000 := by decide
theorem mohist_max (d : Nat) : reducMonHist d ≤ 360000 :=
  calc reducMonHist d ≤ pct 1800 2000000 := pct_mono 1800 (Nat.min_le_right d 2000000)
    _ = 360000 := by decide
theorem mohist_mono {x y : Nat} (h : x ≤ y) : reducMonHist x ≤ reducMonHist y :=
  pct_mono 1800 (by omega)

def src_repsoc : List Src := [⟨"199 terdecies-0 B", "LEGIARTI000036428982", "peuvent bénéficier d'une réduction de leur impôt sur le revenu égale à 25 % du montant des intérêts des emprunts contractés pour acquérir, dans le cadre d'une opération de reprise, une fraction du capital d'une société"⟩,
  ⟨"199 terdecies-0 B", "LEGIARTI000036428982", "Ils sont retenus dans la limite annuelle de 20 000 € pour les contribuables célibataires, veufs ou divorcés et de 40 000 € pour les contribuables mariés soumis à imposition commune."⟩,
  ⟨"199 terdecies-0 B", "LEGIARTI000036428982", "Ces dispositions s'appliquent aux emprunts contractés jusqu'au 31 décembre 2011."⟩]
/-- 199 terdecies-0 B : 25 % des intérêts d'emprunts de reprise de société (emprunts contractés au plus tard le 31/12/2011), retenus dans la limite annuelle de 20 000 € (personne seule, `seul = true`) ou 40 000 € (couple marié soumis à imposition commune). Montants en centimes. -/
def reducRepriseSoc (seul : Bool) (interets : Nat) : Nat := pct 2500 (min interets (if seul then 2000000 else 4000000))
theorem repsoc_ex : reducRepriseSoc true 1000000 = 250000 ∧ reducRepriseSoc true 3000000 = 500000 ∧
    reducRepriseSoc false 3000000 = 750000 ∧ reducRepriseSoc false 5000000 = 1000000 := by decide
theorem repsoc_max (s : Bool) (i : Nat) : reducRepriseSoc s i ≤ 1000000 := by
  unfold reducRepriseSoc
  have h : min i (if s then 2000000 else 4000000) ≤ 4000000 := by cases s <;> simp <;> omega
  calc pct 2500 (min i (if s then 2000000 else 4000000)) ≤ pct 2500 4000000 := pct_mono 2500 h
    _ = 1000000 := by decide
theorem repsoc_couple_ge (i : Nat) : reducRepriseSoc true i ≤ reducRepriseSoc false i :=
  pct_mono 2500 (by simp; omega)

def src_malraux : List Src := [⟨"199 tervicies", "LEGIARTI000048806449", "La réduction d'impôt est égale à 22 % du montant des dépenses mentionnées au II, retenues dans la limite prévue au II bis."⟩,
  ⟨"199 tervicies", "LEGIARTI000048806449", "Ce taux est porté à 30 % lorsque les dépenses sont effectuées pour des immeubles mentionnés au a du 1° ou aux 2° ou 2° bis du I."⟩,
  ⟨"199 tervicies", "LEGIARTI000048806449", "ne peut excéder globalement 400 000 € par contribuable et pour une période de quatre années consécutives."⟩]
/-- 199 tervicies (Malraux) : 30 % des dépenses sur les immeubles du a du 1°, du 2° ou du 2° bis du I (`d30`) et 22 % des autres (`d22`),
dans la limite globale de 400 000 € par contribuable sur quatre années consécutives ; une seule année, sans dépense antérieure dans la période,
les dépenses à 30 % imputées d'abord sur la limite (ordre le plus favorable, celui de la déclaration). Montants en centimes. -/
def reducMalraux (d30 d22 : Nat) : Nat :=
  pct 3000 (min d30 40000000) + pct 2200 (min d22 (40000000 - min d30 40000000))
theorem malraux_ex : reducMalraux 10000000 0 = 3000000 ∧ reducMalraux 0 20000000 = 4400000 ∧
    reducMalraux 30000000 20000000 = 11200000 ∧ reducMalraux 50000000 10000000 = 12000000 := by decide
theorem malraux_base (d30 d22 : Nat) : min d30 40000000 + min d22 (40000000 - min d30 40000000) ≤ 40000000 := by omega
theorem malraux_max (d30 d22 : Nat) : reducMalraux d30 d22 ≤ 12000000 := by
  unfold reducMalraux pct
  have h1 := Nat.min_le_right d30 40000000
  have h2 : min d22 (40000000 - min d30 40000000) ≤ 40000000 - min d30 40000000 := Nat.min_le_right _ _
  generalize min d30 40000000 = a at h1 h2
  generalize min d22 (40000000 - a) = b at h2
  omega

def src_agriDiff : List Src := [⟨"199 vicies A", "LEGIARTI000006303322", "La réduction d'impôt est égale à 50 % des intérêts imposés dans la catégorie des revenus de capitaux mobiliers et soumis au barème de l'impôt sur le revenu défini au 1 du I de l'article 197. Les intérêts sont retenus dans la limite annuelle de 5 000 € pour les contribuables célibataires, veufs ou divorcés et de 10 000 € pour les contribuables mariés ou pour les partenaires liés par un pacte civil de solidarité soumis à une imposition commune."⟩]
/-- 199 vicies A : 50 % des intérêts de paiement différé accordés à des exploitants agricoles, retenus dans la limite annuelle de 5 000 € (personne seule, `seul = true`) ou 10 000 € (couple). Montants en centimes. -/
def reducAgriDiff (seul : Bool) (interets : Nat) : Nat := pct 5000 (min interets (if seul then 500000 else 1000000))
theorem agriDiff_ex : reducAgriDiff true 300000 = 150000 ∧ reducAgriDiff true 800000 = 250000 ∧
    reducAgriDiff false 800000 = 400000 ∧ reducAgriDiff false 1500000 = 500000 := by decide
theorem agriDiff_max (s : Bool) (i : Nat) : reducAgriDiff s i ≤ 500000 := by
  unfold reducAgriDiff
  have h : min i (if s then 500000 else 1000000) ≤ 1000000 := by cases s <;> simp <;> omega
  calc pct 5000 (min i (if s then 500000 else 1000000)) ≤ pct 5000 1000000 := pct_mono 5000 h
    _ = 500000 := by decide
theorem agriDiff_couple_ge (i : Nat) : reducAgriDiff true i ≤ reducAgriDiff false i :=
  pct_mono 5000 (by simp; omega)

end CgiLean.Calc.Taxes
