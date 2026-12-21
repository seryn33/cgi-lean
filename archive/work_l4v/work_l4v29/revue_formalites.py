"""Révision E1a des formalités et renvois sur les lectures antérieures au 14/12/2026.

Les motifs, insensibles à la casse, délimitent des familles de candidats, avec
recoupements possibles. Ils ne posent aucune étiquette. Les vérifications portent
sur le verbe principal, son agent, la règle reprise et la fonction du chapeau.
Les décisions explicites ci-dessous comprennent les séries de même rédaction.
La clé est le couple lot et indice JSONL, B3 désignant la référence blind3.
Les absences de changement ne valent pas certification de la lecture antérieure.

Pour reproduire le repérage, appeler reperer(code, citation) sur toutes les
lectures d'avant correction, y compris B3. L'application contrôle de plus la
clé, l'ancien code et l'appartenance de la citation à la famille examinée.
"""
import re


def _filtre(codes, *motifs):
    return frozenset(codes.split()), re.compile("|".join(motifs), re.I)


FILTRES = {
    "recouvrement": _filtre(
        "PR EF OB AS SA DF",
        r"recouvr|réclamation|contentieux|mêmes (?:garanties|sanctions)",
        r"comme en matière|selon les procédures|(?:contrôl[ée]|établi).{0,180}(?:selon les|comme |"
        r"dans les conditions)",
    ),
    "application": _filtre(
        "EF OB TX CD PR EX AS DF",
        r"(?:s['’]applique|est (?:également )?applicable|sont (?:également )?applicables|emporte les "
        r"conséquences fiscales)",
    ),
    "renvoi": _filtre(
        "RT RV",
        r".",
    ),
    "norme": _filtre(
        "PR TX EF CD OB DF EX RT",
        r"(?:arrêté|décret|ministre|délibération|collectivité|préfet|autorité|conseil|commission|"
        r"assemblée|organes?|communes?)\b.{0,140}\b(?:fix|précis|défini|détermin|établi|arrêt)",
        r"(?:fix|précis|défini|détermin|établi|arrêt|complét)\w*.{0,165}\bpar (?:un |le |une |la |"
        r"les |l['’])?(?:décret|arrêté|ministre|délibération|conseil|organe|commission|commune|"
        r"autorité)",
        r"\b(?:fixent|votent|voté par|peu(?:t|vent) (?:arrêter|fixer))\b",
        r"arrêter (?:un |des )produit",
    ),
    "conformite": _filtre(
        "PR OB EF DF CD",
        r"(?:se conform|conformes? (?:aux?|à)|respect(?:er|ent|e) les (?:normes|prescriptions|"
        r"dispositions)|doit être respectée|tenus? au respect)",
    ),
    "commission": _filtre(
        "OB EF DF",
        r"commission|comité|présidé|secrétariat|préfet",
        r"magistrat|bureau de garantie|délibér|collège",
        r"membres titulaires|quorum|voix prépondérante",
        r"représentants|président|tribunal|agent du ministère",
    ),
    "administration": _filtre(
        "OB EF EX",
        r"administration|direction|commissions?|service",
        r"directeur|comptable|ministres?|autorité|président",
        r"agent|préfet|maire|bureau|rehaussement|licence",
    ),
    "support": _filtre(
        "OB EF",
        r"(?:exemplaires?|par voie électronique|par lettre recommandée|selon (?:le modèle|des "
        r"modalités|les modalités)|auprès du service|au service des impôts|sur (?:papier|un "
        r"(?:imprimé|formulaire|document))|conformément (?:au|à un) modèle|en la forme|sous forme|"
        r"par voie (?:dématérialisée|postale)|sous pli|support informatique|au lieu fixé|libellée? "
        r"en euros|pour obtenir l['’]attestation)",
    ),
    "piece": _filtre(
        "PR EF DF",
        r"\b(?:comport\w+|contenir|contien\w+|renseignements|accompagn[ée]\w*|annexée?|joint\w*|"
        r"mentionn(?:e|ent|er)|renseign\w+|mentions|justificati\w+|indiquer|indique|préciser|précise|"
        r"produire|fournir|énumèr\w+)\b",
    ),
    "registre": _filtre(
        "PR EF",
        r"\b(?:registre|comptabilité|comptables|conserv(?:ation|és?|ées?|er)|lieu de détention|lieu "
        r"où|tenir à la disposition|tiennent à|tenu\w* à la disposition|tenu\w* par|tenu\w* dans|"
        r"tenu\w* sur)",
    ),
    "devoir": _filtre(
        "PR EF DF",
        r"\b(?:doit|doivent|est tenu|sont tenu|communique|adresse(?:nt)?|présente|tenue?|obligation|"
        r"versement obligatoire)",
        r"déclare(?:nt)?\b",
    ),
    "billet": _filtre(
        "PR EF",
        r"billet|carnet|coupon|série journalière|places gratuites",
        r"série de carnets",
    ),
    "conservation": _filtre(
        "OB RV",
        r"(?:conserv\w+|conservation).{0,180}\bL\. ?102 B",
    ),
    "consultation": _filtre(
        "RV RT NR",
        r"\bvoir (?:annexe|l['’]article|les articles)",
    ),
}


def reperer(c, s):
    """Renvoie tous les filtres concordants, y compris pour les cas conservés."""
    return [nom for nom, (codes, rx) in FILTRES.items() if c in codes and rx.search(s)]


# Filtre de départ, nouveau code, motif, clés contrôlées par ancien code.
REVUE = (
    ("recouvrement", "RT",
     "Q2 et rappel v23, le recouvrement, le contrôle ou le contentieux emprunte les règles "
     "d’une autre imposition.",
     {
         "PR": """
             03-73 15-218 31-150 31-151 31-223 32-92 32-232 33-0 33-1 33-15 33-19 33-31 33-51
             33-55 34-58 34-152 35-4 35-10 35-14 35-23 35-39 35-52 35-53 35-143 35-144 36-36
             36-37 36-45 36-46 36-55 36-56 36-92 36-93 36-110 36-126 36-235 36-236 37-6 37-11
             37-15 37-19 40-93 40-147 42-223 47-76 47-211 48-35 50-198
         """,
     }),
    ("recouvrement", "RT",
     "Q2, les modalités sont intégralement renvoyées à un autre texte.",
     {
         "PR": "14-120 14-121 14-127 21-40 36-21 39-226 40-128 40-183 40-197",
     }),
    ("piece", "OB",
     "R4 d et R7, la phrase impose une pièce ou précise son contenu obligatoire.",
     {
         "PR": "10-219 10-227 14-95",
     }),
    ("administration", "PR",
     "R3, la règle encadre directement un acte de l’administration.",
     {
         "OB": "41-45",
     }),
    ("administration", "PR",
     "R3, la règle interdit un rehaussement à l’administration.",
     {
         "EX": "71-90",
     }),
    ("application", "RT",
     "Q2, les conséquences sont entièrement désignées par référence à une autre disposition.",
     {
         "EF": "39-197",
     }),
    ("renvoi", "PR",
     "R1 et R4 d, la principale fixe la forme ou les modalités d’une formalité déjà prévue. Le "
     "renvoi est subordonné.",
     {
         "RV": "03-5 39-33 39-55 39-86 56-111 56-113 B3-93",
     }),
    ("conservation", "RT",
     "B. Le devoir de conservation est déjà posé. Les modalités et les délais sont confiés à "
     "un autre texte.",
     {
         "OB": "72-81",
         "RV": "24-182",
     }),
    ("renvoi", "PR",
     "R1 et R3, la principale décrit un acte administratif, le décret figure dans un "
     "complément.",
     {
         "RV": "25-172 31-192 31-193 31-197 32-196 32-197 33-7 41-57",
     }),
    ("renvoi", "OB",
     "R1 et Q7, le devoir de remise est posé dans la principale. Le décret est l’agent d’une "
     "relative.",
     {
         "RV": "40-115",
     }),
    ("support", "PR",
     "R4 b ou d, demande d’attestation ou modalités de dépôt d’un état déjà prévu.",
     {
         "OB": "03-33 75-41",
     }),
    ("conformite", "RT",
     "Q2 et rappel v27, la phrase impose la seule conformité à une norme technique ou à des "
     "prescriptions externes.",
     {
         "OB": "10-151 15-4 23-159 73-196",
     }),
    ("conformite", "RT",
     "Q2 et rappel v27, conformité technique à une instruction réglementaire.",
     {
         "PR": "22-127",
     }),
    ("renvoi", "RT",
     "Q2 et rappel v27, les statuts sont tenus de respecter une norme préexistante.",
     {
         "RV": "70-23",
     }),
    ("norme", "RV",
     "R1, une autorité ou un acte réglementaire détermine directement une norme générale.",
     {
         "CD": "44-218",
         "EF": "37-166 37-176 41-84 44-42",
         "PR": "06-221 13-110 29-70",
         "RT": "39-155",
         "TX": "28-137 37-96 37-198 67-154",
     }),
    ("application", "RT",
     "Q2, application positive de dispositions extérieures à l’article. Le complément en "
     "précise le champ.",
     {
         "CD": "48-113",
         "EF": "18-237 20-47 22-217 37-185 37-225 42-233 61-12 68-133",
         "OB": "60-152",
         "PR": "16-163",
         "TX": "37-193 37-213",
     }),
    ("norme", "RV",
     "R1, une autorité ou un acte détermine directement une norme générale dans les limites "
     "prévues.",
     {
         "EF": "37-38",
         "PR": "33-122 35-112 35-119 35-124 35-127",
         "TX": "33-83 34-52 37-13 37-17 37-75 37-143 37-145 37-146 37-148 37-150 62-180",
     }),
    ("norme", "RV",
     "R1, les autorités désignées votent ou arrêtent le montant, le taux ou le produit de la "
     "taxe.",
     {
         "OB": "38-40",
         "PR": "13-127 35-81 37-153",
         "TX": "35-150 35-220 35-223 35-230 37-77 37-102 37-103 37-129 37-141 37-142",
     }),
    ("commission", "PR",
     "R3 et rappel v24, composition, compétence ou fonctionnement interne d’une commission ou "
     "d’un comité.",
     {
         "EF": """
             39-109 39-115 39-119 39-120 39-121 39-124 39-135 39-136 39-137 39-138 39-142 39-143
             39-144 39-152 39-156 39-160 39-161 39-165 39-172 39-173 39-174 39-175 39-176 42-74
         """,
     }),
    ("commission", "PR",
     "R3, participation, information ou délibération d’un organe public.",
     {
         "OB": "39-166 39-167 39-168 39-192",
     }),
    ("administration", "PR",
     "R3, la décision revient à une autorité administrative.",
     {
         "EF": "39-46 39-179 39-184",
     }),
    ("administration", "PR",
     "R3, le devoir de délivrer, de renseigner, de calculer ou de publier incombe à "
     "l’administration.",
     {
         "OB": "39-80 41-30 41-48 41-53 42-61",
     }),
    ("conformite", "RT",
     "Q2, la seule prescription est le respect des règles d’un autre article.",
     {
         "OB": "39-116 39-169",
     }),
    ("support", "PR",
     "R4 d, la prescription porte sur le mode de dépôt, le lieu ou le nombre d’exemplaires.",
     {
         "OB": "47-111 67-223 70-162",
     }),
    ("support", "PR",
     "R4 d, la phrase indique le lieu de dépôt de la déclaration.",
     {
         "OB": "71-183",
     }),
    ("piece", "OB",
     "R4 d et R7, la phrase impose une pièce à joindre ou une mention précise dans un "
     "document.",
     {
         "PR": """
             01-161 04-52 04-53 04-77 05-62 05-124 12-59 14-87 14-124 16-183 18-220 19-237 21-72
             21-175 22-204 22-210 23-104 23-150 24-74 36-175 40-199 59-172
         """,
     }),
    ("application", "RT",
     "Q2, les dispositions d’autres articles de l’annexe sont rendues applicables.",
     {
         "EF": "18-238",
     }),
    ("renvoi", "EF",
     "Q2, l’extension vise des dispositions du même article.",
     {
         "RT": "12-49 12-56 40-35 40-206",
     }),
    ("renvoi", "EF",
     "Q2 et rappel v27, la phrase écarte une prescription ou une condition.",
     {
         "RT": "07-166 42-80 42-85 42-87",
     }),
    ("registre", "OB",
     "Q7, le professionnel doit tenir, organiser ou conserver des registres ou une "
     "comptabilité sur place.",
     {
         "PR": "05-68 05-81 05-82 05-91 05-111 24-179 24-184",
     }),
    ("devoir", "OB",
     "Q7 et R4 c, le tiers doit communiquer, consigner ou formaliser l’information.",
     {
         "PR": "22-13 22-21 22-91",
     }),
    ("billet", "OB",
     "Q7 et R7, la billetterie impose au professionnel un devoir de délivrance, de tenue ou de "
     "contrôle.",
     {
         "PR": """
             22-196 22-197 22-198 22-199 22-202 22-203 22-207 22-211 22-212 22-213 22-226 22-227
         """,
     }),
    ("devoir", "OB",
     "Q7 et rappel v26, le versement est expressément obligatoire pour le tiers.",
     {
         "PR": "08-202 22-233",
     }),
    ("support", "PR",
     "R4 d, la seule fonction est de fixer les supports possibles d’un dépôt déjà prévu.",
     {
         "EF": "15-126",
     }),
    ("renvoi", "PR",
     "R1 et v4.1, la reconnaissance ou la désignation vise un cas particulier.",
     {
         "RV": "08-23 39-191",
     }),
    ("support", "PR",
     "R4 d, la seule fonction est de fixer le format de la déclaration.",
     {
         "OB": "61-151 61-202",
     }),
    ("devoir", "OB",
     "R2 c et R4 c, le redevable doit déclarer. Les précisions de forme ou de délai sont "
     "accessoires.",
     {
         "PR": "21-141 37-83 37-84",
     }),
    ("norme", "RV",
     "R1, l’assemblée ou le conseil est habilité à fixer un produit distinct selon le "
     "territoire.",
     {
         "PR": "35-106 35-115",
     }),
    ("consultation", "NR",
     "Grille NR. La note invite à consulter des annexes sans énoncer ni rendre applicable une "
     "règle.",
     {
         "RT": "16-49",
         "RV": "67-145",
     }),
)


def _index():
    index = {}
    for filtre, nouveau, motif, groupes in REVUE:
        for ancien, cles in groupes.items():
            classe = "renvoi" if {ancien, nouveau} & {"RT", "RV"} else "obligation"
            for cle in cles.split():
                if cle in index or ancien == nouveau:
                    raise ValueError(f"Décision incohérente pour {cle}")
                index[cle] = (filtre, ancien, (nouveau, classe, motif))
    return index


DECISIONS = _index()


def proposer(k, c, s, a, ch, b, p, u, d):
    """Signature commune de la réapplication. Le lot et son indice désignent la cible."""
    if k not in DECISIONS:
        return None
    filtre, ancien, proposition = DECISIONS[k]
    if c == proposition[0]:
        return None
    if c != ancien or filtre not in reperer(c, s):
        raise ValueError(f"Lecture à vérifier pour {k}, article {a}")
    return proposition
