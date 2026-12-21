"""Rejouer les décisions E1 sur les sources archivées, sans tirage.

python3 work_l4v29/appliquer.py           vérifie les sorties, sans écriture
python3 work_l4v29/appliquer.py --write   applique sur l'état initial ou final
"""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from rules_control_v28 import CODES, contexte_v28
from rules_direct import key
import revue_fond as fond
import revue_formalites as actes
import revue_listes as listes

WORK = Path("work_l4v29")
ARCHIVE = WORK / "avant"
REF = Path("data/rules_reading_direct_v29_ref.jsonl")
CODE = {v: k for k, v in CODES.items()}


def label(d):
    return CODE[d["read_kind"]] if d["carries_rule"] else "NR"


def source(path):
    backup = ROOT / ARCHIVE / path
    return (backup if backup.is_file() else ROOT / path).read_text(encoding="utf-8")


def lignes(rows):
    return "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows)


def historique(lot, avant, apres, sorties):
    """Mettre les paquets en accord avec le JSONL, en préservant les ancres."""
    f = Path(f"work_l4v9/lot{lot}_labels.txt")
    lines = source(f).splitlines(keepends=True)
    offsets = []
    stale = anchors = 0
    for i, line in enumerate(lines):
        if not line[:1].isdigit():
            continue
        head, rest = line.rstrip().rsplit(":", 1)
        n, _, anc = head.partition(" ")
        n = int(n)
        offsets.append(n)
        if "@" in anc:
            parts = anc.split(" / ")
            if len(parts) != 3:
                raise ValueError(f"ancres du lot {lot} à {n}")
            for j, text in zip((0, 5, 9), parts):
                article, words = text.split("@", 1)
                row = avant[n+j]
                if (article.strip() != row["article"] or
                        " ".join(words.split()) not in " ".join(row["quote"].split())[:len(words)+40]):
                    raise ValueError(f"ancre du lot {lot} à {n+j}")
                anchors += 1
        tokens = rest.split()
        if len(tokens) != 10:
            raise ValueError(f"paquet du lot {lot} à {n}")
        new = []
        for j, token in enumerate(tokens):
            old = re.split("[/~]", token)[0]
            stale += old != label(avant[n+j])
            t = label(apres[n+j])
            new.append(token if t == old else t)
        if tokens != new:
            lines[i] = head + ": " + " ".join(new) + "\n"
    if offsets != list(range(0, len(avant), 10)):
        raise ValueError(f"paquets manquants ou désordonnés du lot {lot}")
    sorties[f] = "".join(lines)
    return stale, anchors


def relecture(lot, avant, apres, sorties):
    """La trace v23 est cumulative depuis le lot avant relecture."""
    r = f"work_l4v23/relecture/lot{lot}_"
    path = Path(r + "types_apres.json")
    snapshot = json.loads(source(path))
    old = [label(d) for d in avant]
    types = [label(d) for d in apres]
    if old != snapshot["types"]:
        raise ValueError(f"types_apres du lot {lot}")
    snapshot.update(types=types, AS=types.count("AS"))
    sorties[path] = json.dumps(snapshot, ensure_ascii=False, indent=1)
    saisie = Path(r + "types_saisis.txt")
    if (ROOT / saisie).exists():
        lines = source(saisie).splitlines(keepends=True)
        indices = []
        for i, line in enumerate(lines):
            if line[:1].isdigit():
                num, t, *_ = line.split()
                n = int(num)
                indices.append(n)
                if old[n] != t:
                    raise ValueError(f"saisie du lot {lot} à {n}")
                if t != types[n]:
                    lines[i] = f"{n} {types[n]}  # v29, voir relabels_v29.txt ({lot}-{n})\n"
        if indices != list(range(len(types))):
            raise ValueError(f"ordre des saisies du lot {lot}")
        sorties[saisie] = "".join(lines)
    base = list(map(json.loads, (ROOT / (r + "jsonl_avant.jsonl")).read_text().splitlines()))
    if list(map(key, base)) != list(map(key, avant)):
        raise ValueError(f"ordre de la relecture du lot {lot}")
    trace = Path(r + "relecture_trace.txt")
    header = [s for s in source(trace).splitlines() if s.startswith("#")]
    diff = [(i, label(b), types[i]) for i, b in enumerate(base) if label(b) != types[i]]
    counts = Counter(f"{a}>{b}" for i, a, b in diff)
    for i, h in enumerate(header):
        if h.startswith("# AS après:") or h.startswith("# AS avant:"):
            after = h.startswith("# AS après:")
            n = types.count("AS") if after else sum(label(b) == "AS" for b in base)
            pct = f"{100 * n / len(types):.1f}".replace(".", ",")
            header[i] = f"# AS {'après' if after else 'avant'}: {n}/{len(types)} = {pct} %"
        elif h.startswith("# Changements:"):
            header[i] = f"# Changements: {len(diff)}/{len(types)}"
        elif h.startswith("# Transitions:"):
            header[i] = "# Transitions: " + ", ".join(f"{k}:{v}" for k, v in counts.most_common())
    sorties[trace] = "\n".join(header + [f"{i}\t{a}\t{b}" for i, a, b in diff]) + "\n"


def calcul():
    corpus = json.loads((ROOT / "data/corpus.json").read_bytes())
    ps = {(a["code"], a["stem"]): [p for p in a["body"].split("\n") if p.strip()]
          for a in corpus["articles"]}
    sorties, corrections, perimes, empreintes = {}, [], {}, {}
    reperes, detection = Counter(), Counter()
    seen, visited = set(), set()
    anchors = 0
    for lot in [f"{i:02}" for i in range(1, 76)] + ["B3"]:
        suffix = "blind3_ref" if lot == "B3" else "lot" + lot
        path = Path(f"data/rules_reading_direct_{suffix}.jsonl")
        brut = source(path)
        empreintes[str(path)] = hashlib.sha256(brut.encode()).hexdigest()
        avant = list(map(json.loads, brut.splitlines()))
        apres, changes = [], []
        for i, d in enumerate(avant):
            k = f"{lot}-{i}"
            p, u, start, s = ps[d["code"], d["stem"]], d["unit"], d["start"], d["quote"]
            if d["n"] != i or key(d) in seen or not p[u].startswith(s, start):
                raise ValueError(f"ordre, doublon ou citation à {k}")
            seen.add(key(d))
            visited.add(k)
            c = label(d)
            _, ch, _, _ = contexte_v28(p, u)
            b = p[u][:start]
            args = k, c, s, d["article"], ch, b, p, u, d
            texte = "\n".join([s, ch, b])
            hits = {name for name, rx in fond.MOTIFS.items() if rx.search(texte)}
            reperes.update(hits)
            detection["liste"] += listes.piste(*args)
            detection["formalites"] += bool(actes.reperer(c, s))
            decisions = [x for x in (fond.DECISIONS.get(k), listes.proposer(*args),
                                      actes.proposer(*args)) if x]
            if not decisions:
                apres.append(d)
                continue
            if len(decisions) != 1:
                raise ValueError(f"conflit à {k}")
            t, famille, motif = decisions[0]
            if (t == c or t not in CODES or (k in fond.DECISIONS and famille not in hits)
                    or (k in listes.DECISIONS and not listes.piste(*args))):
                raise ValueError(f"décision incohérente à {k}")
            revised = dict(d, carries_rule=t != "NR", read_kind=CODES[t])
            apres.append(revised)
            changes.append(revised)
            corrections.append((k, *key(d), d["article"], c, t, famille, motif))
        if lot == "B3":
            # L'ancienne mesure blind3_ref doit rester reproductible. rules_v6
            # charge cette surcharge après les sources directes, à clé égale.
            sorties[REF] = lignes(changes)
            continue
        if changes:
            sorties[path] = lignes(apres)
        stale, nb = historique(lot, avant, apres, sorties)
        if stale:
            perimes[lot] = stale
        anchors += nb
        if int(lot) >= 38:
            relecture(lot, avant, apres, sorties)
    attendus = set(fond.DECISIONS) | set(actes.DECISIONS) | set(listes.DECISIONS)
    if len(seen) != 17940 or attendus != {r[0] for r in corrections} or attendus - visited:
        raise ValueError("couverture incomplète")
    sorties[WORK / "relabels_v29.txt"] = (
        "lot-n\tcode\tstem\tunit\tstart\tarticle\tavant\tapres\tclasse\traison\n" +
        "".join("\t".join(map(str, row)) + "\n" for row in corrections))
    def stats(i):
        return dict(sorted(Counter(r[i] for r in corrections).items()))
    bilan = dict(
        base="6fce2f5", date="2026-12-14", entrees=len(seen), lots=75,
        methode="Balayages sur les citations, débuts de phrase et chapeaux. Familles non exclusives. Décisions explicites après analyse des cas et des séries. Les autres étiquettes restent inchangées.",
        reperage_par_famille=dict(sorted(reperes.items())), filtres_specifiques=detection,
        trace="work_l4v29/relabels_v29.txt", avant="work_l4v29/avant",
        ancres_article_mots=anchors, ecarts_paquets_anterieurs=perimes,
        changees=len(corrections), par_classe=stats(8), sorties=stats(6), entrees_par_code=stats(7),
        transitions=dict(sorted(Counter(r[6] + ">" + r[7] for r in corrections).items())),
        par_lot=dict(sorted(Counter(r[0].split("-")[0] for r in corrections).items())),
        empreintes_avant=empreintes)
    sorties[Path("results/rules_corrections_v29.json")] = json.dumps(bilan, ensure_ascii=False, indent=1) + "\n"
    return sorties, bilan


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    sorties, bilan = calcul()
    writes = {}
    for path, content in sorties.items():
        dest = ROOT / path
        original = path != REF and path.parts[0] in ("data", "work_l4v9", "work_l4v23")
        initial = source(path) if original else None
        current = dest.read_text() if dest.exists() else None
        if initial is not None and current not in (initial, content):
            raise ValueError(f"source modifiée hors des décisions E1 {path}")
        if initial is not None and initial != content and not (ROOT / ARCHIVE / path).exists():
            writes[ROOT / ARCHIVE / path] = initial
        if current != content:
            writes[dest] = content
    # Une source intacte sert aussi d'archive. Détecter sa modification.
    manifest = ROOT / "results/rules_corrections_v29.json"
    if manifest.exists() and json.loads(manifest.read_bytes())["empreintes_avant"] != bilan["empreintes_avant"]:
        raise ValueError("les sources avant correction ont changé")
    print(bilan["entrees"], "entrées,", bilan["changees"], "changements,", len(writes), "fichiers à écrire")
    print(bilan["par_classe"])
    if not args.write and writes:
        raise SystemExit("Sorties différentes, dont " + str(next(iter(writes))))
    for path, content in writes.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")


if __name__ == "__main__":
    main()
