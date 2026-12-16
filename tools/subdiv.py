"""L1 : découpage des articles en subdivisions (I, A, 1, 1°, a) avec statut."""
import json, re, pathlib, sys, collections
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from corpus import ROOT, LATIN
SUF = rf"(?:\s(?:{LATIN}|[A-Z]{{1,2}})(?![A-Za-zÀ-ÿ'’]))?"
ROMAN = "XX|XIX|XVIII|XVII|XVI|XV|XIV|XIII|XII|XI|X|IX|VIII|VII|VI|V|IV|III|II|I"
DASH = r"[\-–―—]"
PATTERNS = [  # (niveau, regex)
 (1, re.compile(rf"^(?P<l>(?:{ROMAN}){SUF})\s*(?:\.\s*{DASH}?|{DASH})\s*")),
 (2, re.compile(rf"^(?P<l>[A-Z]{SUF})\s*(?:\.\s*{DASH}|\.(?=\s*[A-Z0-9«\"])|{DASH})\s*")),
 (4, re.compile(rf"^(?P<l>\d+°{SUF})\s*(?:{DASH}\s*)?")),
 (3, re.compile(rf"^(?P<l>\d+{SUF})\s*\.(?:(?!\d)|(?=\d+°))\s*(?:{DASH}\s*)?")),
 (5, re.compile(rf"^(?P<l>[a-z]{SUF})\s*[\.)]\s*(?:{DASH}\s*)?")),
]
REPEALED = re.compile(r"^\(?\s*(?:abrogée?s?|supprimée?s?|périmée?s?|disposition(?:s)? devenue(?:s)? sans objet|devenue? sans objet|transférée?s?[^.]*)\s*\)?\s*\.?\s*(?:\(?\d\)?)?\s*;?\s*\.?$", re.I)
def roman_val(s):
    v = dict(I=1, V=5, X=10); t = 0
    for i, ch in enumerate(s):
        x = v[ch]; t += -x if i + 1 < len(s) and v[s[i+1]] > x else x
    return t
def parse(body):
    subs = []; stack = []  # (niveau, label)
    for pi, para in enumerate([p for p in body.split("\n") if p.strip()]):
        rest = para.strip(); got = []
        while True:
            hit = None
            for lvl, rx in PATTERNS:
                m = rx.match(rest)
                if not m: continue
                lab = m.group("l")
                if lvl == 1:  # I, V, X peuvent être des lettres capitales
                    base = lab.split()[0]
                    prev_cap = [l for (lv, l) in stack if lv == 2]
                    if len(base) == 1 and stack and stack[-1][0] >= 2 and any(l.split()[0] in ("H", "U", "W") for l in prev_cap):
                        continue
                if lvl == 2 and lab.split()[0] in ROMAN.split("|"):
                    continue
                hit = (lvl, lab, m.end()); break
            if not hit or len(got) >= 4: break
            lvl, lab, e = hit
            got.append((lvl, lab)); rest = rest[e:]
            if not rest: break
        if got:
            for lvl, lab in got:
                while stack and stack[-1][0] >= lvl: stack.pop()
                stack.append((lvl, lab))
            subs.append(dict(path=[l for _, l in stack], levels=[v for v, _ in stack], para=pi,
                             repealed=bool(REPEALED.match(rest.strip())), text=rest[:200]))
    return subs
if __name__ == "__main__":
    D = json.load(open(ROOT / "data/corpus.json"))
    out = {}; dup = 0; tot = 0
    for a in D["articles"]:
        s = parse(a["body"]); tot += len(s)
        out[f"{a['code']}:{a['stem']}"] = s
    (ROOT / "data/subdivs.json").write_text(json.dumps(out, ensure_ascii=False))
    print(tot, "subdivisions ;", sum(1 for v in out.values() for x in v if x["repealed"]), "subdivisions abrogées ou sans objet ;",
          sum(1 for v in out.values() if v), "articles subdivisés")
