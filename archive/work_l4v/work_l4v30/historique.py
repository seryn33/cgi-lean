"""Reconstitue les deux lectures archivées de v12 à v29, indépendamment du corpus.

Exécuter depuis la racine avec python3 -B -m work_l4v30.historique.
"""
from collections import Counter
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
if not __package__:
    sys.path.insert(0, str(ROOT))
from tools.rules_direct import CODES, key

RESULTS = ROOT / "results"
COURT = {v: k for k, v in CODES.items()}
# Le numéro du répertoire désigne parfois la campagne qui suit la mesure.
ARCHIVES = {
    12: "12", 13: "13", 14: "15", 15: "16", 16: "17", 17: "18", 18: "19", 19: "20",
    22: "22", 23: "23b", 24: "24", 25: "25", 26: "26", 27: "27", 28: "28", 29: "29",
}


def controle(version, dossier=None):
    """Le texte de page inclut le contexte dont disposait le lecteur."""
    archive = ROOT / f"work_l4v{dossier or ARCHIVES[version]}"
    page_dir = archive / "controle_aveugle"
    source = json.loads((RESULTS / f"rules_control_v{version}.json").read_bytes())
    regles = json.loads((archive / "correspondance_rang_regle.json").read_bytes())["regles"]
    differences = {d["rang"]: d for d in source["desaccords"]}
    reponses = []
    for ligne in (page_dir / "etiquettes_lecteur.txt").read_text(encoding="utf-8").splitlines():
        entete, _, paquet = ligne.rpartition(":")
        if int(entete.split()[0]) != len(reponses) or len(paquet.split()) != 10:
            raise ValueError(f"paquet incohérent v{version} au rang {len(reponses)}")
        reponses.extend(paquet.split())
    pages = [ligne.split("|", 2) for fichier in sorted(page_dir.glob("pages_p*.txt"))
             for ligne in fichier.read_text(encoding="utf-8").splitlines()]
    if not (len(pages) == len(reponses) == len(regles) == source["n"] == 60
            and len(differences) == len(source["desaccords"]) == 60 - source["accord_global"]["k"]
            and differences.keys() <= set(range(60))):
        raise ValueError(f"dimensions incohérentes en v{version}")

    lignes = []
    for i, (regle, page, reponse) in enumerate(zip(regles, pages, reponses)):
        rang, article, texte = page
        if not (int(rang) == regle["rang"] == i and article == regle["article"]):
            raise ValueError(f"page incohérente v{version} rang {i}")
        codes = reponse.split("~")
        if not (1 <= len(codes) <= 2 and len(codes) == len(set(codes)) and set(codes) <= CODES.keys()):
            raise ValueError(f"réponse incohérente v{version} rang {i}")
        # Pour les accords, le type initial est le choix principal du lecteur.
        # Dans les JSON anciens, null vaut NR pour une étiquette effective.
        # Le témoin ambigu distingue une alternative NR de son absence.
        lecteur, alternative = codes[0], codes[1] if len(codes) == 2 else None
        initial = lecteur
        if i in differences:
            d = differences[i]
            initial = COURT[d["premiere"]]
            if (initial == lecteur or d["article"] != article or COURT[d["seconde"]] != lecteur
                    or (COURT[d["alternative"]] if d["ambigu"] else None) != alternative):
                raise ValueError(f"discordance avec la mesure v{version} rang {i}")
        lignes.append(dict(version=version, rang=i, cle=key(regle), article=article,
                           initial=initial, lecteur=lecteur, alternative=alternative, page=texte))
    ambigus = [r for r in lignes if r["alternative"]]
    if source["ambigus"] != dict(n=len(ambigus),
                                 strict=sum(r["initial"] == r["lecteur"] for r in ambigus),
                                 compatible=sum(r["initial"] in (r["lecteur"], r["alternative"])
                                                for r in ambigus)):
        raise ValueError(f"alternatives incohérentes en v{version}")
    return lignes


def lectures():
    """Liste de 960 dicts, avec clé stable et codes courts. Aucun nouveau tirage."""
    lignes = [r for v in ARCHIVES for r in controle(v)]
    if len(set(r["cle"] for r in lignes)) != 960:
        raise ValueError("attendu 960 clés distinctes")
    return lignes


# v12 à v15 n'ont pas de verdict normalisé par rang. Relecture E1b des pages
# et des guides joints, sans appliquer rétroactivement les précisions suivantes.
# Deux justifications concurrentes pour les choix principaux sont nécessaires.
# Les motifs négatifs rendent les limites de cette appréciation vérifiables.
REVUE = {
    12: {
        0: (True, "Q10 subordonne la formalité, R4d impose la mention dans l'acte."),
        1: (True, "R2a vise la demande de l'administration, Q6 la période couverte par la demande."),
        3: (True, "R6 hérite de la subordination du chapeau, R4d exige les références dans l'acte."),
        5: (False, "R4c vise la justification, sans exigence d'accès écrite dans la cible."),
        6: (False, "Q14 ouvre une faculté de représentation, hors des seules modalités de R4d."),
        10: (False, "R5 vise la convention. La présence d'une autorité comme partie ne suffit pas à R3."),
        11: (False, "Sans chapeau, le libellé isolé n'indique aucune exonération."),
        12: (False, "La source des valeurs est imposée, aucun dépôt de bilan ne l'est."),
        14: (True, "Q12 vise la part de base retranchée, Q5 et v3 le pourcentage appliqué."),
        15: (False, "Libellé de tableau sans chapeau visible, comme au rang 11."),
        21: (True, "R5 vise la cotisation statutaire, Q14 la faculté autonome de la réduire."),
        22: (True, "Q7 peut régir la détention en entrepôt, Q14 le régime suspensif."),
        25: (True, "Q13 vise le classement cadastral, Q12 le rattachement selon un loyer moyen."),
        40: (False, "Le calcul net des emplois ne fixe aucun seuil d'accès."),
        48: (True, "Q3 vise le motif de retrait pour manquement, R3 la décision administrative."),
        49: (True, "Q3 vise la résiliation pour manquement, R3 le pouvoir du commissaire."),
        50: (False, "Le tableau de critères manque à la page. La date seule ne fixe aucun tarif."),
        51: (True, "Q3 vise le manquement, R3 la décision de résiliation."),
        52: (False, "R4c vise le devoir exprès de justifier sans formule d'accès au régime."),
        58: (True, "Q10 vise la condition interne, R6 la liste qui écarte une condition."),
    },
    13: {
        4: (False, "La rubrique seule ne permet pas de reconnaître le taux du tableau."),
        17: (True, "v3 vise le test de participation, Q12 la valeur à retenir pour ce test."),
        21: (False, "R4d précise le service de dépôt d'un acte prévu ailleurs."),
        31: (False, "Le coefficient de loyer n'est pas le taux appliqué à la base selon R10."),
        33: (True, "R11 écarte une conséquence, Q4 peut assimiler la dispense de pénalité à un allègement."),
        34: (True, "Q4 vise la fraction exonérée, R11 le calcul par rapport de surfaces."),
        41: (False, "R11 décrit un rapport dont la phrase ne fixe aucun seuil."),
        42: (True, "Q10 fixe une durée minimale, R11 écarte la dispense en deçà."),
        46: (False, "L'inscription des parts ne comporte pas la formule exigée par R7."),
        48: (False, "Le chapeau annonce des corrections au numérateur selon R9 et R11."),
        59: (False, "R6 exclut NR pour le chapeau qui annonce une liste."),
    },
    14: {
        3: (False, "Les frais du Trésor ne désignent pas la personne tenue à l'impôt selon Q8."),
        9: (False, "R4d indique le lieu de dépôt de la déclaration spéciale déjà imposée."),
        16: (False, "La page omet le contexte de la limite de surface. Aucun tarif selon R10."),
        17: (False, "Le taux déjà calculé devient applicable à une période. Aucun calcul nouveau."),
        20: (False, "R11 définit les impositions visées."),
        23: (False, "R4d fixe le destinataire des informations, sans définir un terme."),
        27: (True, "R12 vise la validité, R11 la survie des effets malgré le refus."),
        28: (False, "R11 bis donne la fraction du coût. Aucun seuil à atteindre n'est fixé."),
        29: (True, "R11 définit le taux de pauvreté, R11 bis calcule une proportion."),
        31: (False, "R9 donne le contenu de la déclaration. EF n'est pas justifié."),
        32: (True, "R11 qualifie la détention, R11 bis fixe le pourcentage retenu."),
        49: (True, "R11 vise la conséquence du remboursement, Q3 la reprise du crédit."),
    },
    15: {
        20: (True, "R4d peut régir la représentation pour l'acte prévu ailleurs, Q7 le devoir de souscrire."),
        21: (False, "L'exonération est explicite selon Q4."),
        22: (False, "Le pouvoir de l'administration relève de R3."),
        30: (True, "Q7 vise le paiement, R9 l'extension du mandat à cet acte."),
        38: (True, "R9 vise la liste de conditions, R13 la faculté dérogatoire autonome."),
        43: (False, "R4d impose le contenu du relevé."),
        46: (False, "R2c crée le devoir en même temps que son délai."),
        49: (False, "R13 ouvre un choix, le détail du calcul suit."),
        51: (False, "R11 bis fixe le seuil du prix par logement."),
        58: (False, "R13 ouvre la faculté de recourir à un mandataire."),
    },
}

# Si le guide admet un autre couple que celui en désaccord, ou un autre
# choix unique, la mention « ambigu » ne justifie pas les deux réponses.
EXCLUS = {
    (23, 46): "L'arbitrage retient EF plutôt que les deux réponses RD et AS.",
    (24, 7): "L'hésitation OB ou DL ne justifie pas RT.",
    (24, 58): "L'hésitation PR ou EF ne justifie pas EX.",
}


def admissibilite(version, lignes):
    """Renvoie {rang: (les deux codes sont défendables, motif ou renvoi)}."""
    ecarts = {r["rang"] for r in lignes if r["initial"] != r["lecteur"]}
    if version in REVUE:
        verdicts = REVUE[version].copy()
        if version == 15:
            doc = json.loads((RESULTS / "rules_control_v15_analyse.json").read_bytes())
            for rang in doc["familles"]["decalage_de_rang"]["rangs"]:
                verdicts[rang] = (False, "Décalage de rang documenté dans le lot 21.")
    else:
        doc = json.loads((RESULTS / f"rules_control_v{version}_analyse.json").read_bytes())
        verdicts = {}
        for d in doc["desaccords"]:
            rang = d["rang"]
            # v18 donne des noms longs, suivis le cas échéant de parenthèses.
            principal = d["lecteur"].split("~")[0].split()[0]
            if (rang not in ecarts or COURT.get(d["premiere"], d["premiere"]) != lignes[rang]["initial"]
                    or COURT.get(principal, principal) != lignes[rang]["lecteur"]):
                raise ValueError(f"paire différente dans l'analyse v{version} rang {rang}")
            decision = d["qui_a_raison"] if version == 17 else d["verdict"]
            if decision not in ("ambigu", "aucun", "premiere", "lecteur", "compatible"):
                raise ValueError(f"verdict non interprété v{version} rang {rang}")
            rejet = EXCLUS.get((version, rang))
            if rang in verdicts or (rejet and decision != "ambigu"):
                raise ValueError(f"arbitrage incohérent v{version} rang {rang}")
            verdicts[rang] = (decision == "ambigu" and not rejet, rejet)
    if verdicts.keys() != ecarts:
        raise ValueError(f"arbitrage incomplet v{version}")
    return verdicts


GROUPES = {
    "Champ et avantages": ["CD", "EF", "EX", "FG", "RD"],
    "Notions et calcul": ["AS", "DF", "TX"],
    "Formalités et procédures": ["DL", "OB", "PR"],
    "Sanctions": ["SA"],
    "Renvois": ["RT", "RV"],
    "Sans règle": ["NR"],
}
MACRO = {code: groupe for groupe, codes in GROUPES.items() for code in codes}
FIN = {code: code for code in CODES}


def mesure(lignes, classes):
    """Matrice carrée, codes initiaux en lignes et choix principaux en colonnes."""
    noms = list(dict.fromkeys(classes.values()))
    matrice = {a: dict.fromkeys(noms, 0) for a in noms}
    for r in lignes:
        matrice[classes[r["initial"]]][classes[r["lecteur"]]] += 1
    n = len(lignes)
    k = sum(matrice[a][a] for a in noms)
    attendu = sum(sum(matrice[a].values()) * sum(matrice[b][a] for b in noms) for a in noms)
    kappa = (k*n - attendu) / (n*n - attendu) if attendu < n*n else None
    return dict(n=n, strict=k, taux=round(k/n, 5),
                kappa_cohen=round(kappa, 5) if kappa is not None else None, matrice=matrice)


def synthese():
    lignes = lectures()
    fin, macro = mesure(lignes, FIN), mesure(lignes, MACRO)
    par_version, cas, les_deux = {}, [], set()
    for v in ARCHIVES:
        rows = [r for r in lignes if r["version"] == v]
        verdicts = admissibilite(v, rows)
        for i, (double, raison) in sorted(verdicts.items()):
            if double:
                les_deux.add((v, i))
            if raison or double:
                motif = raison or f"results/rules_control_v{v}_analyse.json, rang {i}"
                cas.append(dict(version=v, rang=i, initial=rows[i]["initial"], lecteur=rows[i]["lecteur"],
                                deux_admissibles=double, motif=motif))
        par_version[f"v{v}"] = dict(
            archive=f"work_l4v{ARCHIVES[v]}", n=len(rows), strict=len(rows)-len(verdicts),
            desaccords=len(verdicts), deux_admissibles=sum(d for d, _ in verdicts.values()),
            compatibles=sum(r["initial"] in (r["lecteur"], r["alternative"]) for r in rows),
            strict_macro=mesure(rows, MACRO)["strict"])

    ecarts = [r for r in lignes if r["initial"] != r["lecteur"]]
    paires = []
    for (a, b), n in Counter(tuple(sorted((r["initial"], r["lecteur"]))) for r in ecarts).items():
        selection = [r for r in ecarts if {r["initial"], r["lecteur"]} == {a, b}]
        paires.append(dict(a=a, b=b, n=n, a_vers_b=fin["matrice"][a][b], b_vers_a=fin["matrice"][b][a],
                           deux_admissibles=sum((r["version"], r["rang"]) in les_deux for r in selection),
                           alternative_retrouve_initial=sum(r["initial"] == r["alternative"] for r in selection)))
    paires.sort(key=lambda p: (-p["n"], p["a"], p["b"]))

    return dict(
        perimetre="16 contrôles de 60 clés distinctes. Les versions 20 et 21 n'ajoutent pas de contrôle. "
                  "Le numéro de la mesure et le répertoire d'archive peuvent différer.",
        methode="Ligne = code initial, colonne = choix principal du lecteur. Les rangs concordants "
                "reprennent le code du lecteur. Les autres reprennent le résultat brut, y compris les "
                "neuf décalages de v15 et la surreprésentation de AS en v23. Aucune correction ultérieure.",
        fin=fin, par_version=par_version, nombre_paires=len(paires), paires=paires,
        alternatives=dict(signalees=sum(bool(r["alternative"]) for r in lignes),
                          sur_desaccord=sum(bool(r["alternative"]) for r in ecarts),
                          retrouvent_initial=sum(r["alternative"] == r["initial"] for r in ecarts),
                          accord_compatible=sum(r["initial"] in (r["lecteur"], r["alternative"]) for r in lignes)),
        double_admissibilite=dict(
            desaccords=len(ecarts), n=len(les_deux), part=round(len(les_deux)/len(ecarts), 5),
            critere="Les deux choix principaux se défendent dans le guide joint au contrôle. "
                    "Une alternative, une page tronquée ou un doute sur un autre couple ne suffisent pas.",
            methode="Estimation rétrospective. Relecture E1b motivée de chaque écart v12 à v15, "
                    "puis verdict ambigu par rang dans les analyses v16 à v29, après vérification des deux codes. "
                    "En v23, le détail donne un cas ambigu contre deux au bilan. Le détail fait foi. "
                    "Les exclusions des rangs 46 en v23, 7 et 58 en v24 figurent dans les cas.",
            cas=cas),
        option_macroclasses=dict(
            groupes=GROUPES, **macro, gain=macro["strict"]-fin["strict"],
            principe="Regrouper accès au régime et champ, définition et calcul, formalités et délai. "
                     "Préserver les sanctions, les renvois et l'absence de règle.",
            limite="Regroupement proposé après examen de l'historique. Le gain résulte mécaniquement des fusions. "
                   "NR est rare. Les versions ont des guides et des plans de sélection différents. "
                   "Le résultat ne valide aucune cible future au code fin."),
    )


if __name__ == "__main__":
    (RESULTS / "confusion_v12_v29.json").write_text(
        json.dumps(synthese(), ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
