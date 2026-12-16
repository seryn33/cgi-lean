"""Preuves individuelles sur les index aux deux dates de constat."""
import json
import re
from corpus import ROOT, key_of
from refs import norm

FICHIER = "CgiLean/Catalogue.lean"
ESPACE = "CgiLean.Catalogue"


# Relectures complémentaires du catalogue, distinctes du registre historique.
CIBLE_1609 = dict(id="LEGIARTI000006312331", article="1609 bis", etat="ABROGE",
                  debut="2000-03-31", fin="2011-01-01")
ANNEE_2010 = ("2010-01-01", "2010-12-31")
CIBLE_1594 = dict(id="LEGIARTI000030783679", article="1594 I bis", etat="VIGUEUR",
                  debut="2015-06-06", fin="2999-01-01")


def nom(ident):
    return ESPACE + "." + ident.lower().replace("-", "_")


def index(dossier, code):
    """Lire les clés et alias des deux arbres générés par gen_lean."""
    chemin = dossier / "CgiLean/S" / code.capitalize() / "Index.lean"
    texte = chemin.read_text(encoding="utf-8")
    arbres = re.findall(r"^def (?:index|aliases) : Tree :=\n  (.+)$", texte, re.M)
    principal, alias = [set(map(int, re.findall(r"\b\d+\b", a))) for a in arbres]
    if f"index.size = {len(principal)} " not in texte or not principal <= alias:
        raise ValueError(f"Index Lean illisible dans {chemin}")
    return principal, alias


def alias_des(cles):
    def sans_tirets(k):
        return int.from_bytes(k.to_bytes((k.bit_length() + 7) // 8, "big").replace(b"-", b""), "big")
    return cles | {sans_tirets(k) for k in cles}


def index_dates(lot, bilan, codes):
    """Réutiliser les arbres du build, sans recopier les milliers de clés communes."""
    bases, finaux, initiaux = {}, {}, {}
    for c in codes:
        bases[c] = index(ROOT, c)
        finaux[c] = index(lot / "lean", c)
        cles, alias = finaux[c]
        if alias_des(cles) != alias:
            raise ValueError(f"Alias datés inattendus pour {c}")
        avant = cles.copy()
        for v in bilan["changements"]:
            if v["code"] == c:
                k = key_of(v["article"])
                if v["apres"]:
                    avant.remove(k)
                if v["avant"]:
                    avant.add(k)
        initiaux[c] = (avant, alias_des(avant))

    # Les différences sont appliquées à l'arbre interrogé, y compris pour les alias.
    lignes = []
    for numero, (fonction, arbre) in enumerate((("present", "idx"), ("aliasPresent", "ali"))):
        lignes.append(f"def {fonction} (jour : Nat) (c : Code) (k : Nat) : Bool :=")
        lignes.append(f"  let origine := (R.{arbre} c).mem k")
        lignes.append("  match jour, c with")
        for etat, cible in (("initial", initiaux), ("final", finaux)):
            date = entier(bilan[etat]["fraicheur"][:10])
            for code in codes:
                a, b = bases[code][numero], cible[code][numero]
                if a != b:
                    lignes.append(f"  | {date}, .{code} => actualiser origine k {sorted(b-a)} {sorted(a-b)}")
        lignes.append("  | _, _ => origine\n")
    return "\n".join(lignes)


def entier(jour):
    return int(jour.replace("-", ""))


def designation(s):
    # La clé du noyau encode les octets UTF-8. Sur ce lot, chaque caractère tient sur un octet.
    if not s.isascii():
        raise ValueError(f"Désignation non ASCII : {s}")
    return json.dumps(norm(s))


def enonce(r):
    date = entier(r["date_constat"])
    debut = entier(r["debut_source"])
    fin = entier(r["fin_source"] or "2999-01-01")
    article = designation(r["article_source"])
    source = f"source {date} {debut} {fin} .{r['code']} {article}"
    commentaire = ""
    if r["id"] in ("REF-01-0024", "REF-01-0059"):
        commentaire = f"-- Intervalle cible fourni pour {r['cible']} | {r['version_cible']}\n"
        if r["id"] == "REF-01-0024":
            cible, jours = CIBLE_1609, ANNEE_2010
        else:
            cible, jours = CIBLE_1594, (r["debut_source"], r["date_constat"])
        a, b = entier(cible["debut"]), entier(cible["fin"])
        propriete = " && ".join(f"Nat.ble {a} {j} && Nat.blt {j} {b}" for j in map(entier, jours))
    elif r["statut"] == "ecarte":
        # Ni l’arrêté hors corpus, ni un taux ne justifient un test d’absence.
        return (f"-- {r['id']} | {r['version_source']} | {r['extrait']}\n"
                f"theorem {r['theoreme'].split('.')[-1]} :\n"
                f"    {source} = true := by decide +kernel\n")
    elif r["classe"] in ("HIE", "REF"):
        propriete = f"absent {date} .{r['code_cible']} {designation(r['cible'])}"
    elif r["classe"] == "TMP":
        propriete = f"Nat.blt {entier(r['cible'])} {date}"
    else:
        numero, a, b = re.fullmatch(r"(\d+) ([A-Z]) à \1 ([A-Z])", r["cible"]).groups()
        propriete = (f"Nat.blt '{b}'.toNat '{a}'.toNat && "
                     f"present {date} .{r['code']} (cle \"{numero}-{a}\") && "
                     f"absent {date} .{r['code']} \"{numero}-{b}\"")
    return (f"{commentaire}-- {r['id']} | {r['version_source']} | {r['extrait']}\n"
            f"theorem {r['theoreme'].split('.')[-1]} :\n"
            f"    ({source} &&\n     {propriete}) = true := by decide +kernel\n")


def generer(lot, bilan, lignes):
    codes = sorted({r["code"] for r in lignes} | {r["code_cible"] for r in lignes if r["code_cible"] and r["statut"] != "ecarte"})
    entete = f"""-- Généré par tools/catalogue.py, état LEGI du {bilan['fraicheur']}
import CgiLean.R.Idx

namespace {ESPACE}

/-- Clé des désignations ASCII normalisées. -/
def cle (s : String) : Nat := s.toList.foldl (fun k c => k * 256 + c.toNat) 0

/-- Écarts entre les clés du dépôt et celles des index LEGI datés. -/
def actualiser (origine : Bool) (k : Nat) (ajouts retraits : List Nat) : Bool :=
  ajouts.contains k || (origine && !retraits.contains k)

{index_dates(lot, bilan, codes)}
/-- Date AAAAMMJJ dans l'intervalle de la version et article présent à l'index. -/
def source (jour debut fin : Nat) (c : Code) (article : String) : Bool :=
  Nat.ble debut jour && Nat.blt jour fin && present jour c (cle article)

/-- La désignation est absente des alias du code cible, même après retrait des tirets. -/
def absent (jour : Nat) (c : Code) (article : String) : Bool :=
  let existe := aliasPresent jour c
  !(existe (cle article) || existe (cle (String.ofList (article.toList.filter (· != '-')))))

"""
    return entete + "\n".join(map(enonce, lignes)) + f"\nend {ESPACE}\n"
