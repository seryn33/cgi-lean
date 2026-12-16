"""Confronter les deux passes v7 sur les seules clés des seize contrôles clos."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path

from tools.rules_control_v29 import page_line
from tools.rules_direct import CODES, key
from .historique import ROOT, RESULTS, lectures
from .procedure import QUESTION, parcours

TRAVAIL = Path(__file__).parent
GUIDE = ROOT / "data/rules_reading_guide_v7.txt"
MESURE = RESULTS / "reproductibilite_v7.json"


def empreinte(f):
    return hashlib.sha256(f.read_bytes()).hexdigest()


def contexte():
    return {(a["code"], a["stem"]): [p for p in a["body"].split("\n") if p.strip()]
            for a in json.loads((ROOT / "data/corpus.json").read_bytes())["articles"]}


def base():
    """Conserver les clés et citations des lots, sans utiliser leurs codes pour la mesure."""
    index = {}
    for lot in [f"{i:02}" for i in range(1, 76)] + ["B3"]:
        suffixe = "blind3_ref" if lot == "B3" else "lot" + lot
        for i, ligne in enumerate((ROOT / f"data/rules_reading_direct_{suffixe}.jsonl").read_bytes().splitlines()):
            r = json.loads(ligne)
            if r["n"] != i or key(r) in index:
                raise ValueError(f"rang ou clé {lot}-{i}")
            index[key(r)] = (lot, r)
    for ligne in (ROOT / "data/rules_reading_direct_v29_ref.jsonl").read_bytes().splitlines():
        r = json.loads(ligne)
        lot, precedent = index[key(r)]
        if lot != "B3" or precedent["quote"] != r["quote"]:
            raise ValueError("surcharge de référence")
        index[key(r)] = (lot, r)
    return index


def pages(dossier):
    """Restituer, pour contrôle méthodologique, les deux cahiers après consommation."""
    dossier.mkdir(parents=True, exist_ok=True)
    index, ps = base(), contexte()
    for nom, champ in (("initiale", "initial"), ("lecteur", "lecteur")):
        with (dossier / f"long_{nom}.txt").open("x", encoding="utf-8") as f:
            for r in lectures():
                if r["initial"] == r["lecteur"]:
                    continue
                page = page_line(r["rang"], index[r["cle"]][1], ps)
                print(f"{r['version']}.{r['rang']} {r[champ]} {page}", file=f)


def passe(nom, attendus):
    reponses = {}
    for ligne in (TRAVAIL / nom).read_text(encoding="utf-8").splitlines():
        v, rang, code, motif = ligne.split("\t")
        k = int(v), int(rang)
        codes = code.split("~")
        if (k in reponses or not motif.strip() or len(set(codes)) != len(codes)
                or len(codes) > 2 or not set(codes) <= CODES.keys()):
            raise ValueError(f"{nom} {k}")
        reponses[k] = code
    if set(reponses) != attendus:
        raise ValueError(f"couverture de {nom}")
    return reponses


def comparer(nom, guide, lignes):
    attendus = {(r["version"], r["rang"]) for r in lignes if r["initial"] != r["lecteur"]}
    a, b = [passe(f"{nom}_{suffixe}.tsv", attendus) for suffixe in ("initiale", "lecteur")]
    etats = Counter()
    cas = []
    for r in lignes:
        k = r["version"], r["rang"]
        if k not in attendus:
            continue
        x, y = a[k], b[k]
        code = None
        if "~" in x or "~" in y:
            etat = "doute"
        elif x != y:
            etat = "divergence"
        else:
            code = x
            etat = "initial" if x == r["initial"] else "lecteur" if x == r["lecteur"] else "autre"
        etats[etat] += 1
        cas.append(dict(version=k[0], rang=k[1], initial=r["initial"], lecteur=r["lecteur"],
                        passe_initiale=x, passe_lecteur=y, etat=etat, code=code, question=QUESTION.get(code)))
    n = len(cas)
    tranches = sum(etats[t] for t in ("initial", "lecteur", "autre"))
    return dict(guide_sha256=empreinte(guide), caracteres=len(guide.read_text()), n=n,
                tranches=tranches, taux=round(tranches/n, 5), ventilation=dict(etats),
                choix_parmi_les_deux=tranches-etats["autre"], cas=cas)


def construire():
    lignes = lectures()
    initial = comparer("passe", TRAVAIL / "guide_provisoire.txt", lignes)
    final = comparer("revision", GUIDE, lignes)
    # Contrôle de portée de la traduction linguistique, séparé du vote humain.
    # Les règles dont le code est commun sont conservées dans le dénominateur.
    ps, index = contexte(), base()
    chiffres = {"accords": Counter(), "desaccords": Counter()}
    for r in lignes:
        k = r["cle"]
        d = index[k][1]
        if d["article"] != r["article"] or not ps[k[:2]][k[2]].startswith(d["quote"], k[3]):
            raise ValueError(k)
        avis = parcours(d["quote"], ps[k[:2]], *k[2:])
        code = avis[0].code if avis else None
        c = chiffres["accords" if r["initial"] == r["lecteur"] else "desaccords"]
        c["n"] += 1
        c["indice"] += bool(avis)
        c["meme_que_initial"] += code == r["initial"]
        c["meme_que_lecteur"] += code == r["lecteur"]
    return dict(
        base="11d459b", n=len(lignes), accords_historiques=len(lignes)-final["n"],
        methode=[
            "Développement sur les 960 clés consommées. Les 702 accords ne sont pas crédités comme écarts résolus.",
            "Deux passes du même modèle, chacune partant d'une hypothèse historique, sans consulter l'autre passe. Citation et contexte reconstruits au format v29. La phase de développement a accès aux archives.",
            "Un écart est tranché si les deux passes rendent le même code unique. Le code peut être tiers. Tout doute, même partagé ou avec le même choix principal, et toute divergence restent ouverts.",
            "Les fichiers passe_*.tsv puis revision_*.tsv donnent les motifs individuels. La révision précise les frontières repérées sur ces mêmes textes. Elle conserve les décisions que les précisions ne modifient pas.",
            "Le diagnostic des indices explicites sur les 960 textes est distinct des deux passes. Il ne leur fournit aucun code. Ni le diagnostic ni la convergence après révision ne prédisent un accord aveugle."
        ], indices_sur_textes=chiffres, avant_precisions=initial, v7=final)


def verifier(ecrire=False):
    mesure = construire()
    texte = json.dumps(mesure, ensure_ascii=False, indent=1) + "\n"
    if ecrire:
        MESURE.write_text(texte, encoding="utf-8")
    elif MESURE.read_text(encoding="utf-8") != texte:
        raise ValueError("Mesure de développement à vérifier")
    return mesure


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--write", action="store_true")
    cli.add_argument("--pages", type=Path)
    args = cli.parse_args()
    if args.pages:
        pages(args.pages)
    else:
        bilan = verifier(args.write)
        for etape in ("avant_precisions", "v7"):
            print(etape, {k: v for k, v in bilan[etape].items() if k != "cas"})
        print(bilan["indices_sur_textes"])
