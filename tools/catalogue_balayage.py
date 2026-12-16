"""Recherche transversale dans les pièces datées, avant toute correction éditoriale."""
from collections import Counter
import json
from pathlib import Path
import re


def liste(identifiants):
    ids = sorted(identifiants)
    return {"nombre": len(ids), "ids": ids}


def controles(doc):
    lignes = doc["controle_xml"]
    renvois = {r["id"]: r for r in lignes if "target_live" in r}
    lies = {k: r for k, r in renvois.items() if r.get("dila_citation_link")}
    divergences = {k for k, r in lies.items() if r["cid_cite"] != r["cid_attendu"]}
    sans_etat = {k for k, r in lies.items() if not r.get("cited_version_state")}
    return {
        "controles_xml": len(lignes),
        "par_famille": dict(sorted(Counter(r["id"].split("-")[0] for r in lignes).items())),
        "renvois": len(renvois),
        "cid_divergents": liste(divergences),
        "cid_divergents_avec_accord": liste(k for k in divergences if renvois[k]["agree"]),
        "sans_lien_selectionne": liste(renvois.keys() - lies.keys()),
        "lien_sans_etat_lu": liste(sans_etat),
        "dont_cid_concordant_sans_version_du_numero": liste(
            k for k in sans_etat - divergences if not lies[k]["target_versions"]),
    }


def occurrences(lot):
    # tools/faults.py parcourt les lignes missing dans l'ordre d'extraction.
    # Contrôler chaque paire pour distinguer aussi les citations répétées.
    defauts = [x for x in json.loads((lot / "faults.json").read_bytes()) if x["kind"] in ("REF-01", "HIE-01")]
    refs = [r for r in json.loads((lot / "refs.json").read_bytes()) if r["status"] == "missing"]
    for x, r in zip(defauts, refs, strict=True):
        if (x["code"], x["stem"], x["target_code"], x["target"], x["quote"]) != (
                r["src_code"], r["src"], r["tgt_code"], r["des"], r["words"]):
            raise ValueError(f"{x['id']} : mauvaise correspondance avec refs.json")
        yield x, r


def balayage(racine=Path(__file__).resolve().parents[1]):
    lot = Path(racine) / "results/fraicheur_20261213"

    def lire(nom):
        return json.loads((lot / nom).read_bytes())

    # L'union des confirmations reconstitue la sélection avant relecture,
    # y compris les occurrences dont la source a changé ou a disparu.
    diff = lire("../diff_fraicheur_20261213.json")["defauts"]
    catalogue = {x["id"]: x for x in diff if any(
        (x[cle] or "").startswith("confirme") for cle in ("verdict_avant", "verdict_apres"))}
    renvois = {k for k, x in catalogue.items() if x["type"] in ("HIE-01", "REF-01")}
    initial, final = lire("controles_initial.json"), lire("controles_final.json")
    controles_avant, controles_apres = controles(initial), controles(final)
    ids_avant, ids_apres = ({r["id"] for r in d["controle_xml"] if "target_live" in r}
                            for d in (initial, final))
    if renvois - (ids_avant | ids_apres):
        raise ValueError("Renvoi du catalogue absent des deux séries de contrôles")

    registre, modes = {}, {}
    for x, r in occurrences(lot):
        registre[x["id"]], modes[x["id"]] = x, r["how"]
    if not ids_apres <= registre.keys():
        raise ValueError("Contrôle sans occurrence dans le registre final")

    def selection(test):
        return {k for k in ids_apres if test(registre[k], modes[k])}

    implicites = selection(lambda x, mode: mode == "implicite")
    notes = selection(lambda x, mode: x["in_editor_note"] or mode == "note")
    actes = selection(lambda x, mode: re.search(r"\b(?:arrêtés?|décrets?)\b", x["context"], re.I))
    taux = selection(lambda x, mode: x["quote"].endswith(x["target"]) and re.search(
        re.escape(x["quote"]) + r"\s*%", x["context"]))
    return {
        "methode": (
            "La sélection d’origine réunit les confirmations des deux dates. Les contrôles XML "
            "de renvois sont distingués des contrôles de caractères et d’échéances. Les listes "
            "de décembre croisent le mode de résolution de refs.json avec le contexte et le motif "
            "de faults.json. Elles peuvent se recouper. Une mention voisine ne suffit pas à "
            "attribuer le renvoi. Un lien non sélectionné peut exister sans numéro structuré."),
        "catalogue_initial": {
            "fiches": len(catalogue), "renvois": len(renvois),
            "hors_REF_HIE": liste(catalogue.keys() - renvois),
            "renvois_uniquement_en_novembre": liste(renvois - ids_apres),
            "renvois_controles_hors_catalogue": liste((ids_avant | ids_apres) - renvois),
        },
        initial["etat"][:10]: controles_avant,
        final["etat"][:10]: controles_apres,
        "relecture_textuelle": {
            "REF-01-0128": (
                "Le contrôle du 8 novembre vise le CGI. Celui du 13 décembre ne sélectionne aucun "
                "lien pour le 614. Comparer le IX de 286 I avec le XI de 286 J (HIE-01-0012), "
                "qui précise « article 614 dudit code ». Le registre retient le CGI dans son motif."),
            "REF-01-0133": (
                "La note désigne « Annexe IV, art. 121 quinquies DB bis ». Les deux arrêtés "
                "sont mentionnés ensuite, pour leurs propres annexes. Le CID concorde."),
            "REF-01-0064": (
                "Dans le contexte de 199 undecies B, « 66 % de la réduction d'impôt » est un taux. "
                "La citation a été coupée avant le signe %. Le texte renvoie à 217 undecies."),
            "REF-01-0127": (
                "La CITATION sans numéro structuré porte le libellé « CGIAN2 281 ». "
                "L'annexe II est ainsi corroborée malgré l'absence de lien sélectionné."),
            "REF-01-0148": (
                "La source porte « 334 G quater ». Le registre signale la proximité de 344 G quater. "
                "Aucun autre code ne ressort du contexte."),
            "REF-01-0165": (
                "La mention du responsable du traitement à « l'article 2 » ne nomme aucun texte. "
                "Le lien de création par l'arrêté du 23 août 2021 ne désigne pas le parent de ce "
                "renvoi. L'attribution reste à vérifier."),
            "LOG-01-0002": (
                "La note de l'article 73 contient une plage. Le lien du 164 L désigne bien "
                "l'annexe IV. La borne finale 164 A ne bénéficie pas de ce lien."),
            "notes_XML": {
                "precision": (
                    "Aux deux dates, le bloc NOTA qualifie de « sans objet » les mots du renvoi "
                    "ou l'article source entier. Ce point limite la portée du constat textuel."),
                "mots_du_renvoi": ["REF-01-0125", "HIE-01-0097", "HIE-01-0098"],
                "article_source": ["REF-01-0200", "REF-01-0201", "REF-01-0202", "REF-01-0207"],
            },
        },
        "examen_decembre": {
            "candidats_REF_HIE": len(registre),
            "modes_des_renvois_controles": dict(sorted(Counter(modes[k] for k in ids_apres).items())),
            "implicites": liste(implicites),
            "dont_source_annexe": liste(k for k in implicites if registre[k]["code"].startswith("an")),
            "motif_CGI_implicite": liste(selection(
                lambda x, mode: "dans CGI (code visé implicitement)" in x["verdict_reason"])),
            "reprises_meme_ou_precite": liste(selection(
                lambda x, mode: mode in ("meme", "meme_article", "precite"))),
            "notes": liste(notes),
            "contexte_arrete_ou_decret": liste(actes),
            "dont_notes": liste(notes & actes),
            "fin_de_citation_suivie_du_signe_pourcent": liste(taux),
            "hors_controle_xml_motif_code_implicite": liste(
                k for k in registre.keys() - ids_apres if "code implicite" in registre[k]["verdict_reason"]),
        },
    }


if __name__ == "__main__":
    print(json.dumps(balayage(), indent=2, ensure_ascii=False))
