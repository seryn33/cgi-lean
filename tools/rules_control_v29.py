"""Contrôle v29 à lecteur séparé. Seul le dossier --enonce est remis au lecteur.

draw --seed N --enonce DIR --map FICHIER
measure --map FICHIER --reponses FICHIER --out FICHIER

La graine et les empreintes restent dans la correspondance privée. Le tiret
désigne la sortie standard au tirage, l'entrée standard à la mesure.
"""
import argparse
from collections import Counter
from dataclasses import dataclass
import hashlib
import json
from pathlib import Path
import random
import re
import sys

if __package__:
    from .rules_direct import CODES, key, marque
else:
    from rules_direct import CODES, key, marque

if __package__:
    from .rules_archives_l4 import chemin
else:
    from rules_archives_l4 import chemin

ROOT = Path(__file__).resolve().parents[1]
# Les numéros des répertoires ne suivent pas toujours ceux des mesures.
# v14 à v19 sont archivés sous v15 à v20. v23 se trouve sous v23b.
ARCHIVES = ("12", "13", "15", "16", "17", "18", "19", "20",
            "22", "23b", "24", "25", "26", "27", "28")
LOTS = tuple(f"{i:02}" for i in range(1, 76))
QUOTAS = {"CGI": 45, "annexes": 15}
N = sum(QUOTAS.values())
RANK = ("rom", "maj", "num", "deg", "min", "rmin", "tir")
MARK = "⟦citation⟧"


@dataclass(frozen=True)
class Controle:
    version: int
    guide: int
    archives: tuple
    surcharge: str | None = None

    @property
    def source(self):
        return f"data/rules_reading_guide_v{self.guide}.txt"

    @property
    def copie(self):
        return f"GUIDE_v{self.guide}.txt"


V29 = Controle(29, 6, ARCHIVES)

CONSIGNES = """Contrôle aveugle v{version} du CGI et des annexes I à IV
Lire {guide} en entier puis les trois pages dans l'ordre des rangs.
Chaque ligne suit le format « rang|article|contexte {MARK} texte à typer ».
Seule la citation après {MARK} reçoit une étiquette.
Les crochets donnent du contexte extrait du même article. Dans ce contexte,
le signe « │ » sépare les colonnes d'un tableau.
Les indices signés indiquent la distance en alinéas. Les mentions « avant »
et « après » appartiennent au même alinéa que la citation.
Vérifier si un chapeau régit vraiment la citation ou si celle-ci formule
une règle autonome. La proximité et la numérotation seules ne suffisent pas.
Ne consulter que les fichiers de ce dossier. Suivre FORMAT_REPONSE.txt.
"""

FORMAT = """Déposer v{version}-reponses.txt en UTF-8, sans titre ni explications.
Écrire six lignes de dix codes chacune, dans l'ordre des paquets
0, 10, 20, 30, 40 et 50, selon ce schéma

N article@mots / article@mots / article@mots: XX XX XX XX XX XX XX XX XX XX

Les trois ancres correspondent aux rangs N, N+5 et N+9.
Recopier exactement la deuxième colonne pour « article » puis, après @,
les 4 à 8 mots initiaux de la citation après {MARK}, ponctuation et
numérotation comprises. Compter les éléments séparés par des espaces.
Si la citation est plus courte, la recopier en entier.
Une ancre erronée entraîne le rejet de la réponse.
Remplacer chaque XX par un code du guide, dans l'ordre des rangs.
En cas d'ambiguïté réelle, écrire XX~YY avec le choix principal à gauche.
"""


def population(controle=V29):
    """Une entrée par clé active de lecture directe, comme dans rules_v6.py."""
    seen, records, hashes = set(), {}, {}

    def read(name):
        data = chemin(ROOT, name).read_bytes()
        hashes[name] = hashlib.sha256(data).hexdigest()
        return data

    for version in controle.archives:
        rows = json.loads(read(f"work_l4v{version}/correspondance_rang_regle.json"))["regles"]
        keys = {key(r) for r in rows}
        if len(rows) != N or len(keys) != N or keys & seen:
            raise ValueError(f"archive incomplète ou doublon en v{version}")
        seen.update(keys)

    for lot in LOTS + ("blind3_ref",):
        suffix = "lot" + lot if lot in LOTS else lot
        for line in read(f"data/rules_reading_direct_{suffix}.jsonl").splitlines():
            row = json.loads(line)
            k = key(row)
            if k in records or row["code"] not in ("cgi", "an1", "an2", "an3", "an4"):
                raise ValueError(f"clé dupliquée ou hors corpus {k}")
            records[k] = (lot, row)

    # La lecture A de blind3 ne fait pas autorité. Garder la référence
    # historique intacte et appliquer uniquement les corrections publiées.
    def apply_override(override, *, b3=False):
        updated = set()
        for line in read(override).splitlines():
            row = json.loads(line)
            k = key(row)
            lot, old = records[k]
            if ((b3 and lot != "blind3_ref") or k in updated or
                    any(row[f] != old[f] for f in ("n", "article", "quote"))):
                raise ValueError(f"surcharge invalide {k}")
            updated.add(k)
            records[k] = (lot, row)

    ref = "data/rules_reading_direct_v29_ref.jsonl"
    if controle.surcharge or (ROOT / ref).exists():
        apply_override(ref, b3=True)
    if controle.surcharge:
        # Même ordre de priorité que rules_v6.py, sans changer le lot des clés.
        apply_override(controle.surcharge)

    if not seen <= records.keys():
        raise ValueError("clés historiques absentes du corpus")
    active = {k: (lot, row) for k, (lot, row) in records.items()
              if k not in seen and row["carries_rule"]}
    if any(not r["read_kind"] or r["read_kind"] not in CODES.values() for _, r in active.values()):
        raise ValueError("type principal absent ou inconnu")
    corpus = json.loads(read("data/corpus.json"))
    guide = read(controle.source)
    return active, hashes, corpus, guide


def selection(seed, active, hashes):
    """Quotas v28 étendus à toutes les annexes. Aucune pondération par type."""
    order = list(active)
    random.Random(seed).shuffle(order)
    groups, articles, lots = Counter(), Counter(), Counter()
    chosen = []
    for k in order:
        lot, row = active[k]
        cgi = row["code"] == "cgi"
        group = "CGI" if cgi else "annexes"
        if (groups[group] == QUOTAS[group] or articles[k[:2]] >= (2 if cgi else 3)
                or (cgi and lots[lot] >= 2)):
            continue
        groups[group] += 1
        articles[k[:2]] += 1
        if cgi:
            lots[lot] += 1
        chosen.append(dict(code=row["code"], stem=row["stem"], unit=row["unit"],
                           start=row["start"], article=row["article"], groupe=group, lot=lot))
        if len(chosen) == N:
            break
    if len(chosen) != N:
        raise ValueError("population insuffisante pour les quotas")
    random.Random(seed + 1).shuffle(chosen)
    return dict(graine=seed, composition=dict(groups), articles=len(articles),
                eligibles=len(active), empreintes=hashes,
                regles=[dict(rang=i, **r) for i, r in enumerate(chosen)])


def headers(ps, u):
    """Chapeaux possibles, de l'intérieur vers l'extérieur, sans les tronquer."""
    while u:
        m = marque(ps[u])
        for j in range(u - 1, -1, -1):
            p = ps[j]
            prev = marque(p)
            if j == u - 1 and p.endswith(":"):
                break
            if m is None:
                # Liste sans marque. Ne pas franchir un paragraphe autonome.
                if p.endswith(":"):
                    break
                if prev is None and not p.endswith((";", ",")):
                    return
            elif prev is not None and RANK.index(prev) < RANK.index(m):
                if p.endswith(":"):
                    break
                return
            elif prev is None and p.endswith(":"):
                nxt = marque(ps[j + 1])
                if nxt and RANK.index(nxt) <= RANK.index(m):
                    break
        else:
            return
        yield j
        u = j


def context(ps, u):
    """Rendre visibles les antécédents, y compris les reprises et les tableaux."""
    indices = set()
    j = u
    while j:
        j -= 1
        if ps[j] == "|":
            continue
        indices.add(j)
        if not re.match(r"(?:[IVXL]+[. –-]+|\d+[°.]\s*|[a-z]\)\s*)?Il en (?:est|va) de même\b", ps[j], re.I):
            break

    if u and ps[u - 1] == "|":
        # Garder les en-têtes et la seule catégorie courante du tableau.
        category = None
        for j in range(u - 2, -1, -1):
            if category is None and re.fullmatch(r"Code \d+", ps[j], re.I):
                category = j
                indices.update((j, j + 1))
            if j == 0 or (ps[j].endswith(":") and ps[j - 1] != "|"):
                indices.update(range(j, min(category or u, j + 6)))
                break
    else:
        indices.update(headers(ps, u))
    # Un chapeau neutre se lit aussi à la lumière du début de sa liste.
    if ps[u].endswith(":"):
        indices.update(range(u + 1, min(len(ps), u + 3)))
    return [f"[alinéa {i - u:+d} : {ps[i]}]" for i in sorted(indices) if ps[i] != "|"]


def page_line(rank, row, paras):
    """Liste blanche stricte, seuls le rang, l'article et le texte sont visibles."""
    ps = paras[row["code"], row["stem"]]
    u, start, quote = row["unit"], row["start"], row["quote"]
    if not ps[u].startswith(quote, start):
        raise ValueError(f"citation non alignée au rang {rank}")
    pieces = context([p.strip() for p in ps], u)
    before, after = ps[u][:start].strip(), ps[u][start + len(quote):].strip()
    if before:
        pieces.append(f"[avant : {before}]")
    if after:
        pieces.append(f"[après : {after}]")
    # Réserver les deux barres ASCII aux champs de la page, y compris
    # lorsque le contexte contient un tableau multicolonne.
    pieces = [piece.replace("|", "│") for piece in pieces]
    text = " ".join([*pieces, MARK, quote])
    return f"{rank}|{row['article']}|" + " ".join(text.split())


def draw(seed, enonce, private, controle=V29):
    enonce = enonce.resolve()
    if private != "-":
        target = Path(private).resolve()
        if (target == enonce or enonce in target.parents or target in enonce.parents
                or target.exists()):
            raise ValueError("correspondance attendue dans un nouveau fichier hors énoncé")
    if enonce.exists() and any(enonce.iterdir()):
        raise ValueError("le dossier de l'énoncé doit être vide")

    active, hashes, corpus, guide = population(controle)
    mapping = selection(seed, active, hashes)
    paras = {(a["code"], a["stem"]): [p for p in a["body"].split("\n") if p.strip()]
             for a in corpus["articles"]}
    lines = [page_line(d["rang"], active[key(d)][1], paras) for d in mapping["regles"]]
    enonce.mkdir(parents=True, exist_ok=True)
    if private != "-":
        # Sur un volume insensible à la casse, deux graphies peuvent viser
        # le même répertoire alors qu'il n'existait pas encore à la validation.
        if any(p.exists() and p.samefile(enonce) for p in target.parents):
            raise ValueError("correspondance attendue hors énoncé")
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open("x", encoding="utf-8") as f:
            target.chmod(0o600)
            json.dump(mapping, f, ensure_ascii=False, indent=1)
            f.write("\n")
    instructions = CONSIGNES.format(version=controle.version, guide=controle.copie, MARK=MARK)
    response = FORMAT.format(version=controle.version, MARK=MARK)
    (enonce / "CONSIGNES.txt").write_text(instructions, encoding="utf-8")
    (enonce / "FORMAT_REPONSE.txt").write_text(response, encoding="utf-8")
    (enonce / controle.copie).write_bytes(guide)
    for i in range(0, N, 20):
        page = enonce / f"pages_p{i // 20:02d}.txt"
        page.write_text("\n".join(lines[i:i + 20]) + "\n", encoding="utf-8")
    if private == "-":
        print(json.dumps(mapping, ensure_ascii=False, indent=1))


def answers(path, rows):
    lines = path.read_text(encoding="utf-8").splitlines()
    if len(lines) != N // 10:
        raise ValueError("six lignes de réponses attendues")
    labels = []
    for i, line in enumerate(lines):
        start = i * 10
        head, _, tail = line.rpartition(":")
        n, _, anchors = head.strip().partition(" ")
        anchors = anchors.split(" / ")
        if n != str(start) or len(anchors) != 3 or len(tail.split()) != 10:
            raise ValueError(f"paquet invalide au rang {start}")
        for offset, anchor in zip((0, 5, 9), anchors):
            row = rows[start + offset]
            article, _, text = anchor.strip().partition("@")
            tokens = text.split()
            quote = row["quote"].split()
            if (article != row["article"] or not min(len(quote), 4) <= len(tokens) <= 8
                    or tokens != quote[:len(tokens)]):
                raise ValueError(f"ancre invalide au rang {start + offset}")
        for token in tail.split():
            codes = token.split("~")
            if (len(codes) > 2 or len(set(codes)) != len(codes)
                    or any(code not in CODES for code in codes)):
                raise ValueError(f"étiquette invalide au rang {len(labels)}")
            labels.append([CODES[c] for c in codes])
    return labels


def score(k, n):
    """IC de Wilson à 95 %, arrondi comme dans v28."""
    z = 1.96
    p = k / n
    d = 1 + z*z/n
    c = p + z*z/(2*n)
    m = z * (p*(1-p)/n + z*z/(4*n*n)) ** .5
    return dict(k=k, n=n, taux=round(p, 3), ic95=[round((c-m)/d, 3), round((c+m)/d, 3)])


def summary(rows):
    strict = sum(r["premiere"] == r["seconde"] for r in rows)
    compatible = sum(r["compatible"] for r in rows)
    return dict(accord_global=score(strict, len(rows)), accord_compatible=score(compatible, len(rows)))


def measure(private, reponses, out, controle=V29):
    mapping = json.load(sys.stdin) if private == "-" else json.loads(Path(private).read_bytes())
    active, hashes, _, _ = population(controle)
    if hashes != mapping["empreintes"]:
        raise ValueError("sources modifiées depuis le tirage")
    if mapping != selection(mapping["graine"], active, hashes):
        raise ValueError("correspondance incohérente avec la graine")
    records = [active[key(d)][1] for d in mapping["regles"]]
    labels = answers(reponses, records)
    rows = []
    for d, row, codes in zip(mapping["regles"], records, labels):
        ref = row["read_kind"]
        # NR vaut None. L'absence d'alternative ne doit jamais compter comme NR.
        rows.append(dict(rang=d["rang"], article=d["article"], groupe=d["groupe"],
                         premiere=ref, seconde=codes[0], alternative=codes[1] if len(codes) == 2 else None,
                         ambigu=len(codes) == 2, compatible=ref in codes))
    ambiguous = [r for r in rows if r["ambigu"]]
    others = [r for r in rows if not r["ambigu"]]
    result = dict(n=N, **summary(rows), methode_ic95="Wilson",
                  non_ambigus=dict(n=len(others), k=sum(r["compatible"] for r in others)),
                  ambigus=dict(n=len(ambiguous), compatible=sum(r["compatible"] for r in ambiguous),
                               strict=sum(r["premiere"] == r["seconde"] for r in ambiguous)),
                  desaccords=[r for r in rows if r["premiere"] != r["seconde"]], par_groupe={})
    for g in QUOTAS:
        group = [r for r in rows if r["groupe"] == g]
        counts = summary(group)
        result["par_groupe"][g] = dict(n=len(group), k=counts["accord_global"]["k"],
                                       compatible=counts["accord_compatible"]["k"], **counts)
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("x", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=1)
        f.write("\n")


def main(controle=V29, description=__doc__):
    parser = argparse.ArgumentParser(description=description)
    commands = parser.add_subparsers(dest="action", required=True)
    drawing = commands.add_parser("draw")
    drawing.add_argument("--seed", required=True, type=int)
    drawing.add_argument("--enonce", required=True, type=Path)
    drawing.add_argument("--map", required=True)
    measuring = commands.add_parser("measure")
    measuring.add_argument("--map", required=True)
    measuring.add_argument("--reponses", required=True, type=Path)
    measuring.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()
    try:
        if args.action == "draw":
            draw(args.seed, args.enonce, args.map, controle)
        else:
            measure(args.map, args.reponses, args.out, controle)
    except (OSError, ValueError, KeyError, TypeError, IndexError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
