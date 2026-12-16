"""Rejeu E1b depuis la racine par python3 -B -m work_l4v30.appliquer.

--write reconstruit uniquement les sorties E1b. Les sources v29 restent
intactes. --base accepte une copie locale du rules.json vérifié de v29.
"""
import argparse
from collections import Counter
import csv
import io
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

from .historique import ROOT, RESULTS, COURT
from .mesure import TRAVAIL, GUIDE, MESURE, base, contexte, empreinte, verifier
from .procedure import QUESTION, parcours
from .rapprocher import analogies
from tools.rules_direct import CODES, key

SHA = "9ec39d1379a9b69af50f259b343d68db2f619bbce9bd00152ea84b848588c0b6"
DIRECT = ROOT / "data/rules_reading_direct_v30.jsonl"
AUTRES = ROOT / "data/rules_reading_v30_autres.jsonl"
JOURNAL = TRAVAIL / "relabels_v30.txt"
COUVERTURE = TRAVAIL / "parcours_v30.tsv"
BILAN = RESULTS / "rules_corrections_v30.json"


def origine(chemin=None):
    if chemin:
        if empreinte(chemin) != SHA:
            raise ValueError("Empreinte de la base v29 incorrecte")
        return json.loads(chemin.read_bytes())
    # Dossier temporaire propre, le générateur n'écrit jamais dans le dépôt
    # pendant la reconstruction de la base. Exclure les deux surcharges.
    with tempfile.TemporaryDirectory(dir=ROOT) as temp:
        t = Path(temp)
        for rep in ("data", "tools", "results"):
            (t / rep).mkdir()
        for motif in ("tools/*.py", "data/rules_reading_*.jsonl", "data/corpus.json",
                      "data/rules_model.json", "results/rules_model_cv.json"):
            for p in ROOT.glob(motif):
                if p not in (DIRECT, AUTRES):
                    shutil.copyfile(p, t / p.relative_to(ROOT))
        subprocess.run([sys.executable, "-B", "tools/rules.py"], cwd=t,
                       check=True, stdout=subprocess.DEVNULL)
        return origine(t / "data/rules.json")


def identifiant(i, d, direct):
    if key(d) in direct:
        lot, src = direct[key(d)]
        if (d["quote"], d["article"]) != (src["quote"], src["article"]):
            raise ValueError(key(d))
        return f"{lot}-{src['n']}"
    return f"R{i}"


def annotations():
    choix = {}
    for groupe in ("acte", "calcul", "critere", "rapprochements", "series",
                   "effets", "assiettes", "formalites", "contexte"):
        with (TRAVAIL / f"{groupe}.tsv").open(encoding="utf-8") as f:
            for i, code, motif in csv.reader(f, delimiter="\t"):
                if i in choix or code not in QUESTION or not motif.strip() or code == "NR":
                    raise ValueError(f"annotation {i} {groupe}")
                choix[i] = code, motif, groupe
    return choix


def lignes(rows):
    return "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows)


def tsv(rows):
    stream = io.StringIO()
    csv.writer(stream, delimiter="\t", lineterminator="\n").writerows(rows)
    return stream.getvalue()


def revision(regles, direct, ps, decisions):
    """La trace des indices est établie avant consultation des arbitrages."""
    items = [(i, r) for i, r in enumerate(regles) if r.get("role") != "element"]
    textes = [r for i, r in items]
    ids = [identifiant(i, r, direct) for i, r in items]
    if len(set(ids)) != len(items) or len({key(d) for d in textes} & direct.keys()) != len(direct):
        raise ValueError("couverture des lots")
    avis, anciens, refs, concordants = [], [], {}, {}
    for j, r in enumerate(textes):
        k = key(r)
        p = ps[k[:2]]
        if not p[k[2]].startswith(r["quote"], k[3]):
            raise ValueError(f"désalignement {k}")
        propositions = parcours(r["quote"], p, *k[2:])
        ancien = COURT[r["kind"]]
        avis.append(propositions)
        anciens.append(ancien)
        if k in direct:
            src = direct[k][1]
            if src["carries_rule"] and src["read_kind"] != r["kind"]:
                raise ValueError(k)
            if src["carries_rule"]:
                refs[j] = ancien
        if propositions and propositions[0].code == ancien:
            concordants[j] = ancien
    # Comparaison de chaque règle aux autres articles, même sans prédicat
    # explicite. La proximité ne donne jamais le code de production.
    directes = analogies(textes, ps, refs)
    confirmees = analogies(textes, ps, concordants)
    for j, (a, b) in enumerate(zip(directes, confirmees, strict=True)):
        r, i, ancien = textes[j], ids[j], anciens[j]
        prop = avis[j][0].code if avis[j] else None
        if r["basis"] == "lecture_sans_regle" and key(r) in direct:
            statut = "hors prescription"
        elif prop:
            statut = "concordant" if prop == ancien else "confrontation"
        elif a[0] != ancien and ((a[1] >= .65 and a[2] >= .6) or
                (a[1] >= .52 and b[0] == a[0] and b[1] >= .48 and b[2] >= .58)):
            statut = "analogie à examiner"
        else:
            statut = "sans indice décisif"
        code, motif, groupe = decisions.pop(i, (ancien, "", ""))
        if groupe:
            if code == ancien or statut == "hors prescription":
                raise ValueError(f"changement invalide {i} {groupe}")
            if groupe in ("acte", "calcul", "critere") and statut != "confrontation":
                raise ValueError(f"proposition absente {i}")
        def resume(v):
            return [v[0], v[1], v[2], ids[v[3]] if v[3] is not None else ""]
        yield i, r, ancien, code, motif, groupe, [i, *key(r), ancien,
              ",".join(x.code for x in avis[j]), avis[j][0].mode if prop else "",
              *resume(a), *resume(b), statut, groupe, QUESTION[code], code]
    if decisions:
        raise ValueError(f"annotations sans cible {list(decisions)[:10]}")


def calcul(chemin=None):
    verifier()  # La mesure doit exister et correspondre aux deux passes et au guide.
    regles, direct, ps = origine(chemin), base(), contexte()
    journal, nouvelles, autres, couverture = [], [], [], []
    par_unite = {}
    for i, d, a, b, motif, groupe, ligne in revision(regles, direct, ps, annotations()):
        k = key(d)
        couverture.append(ligne)
        par_unite[k[:3]] = i, b
        if a == b:
            continue
        journal.append([i, *k, d["article"], a, b, QUESTION[b], groupe, motif])
        if k in direct:
            src = direct[k][1]
            nouvelles.append(dict(src, read_kind=CODES[b], also=None, reader="Révision E1b au guide v7",
                                   origine_v30=i, question=QUESTION[b]))
        else:
            autres.append(dict(n=len(autres), code=k[0], stem=k[1], unit=k[2], start=k[3],
                               article=d["article"], quote=d["quote"], avant=d["kind"],
                               read_kind=CODES[b], question=QUESTION[b]))
    if (len(regles), len(couverture), len(direct)) != (47620, 27879, 17940):
        raise ValueError("population incomplète")
    # Même règle d'héritage que tools/rules_v6.py. Les barèmes n'ont aucun
    # des quinze codes du guide. Journaliser aussi les changements induits.
    heritages = 0
    for j, d in enumerate(regles):
        if d.get("role") != "element" or d["kind"] == "bareme":
            continue
        k = key(d)
        source = (*k[:2], d["intro_unit"])
        i, b = par_unite[source]
        a = COURT[d["kind"]]
        heritages += 1
        if a != b:
            journal.append([f"R{j}", *k, d["article"], a, b, QUESTION[b], "élément",
                            f"Fonction du chapeau {i}, règle C."])
    par_transition = Counter(f"{l[6]}>{l[7]}" for l in journal)
    bilan = dict(
        base="11d459b", sha256_regles_avant=SHA, guide=empreinte(GUIDE), mesure=empreinte(MESURE),
        principales=len(couverture), entrees_directes=len(direct), elements=heritages,
        baremes_hors_grille=len(regles)-len(couverture)-heritages,
        par_statut=Counter(l[-4] for l in couverture),
        changements_directs=len(nouvelles), autres_principales=len(autres),
        changements_elements=len(journal)-len(nouvelles)-len(autres), changements=len(journal),
        transitions=dict(sorted(par_transition.items())),
        par_groupe=Counter(l[9] for l in journal), par_question=Counter(l[8] for l in journal),
        par_texte=Counter(l[1] for l in journal),
        methode="Chaque règle principale passe par l'analyse de la proposition, des reprises et des chapeaux, puis par deux comparaisons entre articles. Les décisions motivées priment. Sans décision, la lecture est conservée. Les éléments héritent de leur introduction. Les barèmes sont hors grille.")
    entete = "lot-n code stem unit start article avant apres question groupe raison".split()
    colonnes = ("lot-n code stem unit start avant indices source voisin score part id_voisin "
                "voisin_confirme score_confirme part_confirmee id_confirme statut revue question_finale apres").split()
    return {DIRECT: lignes(nouvelles), AUTRES: lignes(autres), JOURNAL: tsv([entete, *journal]),
            COUVERTURE: tsv([colonnes, *couverture]),
            BILAN: json.dumps(bilan, ensure_ascii=False, indent=1) + "\n"}, bilan


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--base", type=Path)
    cli.add_argument("--write", action="store_true")
    args = cli.parse_args()
    sorties, bilan = calcul(args.base)
    for chemin, texte in sorties.items():
        if args.write:
            chemin.write_text(texte, encoding="utf-8")
        elif chemin.read_text(encoding="utf-8") != texte:
            raise SystemExit(f"Écart dans {chemin}")
    print({k: v for k, v in bilan.items() if k != "transitions"})
