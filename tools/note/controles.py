"""Accords des contrôles clos. Toutes les valeurs publiées sont sur 100.

Depuis la racine, régénérer l'extrait avec les pièces versionnées :
python3 -B -m tools.note.controles
"""
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
from statistics import NormalDist

from tools.rules_archives_l4 import chemin
from tools.rules_control_v31 import V30, V31, protocole

TIRAGES = ((V30, "work_l4v30"), (V31, "work_l4v31bis"))

EXTRAIT = "tools/note/mesures.json"
NIVEAU = 95
OBJECTIF_STRICT = 90
Z = NormalDist().inv_cdf((1 + NIVEAU / 100) / 2)


def _score(k, n):
    if not 0 <= k <= n or n <= 0:
        raise ValueError(f"Effectifs invalides {k}/{n}")
    p = k / n
    centre = p + Z**2 / (2 * n)
    marge = Z * (p * (1 - p) / n + Z**2 / (4 * n**2)) ** 0.5
    # Stabilise la sérialisation des nombres flottants entre plateformes.
    # Les effectifs restent exacts et la précision affichée est au dixième.
    bornes = [round(100 * x / (1 + Z**2 / n), 10) for x in (centre - marge, centre + marge)]
    return dict(k=k, pct=100 * p, ic95=bornes, affichage=dict(
        accord=f"{k}/{n}", pct=f"{100 * p:.1f}", ic95=[f"{x:.1f}" for x in bornes]))


def _accord(n, strict, compatible):
    if strict > compatible:
        raise ValueError("Nombre de correspondances alternatives incohérent")
    return dict(n=n, strict=_score(strict, n), compatible=_score(compatible, n))


def _historique(root):
    lignes = []
    for version in range(12, V30.version):
        source = f"results/rules_control_v{version}.json"
        if version in (20, 21) and not (root / source).exists():
            continue
        d = json.loads((root / source).read_bytes())
        a, b = d["ambigus"], d["non_ambigus"]
        n = a["n"] + b["n"]
        strict = n - len(d["desaccords"])
        # Avant v25, l'accord compatible est ventilé entre ces deux groupes.
        compatible = a["compatible"] + b["k"]
        if (n != d["n"] or strict != a["strict"] + b["k"]
                or strict != d["accord_global"]["k"]
                or ("accord_compatible" in d and compatible != d["accord_compatible"]["k"])):
            raise ValueError(f"Effectifs contradictoires dans {source}")
        lignes.append(dict(version=version, source=source, **_accord(n, strict, compatible)))
    return lignes


def _extraire(spec, resultat, correspondance):
    donnees = resultat.read_bytes()
    tirage = correspondance.read_bytes()
    d, m = json.loads(donnees), json.loads(tirage)
    actifs, empreintes, _, _ = protocole.population(spec)
    if m != protocole.selection(m["graine"], actifs, empreintes):
        raise ValueError("Impossible de reproduire le tirage")
    ecarts, alternatives = Counter(), Counter()
    groupes = {g: dict(n=n, strict=n, compatible=n) for g, n in m["composition"].items()}
    rangs = set()
    for ligne in d["desaccords"]:
        rang = ligne["rang"]
        regle = m["regles"][rang]
        ref = actifs[protocole.key(regle)][1]["read_kind"]
        choix = ligne["seconde"]
        autre = ligne["ambigu"] and ligne["alternative"] == ref
        if (rang in rangs or rang < 0 or regle["article"] != ligne["article"]
                or regle["groupe"] != ligne["groupe"] or ref != ligne["premiere"] or ref == choix
                or choix not in protocole.CODES.values() or autre != ligne["compatible"]):
            raise ValueError("Désaccord incohérent avec le tirage")
        rangs.add(rang)
        ecarts[ref, choix] += 1
        alternatives[ref, choix] += int(autre)
        groupe = groupes[regle["groupe"]]
        groupe["strict"] -= 1
        groupe["compatible"] -= int(not autre)
    for nom, g in groupes.items():
        source = d["par_groupe"][nom]
        if g != dict(n=source["n"], strict=source["k"], compatible=source["compatible"]):
            raise ValueError(f"Effectifs incohérents pour {nom}")
    if (sum(m["composition"].values()) != d["n"]
            or d["n"] - len(rangs) != d["accord_global"]["k"]
            or d["n"] - len(rangs) + sum(alternatives.values()) != d["accord_compatible"]["k"]):
        raise ValueError("Effectifs globaux incohérents")
    classes = [dict(reference=a, lecture=b, n=n, compatibles=alternatives[a, b])
               for (a, b), n in sorted(ecarts.items())]
    return dict(version=spec.version, guide=spec.guide, source_guide=spec.source,
                graine=m["graine"], articles=m["articles"],
                eligibles=m["eligibles"], groupes=groupes, classes=classes,
                ambigus={k: d["ambigus"][k] for k in ("n", "strict", "compatible")},
                empreintes={f"resultat_v{spec.version}.json": hashlib.sha256(donnees).hexdigest(),
                            f"correspondance_v{spec.version}.json": hashlib.sha256(tirage).hexdigest()})


def extraire_tirages(root):
    return [_extraire(spec, root / f"results/rules_control_v{spec.version}.json",
                      chemin(root, dossier) / "correspondance_rang_regle.json")
            for spec, dossier in TIRAGES]


def ajouter_tirage(lignes, extrait):
    totaux = Counter()
    for g in extrait["groupes"].values():
        totaux.update(g)
    a = extrait["ambigus"]
    if (sum(c["n"] for c in extrait["classes"]) != totaux["n"] - totaux["strict"]
            or sum(c["compatibles"] for c in extrait["classes"]) != totaux["compatible"] - totaux["strict"]
            or a["compatible"] - a["strict"] != totaux["compatible"] - totaux["strict"]):
        raise ValueError("Effectifs du contrôle incompatibles avec les classes d'écart")
    extrait["exclus"] = sum(l["n"] for l in lignes)
    extrait["desaccords"] = totaux["n"] - totaux["strict"]
    lignes.append(dict(version=extrait["version"], guide=extrait["guide"],
                       source=EXTRAIT, **_accord(**totaux)))
    extrait["groupes"] = {nom: _accord(**g) for nom, g in extrait["groupes"].items()}


def calculer(root: Path) -> dict:
    lignes = _historique(root)
    tirages = json.loads((root / EXTRAIT).read_bytes())
    if tirages != extraire_tirages(root):
        raise ValueError("Mesures archivées différentes de l’extrait")
    codes = None
    for extrait in tirages:
        ajouter_tirage(lignes, extrait)
        guide = chemin(root, extrait["source_guide"]).read_text(encoding="utf-8")
        ordre = re.findall(r"^Q\d+ ([A-Z]{2}) \|", guide, re.MULTILINE)
        if set(ordre) != set(protocole.CODES) or (codes is not None and ordre != codes):
            raise ValueError("Codes du guide et du protocole différents")
        codes = ordre
    recents = lignes[-len(tirages):]
    cumul = _score(sum(r["strict"]["k"] for r in recents), sum(r["n"] for r in recents))
    bas, haut = cumul["ic95"]
    cumul["affichage"]["demi_largeur"] = f"{(haut - bas) / 2:.1f}"
    taux = [r["strict"]["pct"] for r in recents]
    # Demi-largeur moyenne des IC de Wilson, arrondie après calcul.
    largeurs = [b - a for a, b in (r["strict"]["ic95"] for r in recents)]
    synthese = dict(bas=round(min(taux)), haut=round(max(taux)),
                    marge=round(sum(largeurs) / (2 * len(largeurs))), objectif=OBJECTIF_STRICT)
    if max(taux) >= OBJECTIF_STRICT:
        raise ValueError("Objectif atteint, réviser la conclusion de la note")
    for tirage in tirages:
        analyse = json.loads((root / f'results/rules_control_v{tirage["version"]}_analyse.json').read_bytes())
        causes = Counter(d["cause"] for d in analyse["desaccords"])
        if sum(causes.values()) != tirage["desaccords"] or causes != Counter(analyse["bilan"]["causes"]):
            raise ValueError("Causes incompatibles avec les désaccords")
        tirage["causes"] = analyse["bilan"]["causes"]
    absents = sorted(set(range(12, V31.version)) - {l["version"] for l in lignes})
    return dict(tirages=tirages, cumul_strict=cumul, historique=lignes, synthese=synthese,
                sans_mesure=absents, niveau=NIVEAU,
                codes={c: protocole.CODES[c] or "sans prescription" for c in codes})


if __name__ == "__main__":
    (protocole.ROOT / EXTRAIT).write_text(
        json.dumps(extraire_tirages(protocole.ROOT), ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8")
