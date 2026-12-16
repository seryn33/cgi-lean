#!/bin/bash
# ENF-02 : aucun sorry, aucun native_decide, aucun axiome déclaré ; #print axioms sur des théorèmes témoins.
export PATH=$HOME/.elan/bin:$PATH
cd "$(dirname "$0")/.."
fail=0
S=$(grep -rnwE --include=*.lean "sorry|admit" CgiLean | grep -vE '`(sorry|admit)`' | wc -l); echo "sorry/admit: $S"; [ $S -eq 0 ] || fail=1
N=$(grep -rn --include=*.lean native_decide CgiLean | grep -v "^\S*:\s*--" | grep -v "sans .native_decide" | wc -l); echo "native_decide: $N"; [ $N -eq 0 ] || fail=1
A=$(grep -rnE --include=*.lean "^\s*(axiom|unsafe|@\[implemented_by|@\[extern)" CgiLean | wc -l); echo "axiom/unsafe/implemented_by/extern: $A"; [ $A -eq 0 ] || fail=1
T=$(grep -rhE --include=*.lean "^theorem " CgiLean | wc -l); echo "théorèmes: $T"
# témoins : axiomes réellement utilisés
tmp=$(mktemp -d "${TMPDIR:-/tmp}/cgi-audit.XXXXXXXX") || exit 1
trap 'rm -rf "$tmp"' EXIT
cat > "$tmp/axcheck.lean" <<'L' || exit 1
import CgiLean
#print axioms CgiLean.Catalogue.ref_01_0024
#print axioms CgiLean.Catalogue.ref_01_0059
#print axioms CgiLean.S.Cgi.index_complete
#print axioms CgiLean.S.Cgi.B000.in_index
#print axioms CgiLean.R.Cgi000.ok_resolve
#print axioms CgiLean.R.Cgi000.missing_absent
L
echo "#print axioms CgiLean.F.Proved00.all_proved" >> "$tmp/axcheck.lean" || exit 1
echo "#print axioms CgiLean.F.Mechanical.none_marked_proved" >> "$tmp/axcheck.lean" || exit 1
for t in CgiLean.T.Cgi.B000.all_ok CgiLean.T.Cgi.B000.counts CgiLean.Calc.Taxes.ifi_seuil CgiLean.Calc.Taxes.partis_pers_ex CgiLean.Calc.Taxes.partis_pers_le CgiLean.Calc.Taxes.dmtg_mono CgiLean.Calc.Taxes.is_mono CgiLean.Lint.witness CgiLean.Lint.refuse CgiLean.Lint.lf2026_cibs_L_422_23_548201 CgiLean.Calc.Taxes.bofip_ifi_230 CgiLean.Calc.Taxes.plaf_inactif CgiLean.Calc.Taxes.dmtg_ordre CgiLean.Calc.Taxes.sap_max CgiLean.Calc.Taxes.cir_ex CgiLean.Calc.Taxes.microNet_le CgiLean.Calc.Taxes.reducDom_le CgiLean.Calc.Taxes.regimeBic_ex CgiLean.Calc.Taxes.regimeBa_ex CgiLean.Calc.Taxes.dep_le_max CgiLean.Calc.Taxes.dep_le_benef CgiLean.Calc.Taxes.garde_max CgiLean.Calc.Taxes.syndical_ex CgiLean.Calc.Taxes.donsTotal_ex CgiLean.Calc.Taxes.seuilRsi_2026 CgiLean.Calc.Taxes.indexeMillier_mono CgiLean.Calc.Taxes.indexeMillier_millier CgiLean.Calc.Taxes.depIndividuel_encours CgiLean.Calc.Taxes.partis_ex CgiLean.Calc.Taxes.ehpad_max CgiLean.Calc.Taxes.prestComp_max; do echo "#print axioms $t" >> "$tmp/axcheck.lean" || exit 1; done
# Le rapport et le contrôle doivent porter sur la même exécution de Lean.
lake env lean "$tmp/axcheck.lean" > "$tmp/rapport" 2>&1 || fail=1
sort "$tmp/rapport" | uniq -c
grep -E "sorryAx|ofReduceBool|trustCompiler" "$tmp/rapport"
[ $? -eq 1 ] || fail=1  # seule l'absence de correspondance est admise
echo "AUDIT $([ $fail -eq 0 ] && echo OK || echo FAIL)"; exit $fail
