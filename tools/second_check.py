"""ENF-13 (partie automatique) : seconde vérification indépendante des défauts confirmés, par une autre méthode et un autre code.
Méthode : graphe des liens CITATION établi par la DILA dans LEGI (et non notre extraction de renvois) + état lu directement dans le XML
de la version citée (et non data/legi_articles.json). N'utilise ni les verdicts ni les motifs de la première passe : seulement l'article
source, le numéro cible et le type de défaut. Écrit data/second_check.jsonl.
Pour REF-01 et HIE-01, agree conserve la mesure historique de vigueur dans les sept textes indexés.
main renvoie les divergences de texte parent et les signale en JSON sur stderr, même si la version
citée est absente de l'index. Chaque divergence exige une relecture."""
import json, pathlib, re, sys, collections, os
from concurrent.futures import ProcessPoolExecutor
import xml.etree.ElementTree as ET
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from corpus import ROOT
from legi_base import parse_legi_base

CID = dict(cgi="LEGITEXT000006069577", an1="LEGITEXT000006069568", an2="LEGITEXT000006069569", an3="LEGITEXT000006069574", an4="LEGITEXT000006069576", lpf="LEGITEXT000006069583", cibs="LEGITEXT000044595989")

def nn(s): return re.sub(r"[\s\.\*\-]", "", (s or "").replace("İ", "I")).lower()


def article_files(base):
    """Équivalent des sept glob **/CID/article/**/LEGIARTI*.xml en un parcours."""
    groups = {cid: [] for cid in CID.values()}

    def visit(path, active=(), pending=None):
        # Un groupe par racine CID, enregistré avant d'explorer les descendants.
        # Un article imbriqué peut relever de plusieurs racines du motif **.
        children = []
        try:
            with os.scandir(path) as entries:
                for entry in entries:
                    name = entry.name
                    if name.startswith("."):
                        continue
                    if name.startswith("LEGIARTI") and name.endswith(".xml"):
                        for group in active:
                            group[name[:-4]] = entry.path
                    try:
                        if not entry.is_dir():  # suit les liens comme glob
                            continue
                    except OSError:
                        continue
                    group = None
                    if name in groups:
                        group = {}
                        groups[name].append(group)
                    targets = active
                    if pending is not None and name == "article":
                        targets = active + (pending,)
                    children.append((entry.path, targets, group))
        except OSError:
            pass  # glob ignore aussi les répertoires inaccessibles
        for child in children:
            visit(*child)

    visit(base)
    # En cas d'identifiant dupliqué, le dernier chemin dans l'ordre des CID gagne.
    byid = {}
    for roots in groups.values():
        for group in roots:
            byid.update(group)
    return byid


def meta(p):
    r = ET.fromstring(p) if isinstance(p, bytes) else ET.parse(p).getroot()
    return r, (r.findtext(".//META_ARTICLE/NUM") or ""), (r.findtext(".//META_ARTICLE/ETAT") or ""), (r.findtext(".//META_ARTICLE/DATE_DEBUT") or "")


def read_version(path):
    root, num, state, date = meta(path)
    return nn(num), date, state, root.findtext(".//META_ARTICLE/DATE_FIN")


def version_index(byid, faults, base, xml=None):
    # Seuls les codes interrogés sont décodés. Les autres restent accessibles
    # dans byid pour les liens CITATION vers une version précise.
    needed = {f["code"] for f in faults if f["kind"] in ("REF-01", "HIE-01", "TXT-02", "TMP-01")}
    needed.update(f["target_code"] for f in faults if f["kind"] in ("REF-01", "HIE-01"))
    codes = {cid: code for code, cid in CID.items()}
    files = []
    for ident, path in byid.items():
        # Un parent du répertoire configuré peut aussi commencer par LEGITEXT.
        parts = pathlib.Path(path).relative_to(base).parts
        cid = next(x for x in parts if x in codes)
        code = codes[cid]
        if code in needed:
            files.append((code, ident, path))

    index = collections.defaultdict(list)
    paths = (xml[path] if xml is not None else path for _, _, path in files)
    with ProcessPoolExecutor(max_workers=min(8, os.cpu_count() or 1)) as pool:
        versions = pool.map(read_version, paths, chunksize=128)
        for (code, ident, _), (num, date, state, fin) in zip(files, versions):
            index[code, num].append((date, state, ident, fin))
    for rows in index.values():
        rows.sort()
    return index


def divergences(liens, attendu, byid, ident, source_id, date):
    # Les liens DILA portent sur l'article entier. Un homonyme dans le texte
    # attendu ne doit pas masquer un autre parent parmi les liens du même numéro.
    for rang, lien in enumerate(liens):
        parent = lien.get("cidtexte")
        if parent and parent != attendu:
            yield dict(id=ident, statut="à relire", date=date, source_id=source_id,
                       cid_attendu=attendu, cid_cite=parent, dila_citation_link=lien.get("id"),
                       version_dans_index=lien.get("id") in byid, lien_retenu=rang == 0)


def main(base, *, xml=None, date=None, root=None):
    root = root or ROOT
    with open(root/"data/faults_verdicts.json") as fh:
        F = [dict(id=f["id"], kind=f["kind"], code=f["code"], article=f["article"], target=f.get("target"), target_code=f.get("target_code"), quote=f.get("quote"))
             for f in json.load(fh) if f["screen"] == "confirme_officiel"]

    if xml is None:
        byid = article_files(base)
    else:
        byid = {pathlib.Path(p).stem: p for p in sorted(xml)
                if any(f"/{cid}/article/" in "/" + p for cid in CID.values())}
    index = version_index(byid, F, base, xml)
    if xml is not None:
        byid = {i: xml[p] for i, p in byid.items()}
    def versions(code, num):
        return index.get((code, nn(num)), ())

    LIVE = {"VIGUEUR", "ABROGE_DIFF"}
    def active(v, source=False):
        if date:
            if not v[0] <= date < v[3]:
                return False
            if v[1] in {"MODIFIE", "ABROGE"}:
                return v[3] < "2999-01-01"
            return v[1] in LIVE | {"VIGUEUR_DIFF"}
        return v[1] in LIVE or (v[1] == "VIGUEUR_DIFF" and (source or v[0] <= "2026-11-08"))

    out = []
    a_relire = []
    for f in F:
        res = dict(id=f["id"], method="CITATION DILA + XML brut")
        if f["kind"] in ("REF-01", "HIE-01"):
            vs = versions(f["target_code"], f["target"])
            live = [v for v in vs if active(v)]
            res["target_versions"] = len(vs); res["target_live"] = bool(live)
            src = [v for v in versions(f["code"], f["article"]) if active(v, source=True)]
            if date:
                if not src:
                    raise ValueError(f"Source XML introuvable pour {f['id']}")
                res["source_id"] = src[-1][2]
            cited = None
            if src:
                r, *_ = meta(byid[src[-1][2]])
                liens = [l for l in r.findall(".//LIENS/LIEN") if l.get("typelien") == "CITATION"
                         and l.get("sens") == "source" and nn(l.get("num")) == nn(f["target"])]
                if liens:
                    attendu = CID[f["target_code"]]
                    if date:
                        liens.sort(key=lambda l: l.get("cidtexte") != attendu)
                        res["cid_cite"] = liens[0].get("cidtexte")
                        res["cid_attendu"] = attendu
                    cited = liens[0].get("id")
                    a_relire.extend(divergences(liens, attendu, byid, f["id"], src[-1][2], date))
            res["dila_citation_link"] = cited
            citation_active = False
            if cited and cited in byid:
                cible, _, e, deb = meta(byid[cited])
                res["cited_version_state"] = e
                fin = cible.findtext(".//META_ARTICLE/DATE_FIN")
                citation_active = active((deb, e, cited, fin)) if date else e == "VIGUEUR"
            # Conserver la mesure de vigueur des rejeux datés, même pour les
            # cibles à relire. Un refus ici deviendrait un rejet de fond.
            res["agree"] = not live and not citation_active
        elif f["kind"] == "TXT-02":
            src = [v for v in versions(f["code"], f["article"]) if active(v, source=True)]
            r, *_ = meta(byid[src[-1][2]]); t = "".join(r.find(".//BLOC_TEXTUEL/CONTENU").itertext())
            res["agree"] = "İ" in t
        elif f["kind"] == "TMP-01":
            src = [v for v in versions(f["code"], f["article"]) if (active(v) if date else v[1] in LIVE)]
            r, *_ = meta(byid[src[-1][2]]); t = "".join(r.find(".//BLOC_TEXTUEL/CONTENU").itertext())
            res["agree"] = bool(re.search(r"jusqu'au 31 décembre 202[0-4]", t))
        out.append(res)
    with open(root/"data/second_check.jsonl", "w") as fh:
        for r in out: fh.write(json.dumps(r, ensure_ascii=False) + "\n")
    c = collections.Counter(r["agree"] for r in out)
    link = collections.Counter((r.get("dila_citation_link") is not None, r.get("cited_version_state")) for r in out if "target_live" in r)
    print("accords", c, "liens DILA", link)
    for alerte in a_relire:
        print(json.dumps(alerte, ensure_ascii=False), file=sys.stderr)
    return a_relire


if __name__ == "__main__":
    main(parse_legi_base())
