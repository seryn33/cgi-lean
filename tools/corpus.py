"""L0/L1 : ingestion du corpus france-law (commit épinglé) pour les 7 codes du périmètre."""
import hashlib, json, re, subprocess, unicodedata, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[1]
FL = ROOT / "sources" / "france-law"
CODES = [  # (id Lean, dossier france-law, libellé)
 ("cgi",  "code-general-des-impots-cgi", "Code général des impôts"),
 ("an1",  "code-general-des-impots-annexe-i-cgiani", "CGI, annexe I"),
 ("an2",  "code-general-des-impots-annexe-ii-cgianii", "CGI, annexe II"),
 ("an3",  "code-general-des-impots-annexe-iii-cgianiii", "CGI, annexe III"),
 ("an4",  "code-general-des-impots-annexe-iv-cgianiv", "CGI, annexe IV"),
 ("lpf",  "livre-des-procedures-fiscales", "Livre des procédures fiscales"),
 ("cibs", "code-des-impositions-sur-les-biens-et-services", "Code des impositions sur les biens et services"),
]
LATIN = r"(?:bis|ter|quater|quinquies|sexies|septies|octies|nonies|[a-z]*(?:decies|vicies|tricies|quadragies))"
STEM_RE = re.compile(r"^[LRDA]?\*?\d+(?:-(?:\d+|0+|[A-Za-z]{1,4}\d*|" + LATIN + r"))*$")
REPEALED_RE = re.compile(r"^\(?\s*(abrogé|abrogée|abrogés|disposition devenue sans objet|transféré[^)]*)\s*\.?\s*\)?\s*\.?$", re.I)

def nfc(s): return unicodedata.normalize("NFC", s)
def key_of(stem: str) -> int: return int.from_bytes(stem.encode("utf-8"), "big")

def fl_commit():
    return subprocess.check_output(["git", "-C", str(FL), "rev-parse", "HEAD"], text=True).strip()

def load():
    arts = []
    for cid, folder, label in CODES:
        for p in sorted((FL / "codes" / folder).glob("*.md")):
            stem = p.stem
            if stem == "index": continue
            raw = p.read_bytes(); txt = nfc(raw.decode("utf-8"))
            lines = txt.split("\n")
            title = lines[0][len("# Article "):].strip() if lines[0].startswith("# Article ") else None
            body = "\n".join(lines[1:]).strip()
            nota = ""
            m = re.search(r"\n\s*NOTA\s*:?\s*\n", "\n" + body)
            if m:
                i = m.start(); nota = ("\n" + body)[i:].strip(); body = ("\n" + body)[:i].strip()
            status = "repealedMention" if REPEALED_RE.match(body) or body == "" else "inForce"
            arts.append(dict(code=cid, stem=stem, title=title, path=f"codes/{folder}/{p.name}",
                             sha256=hashlib.sha256(raw).hexdigest(), status=status, body=body, nota=nota,
                             key=key_of(stem), stem_ok=bool(STEM_RE.match(stem))))
    return arts

if __name__ == "__main__":
    arts = load()
    out = dict(france_law_commit=fl_commit(), codes=[c[0] for c in CODES], articles=arts)
    (ROOT / "data" / "corpus.json").write_text(json.dumps(out, ensure_ascii=False))
    bad = [a["path"] for a in arts if not a["stem_ok"]]
    print(len(arts), "articles ;", sum(a["status"] != "inForce" for a in arts), "mentions résiduelles ;", len(bad), "désignations hors grammaire", bad[:10])
