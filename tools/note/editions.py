"""Gabarits communs aux éditions papier et écran. Les données restent en texte brut."""
from html import escape
from pathlib import Path
import re
from string import Formatter

from tools.note.chiffres import CODES, STATUTS, date_fr


def entier(x):
    return f"{x:,}".replace(",", " ")


def taux(x, en=False):
    return f"{x:.1f}%" if en else f"{x:.1f}".replace(".", ",") + " %"


def plage(score, en=False):
    a, b = score["ic95"]
    return (" to " if en else " à ").join(taux(x, en) for x in (a, b))


def ratio(ligne, type_="strict"):
    return f'{ligne[type_]["k"]}/{ligne["n"]}'


def balise(tag, texte, classe=""):
    attr = f' class="{classe}"' if classe else ""
    return f"<{tag}{attr}>{escape(str(texte), quote=False)}</{tag}>"


def lien(url, titre):
    if not url.startswith("https://"):
        raise ValueError(url)
    return f'<a href="{escape(url)}">{escape(titre, quote=False)}</a>'


def tableau(largeurs, entetes, lignes, dense=False):
    def tr(valeurs, tag):
        if len(valeurs) != len(largeurs):
            raise ValueError(valeurs)
        return "<tr>" + "".join(balise(tag, v) for v in valeurs) + "</tr>"
    if sum(largeurs) != 100:
        raise ValueError(largeurs)
    colonnes = "".join(f'<col style="width:{n}%">' for n in largeurs)
    classe = ' class="dense"' if dense else ""
    return (f'<table{classe} data-widths="{" ".join(map(str, largeurs))}">'
            f'<colgroup>{colonnes}</colgroup><thead>{tr(entetes, "th")}</thead><tbody>'
            + "".join(tr(l, "td") for l in lignes) + "</tbody></table>")


def remplir(modele, donnees):
    for fragment, _, _, _ in Formatter().parse(modele):
        if re.search(r"\d", fragment):
            raise ValueError(f"Chiffre littéral dans le gabarit {fragment!r}")
    return modele.format_map(donnees)


class Edition:
    def __init__(self, c, anglais=False):
        self.pages = []
        t = c["controles"]
        avant, dernier = t["historique"][-2:]
        legi, cat = c["legi"], c["catalogue"]
        fiches = c["echantillon"]["fiches"]
        reserves = cat["reserves"]
        marge_cumul = t["cumul_strict"]["affichage"]["demi_largeur"]
        self.valeurs = dict(c, t=t, a=avant, v=dernier, cat=cat, s=cat["statuts"],
            parent=reserves["texte_incertain"], lecture=cat["lecture"], arrete=cat["arrete"],
            derogation=cat["derogation"],
            versions=(" and " if anglais else " et ").join(reserves["versions_introuvables"]),
            l=legi, f=legi["final"], ini=legi["initial"], h=c["historique"], e=c["echantillon"],
            r=c["lean"], cas=next(x for x in fiches if x["classe"] == "LOG"),
            ref_incertaine=next(x for x in fiches if x["id"] == reserves["texte_incertain"]),
            ref=next(x for x in fiches if x["classe"] == "HIE"),
            tmp=next(x for x in fiches if x["classe"] == "TMP"), ex=cat["exemple"],
            ancien=ratio(avant), score=ratio(dernier), synth=t["synthese"],
            taux_a=taux(avant["strict"]["pct"], anglais), ic_a=plage(avant["strict"], anglais),
            taux_v=taux(dernier["strict"]["pct"], anglais), ic_v=plage(dernier["strict"], anglais),
            cumul=t["cumul_strict"]["affichage"]["accord"],
            marge_cumul=marge_cumul if anglais else marge_cumul.replace(".", ","),
            pct_cumul=taux(t["cumul_strict"]["pct"], anglais),
            ic_cumul=plage(t["cumul_strict"], anglais),
            avant=t["tirages"][0], apres=t["tirages"][1],
            releve=(Path(t["tirages"][1]["source_guide"]).parents[1] / "README.md").as_posix(),
            manquants=(" and " if anglais else " et ").join(f"v{x}" for x in t["sans_mesure"]),
            chaine=", ".join(c["lean"]["axiomes"]), debut=t["historique"][0]["version"],
            origine=legi["origine"], date=legi["date"], instant=legi["instant"],
            regles=entier(t["regles"]), directes=entier(t["lectures_directes"]),
            principales=entier(t["principales"]), autres=entier(t["autres_principales"]),
            elements=entier(t["elements"]), baremes=entier(t["baremes_hors_grille"]),
            unites=entier(c["historique"]["unites"]),
            articles=entier(legi["final"]["articles"]), renvois=entier(legi["final"]["renvois"]),
            renvois_anciens=entier(c["historique"]["renvois"]))

    def page(self, rubrique, titre, *blocs):
        self.pages.append((rubrique, [balise("p", rubrique.upper(), "kicker"),
                                     balise("h1", remplir(titre, self.valeurs)), *blocs]))

    def bloc(self, texte, style="", tag="p"):
        return balise(tag, remplir(texte, self.valeurs), style)

    def intro(self, texte):
        return self.bloc(texte, "lead")

    def h(self, texte):
        return self.bloc(texte, tag="h2")

    def encadre(self, texte):
        return self.bloc(texte, "callout")

    def source(self, texte):
        return self.bloc(texte, "source")

    def reserves(self, en=False):
        if en:
            return self.bloc(
                "Among the caveats, the text cited in {parent} is uncertain. The version DILA cites "
                "in {versions} is missing from this extract. We excluded {lecture[id]} because the eight-year commitment "
                "points to CGI article {lecture[cible]}, and {derogation[id]} because article {derogation[cible]} "
                "was in force throughout {derogation[annee]}, the year covered by the exception. "
                "Neither reading relies on an explicit LEGI link.")
        return self.bloc(
            "Parmi les réserves, le texte visé par {parent} reste incertain et la version citée par la DILA "
            "pour {versions} manque dans le lot. La relecture écarte {lecture[id]} car l’engagement de huit ans figure "
            "à l’article {lecture[cible]} du CGI, et {derogation[id]} car l’article {derogation[cible]} était en vigueur "
            "pendant toute l’année {derogation[annee]} visée par la dérogation.")

    def typage(self):
        return self.bloc(
            "Deux tirages de {v[n]} parmi les {directes} lectures directes du CGI et des annexes donnent "
            "environ {synth[bas]} à {synth[haut]} % d’accord strict. Ce taux ne vaut pas pour les {regles} règles publiées, "
            "dont {baremes} lignes de tableaux typées automatiquement « bareme » hors grille. "
            "À l’aveugle, l’accord atteint {ancien} ({taux_a}, {ic_a}) en v{a[version]} sous v{a[guide]} "
            "et {score} ({taux_v}, {ic_v}) en v{v[version]} sous v{v[guide]} (Wilson à {t[niveau]} %, marge moyenne ± {synth[marge]} points). "
            "Le seuil de {synth[objectif]} % est manqué. Aucun gain n’est établi pour v{v[guide]}, non intégré. "
            "Les outils de la même famille de modèles peuvent partager des erreurs.")

    def relecture(self, en=False):
        revue = self.valeurs["externe"]
        if revue is None:
            return self.source(
                "Pending · {publication[explications]} explanations and {e[n]} Légifrance checks. "
                "At least {publication[seuil]}/{e[n]} must conform. See LICENSE for code and LICENSE-DATA for project data." if en else
                "En attente · {publication[explications]} explications et contrôle sur Légifrance de {e[n]} fiches "
                "(seuil de conformité de {publication[seuil]}/{e[n]}). Code · LICENSE. Données produites · LICENSE-DATA.")
        atteint = revue["seuil_atteint"]
        if en:
            return self.source("Légifrance · {externe[conformes]}/{e[n]} conforming findings. "
                               "Threshold of {publication[seuil]}/{e[n]} " + ("met." if atteint else "missed.") +
                               " See the appendix for {publication[explications]} summaries. See LICENSE for code and LICENSE-DATA for project data.")
        return self.source("Légifrance · {externe[conformes]}/{e[n]} fiches conformes. "
                           "Seuil de {publication[seuil]}/{e[n]} " + ("atteint." if atteint else "non atteint.") +
                           " Les {publication[explications]} explications figurent en annexe de la note. Code · LICENSE. Données produites · LICENSE-DATA.")

    def annexes(self, en=False):
        revue = self.valeurs["externe"]
        if revue is None:
            return
        rub = "External review" if en else "Relecture externe"
        def ajouter(titre, lignes):
            blocs, taille = [], 0
            for etiquette, texte in lignes:
                # Réserver la place des titres et des espacements dans le PDF.
                cout = 250 + len(texte)
                if blocs and taille + cout > 2300:
                    self.page(rub, titre, *blocs)
                    blocs, taille = [], 0
                blocs.extend((balise("h2", etiquette), balise("p", texte)))
                taille += cout
            if blocs:
                self.page(rub, titre, *blocs)
        ajouter("Légifrance discrepancies" if en else "Écarts sur Légifrance",
                ((r["id"] + " · " + r["verdict"], r["remarque"]) for r in revue["ecarts"]))
        ajouter("Findings in plain language" if en else "Constats en langage clair",
                ((r["id"] + " · " + date_fr(r["date_verification"]), r["resume_en" if en else "texte_fr"])
                 for r in revue["explications"]))

    def code(self, texte):
        return self.bloc(texte, tag="pre")


def repartition(d, en=False):
    noms = (["Reference", "Annex to CGI", "Deadline", "Range"] if en else
            ["Renvoi", "Annexe vers CGI", "Échéance", "Plage inversée"])
    lignes = []
    for c, titre in zip(("REF", "HIE", "TMP", "LOG"), noms):
        lignes.append([f"{c} · {titre}", *[d["croisement"][c].get(k, 0) for k in STATUTS],
                       d["classes"][c]])
    lignes.append(["Total", *[d["statuts"].get(k, 0) for k in STATUTS], d["n"]])
    return tableau([31, 11, 17, 15, 15, 11],
        ["Finding", "Active", "Future date", "Excluded", "Resolved", "Total"] if en else
        ["Signal", "Actifs", "Date future", "Écartés", "Corrigés", "Total"], lignes)


def accords_recents(t, en=False):
    types = ("Strict", "Compatible")
    entetes = ["Round" if en else "Série", "Guide", "Agreement" if en else "Accord",
               "Ratio", "Rate" if en else "Taux", f'Wilson {t["niveau"]} %']
    return tableau([12, 12, 22, 12, 14, 28], entetes,
                   [[f'v{x["version"]}', f'v{x["guide"]}', libelle, ratio(x, cle),
                     taux(x[cle]["pct"], en), plage(x[cle], en)]
                    for x in t["historique"][-2:]
                    for cle, libelle in zip(("strict", "compatible"), types)], True)


def note(c):
    doc = Edition(c)
    page, p, intro, h, cadre, src = doc.page, doc.bloc, doc.intro, doc.h, doc.encadre, doc.source
    v, t, l = doc.valeurs, c["controles"], c["legi"]
    page("Synthèse", "Vérifier les renvois du droit fiscal",
        intro("Au {date}, la relecture retient {cat[maintenus]} des {f[confirmes]} signalements du bilan. Les {cat[n]} fiches documentent aussi les {s[ecarte]} faux positifs écartés et les {s[corrige_depuis]} cas corrigés depuis le {origine}."),
        p("Le tableau compte les occurrences. Un article peut donc figurer plusieurs fois."),
        repartition(c["catalogue"]),
        h("Comment lire ces résultats"),
        p("Les {s[actif]} cas actifs et les {s[vigueur_differee]} cas avec date future subsistent. La date indique une fin de version source ou un début de version cible. La relecture a reclassé {cat[reclasses]} renvois vers le CGI de REF en HIE, sans changer leurs identifiants."),
        doc.reserves(),
        cadre("Les contrôles automatiques ne valent pas validation par un fiscaliste. Un renvoi historique peut encore avoir une fonction."),
        h("Accord sur le typage des règles"),
        doc.typage())
    page("Périmètre", "Ce que le catalogue et Calc établissent",
        p("Pour {publication[substitution]} occurrences, une clause de substitution est repérée, sans équivalence certaine de subdivision. Le calendrier du CGI est en réserve pour {publication[reserves_297]} fiches."),
        p("Calc : {publication[calc]} déclarations distinctes de Lint ({publication[lint]}). Le catalogue a {publication[catalogue_distincts]} énoncés distincts. Ces modèles ne liquident pas l’impôt."),
        p("Une clause de substitution n’établit pas à elle seule une correspondance de subdivision ; vérifier l’acte, la date d’effet et les dispositions transitoires."),
        p("Le contrôle documentaire par un agent IA du projet donne {publication[conforme_ia]} fiches conformes, {publication[ecarts_ia]} écarts et {publication[indetermine_ia]} indéterminées. La relecture humaine est distincte et reste en attente."),
        p("L’échantillon historique et le document remis au juriste sont conservés sans retouche. Le seuil proposé exige une vérification matérielle et une qualification motivée ; les écarts et indéterminés restent au dénominateur."),
        p("Les clés de typage permettent de reproduire les scores ; les règles concernées ne peuvent plus servir à l’aveugle."))
    page("Sources et périmètre", "Deux états de la base LEGI",
        intro("La Direction de l’information légale et administrative (DILA) diffuse les textes consolidés de LEGI sous {l[licence]}."),
        p("La comparaison part de la livraison globale du {origine}. Le programme applique dans l’ordre les {l[increments]} incréments suivants. Il ajoute ou remplace les fichiers XML, puis traite les listes de suppressions de fichiers et de dossiers. L’heure est celle de l’archive, sans déduction de fuseau."),
        tableau([48, 26, 26], ["Sélection LEGI", l["origine"], l["date"]],
                [[lib, *[entier(l[etat][cle]) for etat in ("initial", "final")]]
                 for cle, lib in (("xml", "Fichiers XML sélectionnés"), ("versions", "Versions extraites"),
                        ("articles", "Articles retenus"), ("renvois", "Renvois extraits"),
                        ("candidats", "Signaux candidats"), ("confirmes", "Confirmés avant relecture"))]),
        h("Quels textes entrent dans le décompte ?"),
        p("Les sources du catalogue relèvent du CGI, de ses annexes I à IV et du Livre des procédures fiscales (LPF). L’index technique inclut aussi le Code des impositions sur les biens et services (CIBS), notamment pour résoudre les renvois entre codes. Les volumes du tableau couvrent cet ensemble."),
        h("Pourquoi un autre total de renvois dans le dépôt ?"),
        p("Le corpus historique de typage provient de lexifina/france-law, révision {h[revision]} du {h[date]}. Il compte {unites} unités de texte et {renvois_anciens} renvois. Ici, les {renvois} renvois de décembre viennent directement des XML. Les deux dates du tableau suivent la même méthode."),
        src("Manifeste et empreintes des archives · results/fraicheur_{l[suffixe]}/archives.json. Les compteurs figurent dans bilan.json. Le corpus historique est identifié dans data/inputs.lock.json."))
    page("Détection", "Du texte au verdict",
        intro("Un renvoi dont la cible manque dans l’index appelle une vérification. Il faut encore identifier le code visé et la version qui couvrait le jour observé."),
        h("Sélectionner la version"),
        p("Le début de la version est inclus, sa fin exclue. Une fin ouverte ne donne aucune date d’expiration exploitable. Le filtre tient compte des changements différés. Une version marquée modifiée ou abrogée peut couvrir le jour étudié si sa fin explicite est ultérieure. En cas de doublon, le tri utilise le début et l’identifiant de version."),
        h("Repérer et résoudre une citation"),
        p("Le programme reconnaît les références isolées, les listes et les bornes des plages. Il normalise espaces, suffixes et ponctuation, puis recherche la désignation dans le code déduit du contexte. Un lien CITATION explicite peut préserver une désignation complète. Les résultats distinguent cible trouvée, absente, ambiguë ou externe."),
        h("Relire le XML avant de retenir un cas"),
        p("Le bilan daté compte {f[accords]} accords sur {f[controles]} contrôles XML en décembre. Dans {cat[accords_divergents]} de ces accords, le lien CITATION désigne un autre texte que celui testé. Un accord ne garantit donc pas que le programme a identifié la cible."),
        cadre("Rejet dans le bilan · {l[rejet][id]}. La détection cherchait l’article {l[rejet][target]} dans le CGI. Dans « ladite annexe », le lien DILA mène à un article en vigueur d’une autre annexe."),
        p("Sur {f[candidats]} candidats, le bilan compte {f[verdicts][confirme_double]} confirmations doubles et {f[verdicts][confirme_officiel]} confirmation par le texte officiel. La relecture a écarté un renvoi valide à un arrêté, un pourcentage pris pour un numéro d’article, une désignation mal découpée et un renvoi historique."),
        p("Pour {derogation[id]}, le II de l’article {derogation[source]} ({derogation[version]}, en vigueur depuis le {derogation[debut]}) conserve la dérogation « au titre de l’année {derogation[annee]} ». L’article {derogation[cible]} ({derogation[version_cible]}) était en vigueur du {derogation[debut_cible]} au {derogation[fin_cible]} exclu. Cette lecture temporelle repose sur le passage, sans lien LEGI explicite."),
        src("Traçabilité · tools/refs.py, tools/verdicts.py, tools/second_check.py, puis controles_final.json et faults.json dans le bilan daté."))
    page("Relecture des cibles", "Quand le suffixe fait partie du numéro",
        intro("Dans le II de l’article {lecture[source]} du CGI, le programme a réduit « au I bis de l’article {lecture[numero]} » au seul numéro {lecture[numero]}. Ce découpage explique le faux positif {lecture[id]}."),
        h("Identifier l’engagement visé"),
        p("Après avis à l’aveugle d’un second lecteur isolé, le pilotage a vérifié la numérotation et le contenu dans LEGI. Aucun article ne porte le seul numéro {lecture[numero]}. L’article {lecture[numero]} I ({lecture[voisin]}) ne prévoit pas l’engagement évoqué au II."),
        p("L’article {lecture[cible]} prévoit l’engagement d’affecter l’immeuble pendant huit ans à l’exploitation d’un hôtel, d’une résidence de tourisme ou d’un village de vacances. Les articles {lecture[source]} et {lecture[cible]} citent aussi l’article {lecture[tourisme]} du code du tourisme."),
        h("Vérifier la chronologie"),
        tableau([24, 35, 41], ["Article du CGI", "Version LEGI", "Période de la version"],
            [[v["lecture"][k], v["lecture"][ident], periode] for k, ident, periode in (
                ("source", "precedent", remplir("Du {lecture[debut_precedent]} au {lecture[debut]}", v)),
                ("source", "version", remplir("Depuis le {lecture[debut]}", v)),
                ("cible", "version_cible", remplir("Depuis le {lecture[debut_cible]}, fin non renseignée", v)))]),
        p("La rédaction antérieure employait déjà la même formule. La cible était en vigueur au début de la version source observée et le restait au {date}. Les dates de fin sont exclues."),
        cadre("Aucun lien LEGI explicite ne relie ces deux articles. La lecture repose sur le numéro complet et la nature de l’engagement. Lean vérifie la source et l’inclusion des deux dates dans l’intervalle fourni pour la cible. L’interprétation du renvoi relève de la relecture."),
        src("Décision · catalogue/defauts.json. Le relevé antérieur dans results/relecture_cibles_divergentes.json conserve la trace de la recherche sur le numéro isolé."))
    page("Fraîcheur", "Ce qui a changé entre les relevés",
        intro("La comparaison, ou « diff », suit le signal, sa version et son verdict avant relecture des cibles. Une modification du XML peut se limiter aux métadonnées."),
        p("Le programme rapproche les occurrences selon le type de constat, l’article normalisé, le code et la désignation visés, ainsi que les détails propres au détecteur. Un rang distingue les répétitions dans un article. Si des occurrences identiques permutent, ce rang ne permet plus de les suivre individuellement."),
        tableau([43, 26, 31], ["Évolution", "Tous les candidats", "Confirmés à une date"],
            [[lib, c["diff"]["tous"][k], c["diff"]["retenus"][k]]
             for k, lib in (("inchangé", "Inchangé"), ("nouveau", "Nouveau"), ("modifié", "Modifié"),
                            ("corrigé_depuis", "Corrigé depuis"), ("total", "Ensemble distinct"))]),
        p("Le tableau prend l’union des identifiants. « Modifié » inclut la disparition sans acte établi. « Corrigé depuis » exige un acte lié à la transition. Un candidat déjà rejeté peut donc figurer parmi les disparitions du tableau sans entrer au catalogue."),
        h("Lire les corrections dans leur chronologie"),
        p("Le décret n° {cat[decret]} a modifié la source de {cat[modifie]} renvois et abrogé celle de {cat[abroge]} autres, avec effet au {cat[effet]}. Ainsi, dans l’annexe III, l’article {ex[article_source]} renvoyait à l’article {ex[cible]} du CGI. La preuve porte sur la rédaction du {origine}."),
        '<p class="source">' + "Comparer sur Légifrance · " +
        " · ".join(lien(v["ex"][k], lib) for k,lib in (("url_source","Version initiale"),
                   ("url_correction","Texte modifié"), ("url_acte","Décret au Journal officiel"))) + "</p>",
        cadre("Parmi les cas avec date future, {cat[fin_source]} présentent une fin de version source et {cat[debut_cible]} un début futur de cible. La borne atypique du {cat[borne]} apparaît {cat[occurrences_borne]} fois. Aucune de ces dates ne garantit une correction."),
        src("Données · results/diff_fraicheur_{l[suffixe]}.json et catalogue/defauts.json."))
    page("Preuve formelle", "Ce que Lean vérifie sur une fiche",
        intro("Prenons le renvoi {ref[id]}. Dans l’annexe II, l’article {ref[article_source]} cite « {ref[extrait]} ». La question porte sur la dernière désignation, {ref[cible]}."),
        h("Traduire la question en opérations vérifiables"),
        p("Le générateur encode chaque désignation normalisée par une clé. Il part des index du dépôt, ajoute ou retire les clés nécessaires à l’état daté et reconstruit l’état antérieur en inversant les changements. La présence d’une clé se teste alors par calcul."),
        p("Le théorème vérifie que le jour du constat appartient à l’intervalle fourni pour la source et que son numéro figure dans le bon index. Il cherche ensuite la cible dans le CGI. L’absence doit persister après retrait des tirets. Le noyau de Lean vérifie la réduction de cette expression à vrai."),
        doc.code("import CgiLean\n#print {ref[theoreme]}\n#print axioms {ref[theoreme]}"),
        h("Chaque famille a son propre test"),
        p("Hors fiches écartées, REF et HIE testent l’absence de cible. Pour les fiches écartées, Lean vérifie la source. Il vérifie aussi que l’intervalle fourni pour la cible contient le début de la version source et la date du constat pour {lecture[id]}, les deux bornes de l’année {derogation[annee]} pour {derogation[id]}. TMP compare les dates. L’article {tmp[article_source]} du CGI contient ainsi « {tmp[extrait]} », une échéance antérieure au constat."),
        p("Pour LOG, la note de l’article {cas[article_source]} de l’annexe IV donne « {cas[extrait]} ». Lean vérifie l’ordre décroissant des lettres, la présence de la borne de départ et l’absence de la borne d’arrivée."),
        cadre("Les mots cités et l’identifiant de version apparaissent en commentaire. Lean ne compare pas le texte avec l’archive. Il ne choisit ni le code voulu par le rédacteur, ni une correction possible."),
        src("Pièces · tools/catalogue_lean.py et {ref[fichier_lean]}. L’exemple ci-dessus peut être enregistré dans verification.lean après compilation du projet."))
    page("Contrôle des preuves", "Lire l’audit et les essais de mutation",
        intro("Le projet principal contient {r[theoremes]} théorèmes, dont {cat[theoremes]} pour les fiches du catalogue, y compris les {s[ecarte]} fiches écartées sans preuve d’absence de cible."),
        p("Dans le projet Lean du bilan de décembre, proved.csv compte {l[preuves][total]} cas. Il regroupe {f[confirmes_prouves]} des {f[confirmes]} cas confirmés et {l[preuves][incertain]}, marqué « incertain ». Les {l[preuves][lectures]} autres confirmations reposent sur une lecture (basis=reading). Dans confirmed.csv, lean_theorem reste vide. Cherchez l’id dans catalogue/defauts.csv pour trouver theoreme et fichier_lean dans le projet principal."),
        tableau([69, 31], ["Contrôle du projet principal", "Résultat"],
            [["Tâches terminées par Lake", c["lean"]["taches"]],
             ["Occurrences de sorry ou admit", c["lean"]["sorry"]],
             ["Occurrences de native_decide", c["lean"]["natif"]],
             ["Déclarations axiom, unsafe, implemented_by ou extern", c["lean"]["declarations"]],
             ["Théorèmes témoins interrogés", c["lean"]["temoins"]]]),
        h("Que signifie le verdict {r[audit]} ?"),
        p("Le script cherche des motifs interdits dans les sources, puis exécute #print axioms sur les témoins. Il refuse sorryAx, ofReduceBool et trustCompiler. Un contrôle complémentaire interroge les {r[catalogue]} théorèmes du catalogue. Chacun dépend de {chaine}."),
        h("Faire échouer une preuve à dessein"),
        p("Lean accepte les {r[intacts]} fichiers témoins. Il rejette les {r[alteres]} variantes altérées, dont un renvoi vers une clé inexistante, un ordre d’articles rompu et une tranche manquante. Les {r[conformes]}/{r[mutations]} résultats attendus concernent ces essais ciblés sur les index et les renvois."),
        cadre("Un mauvais choix à l’extraction peut produire des données cohérentes entre elles. Une preuve peut donc passer alors que le lecteur aurait désigné une autre cible."),
        src("Chaîne · {r[chaine]}. Relevés · tools/note/verification.json et results/mutation_results.json."))
    questions = {
        "NR": "Aucune prescription autonome après lecture du contexte",
        "RV": "Pouvoir confié à une autorité de poser une règle générale",
        "RT": "Contenu applicable emprunté à un autre texte",
        "SA": "Sanction ou retrait d’un avantage pour manquement",
        "FG": "Événement qui rend l’impôt dû",
        "RD": "Personne redevable de l’impôt",
        "EX": "Octroi ou limitation d’un allégement nommé",
        "CD": "Condition d’accès ou de maintien",
        "TX": "Taux, tarif ou plafond chiffré",
        "DL": "Durée ou échéance au centre de la prescription",
        "OB": "Obligation d’agir, de renseigner ou de s’abstenir",
        "PR": "Procédure administrative ou modalité d’un acte",
        "AS": "Calcul d’une assiette, d’une grandeur ou d’une imputation",
        "DF": "Définition d’une notion ou d’une nomenclature",
        "EF": "Autre effet sur un droit, un champ ou un statut"}
    page("Typage des règles", "Quelle fonction remplit la phrase ?",
        intro("Les règles classées selon le guide gardent leurs étiquettes v{a[guide]}. Le candidat v{v[guide]}, non intégré, précise les critères. Le typage ne détermine pas les constats retenus."),
        p("Le lecteur repère le sujet et le verbe de la prescription d’ouverture. Au besoin, il relit le texte qui introduit la liste. Il suit les questions dans l’ordre et s’arrête dès qu’un critère s’applique."),
        tableau([13,87], ["Code", "Objet à reconnaître, dans l’ordre du guide"],
                [[k, questions[k]] for k in t["codes"]], True),
        h("Exemple de distinction"),
        p("Créer le devoir de déposer une déclaration relève de OB, même si une date suit. Fixer la seule échéance d’un dépôt déjà prévu relève de DL. Préciser le canal de dépôt relève de PR. Le mot « déclaration » seul ne tranche rien."),
        p("Les {regles} règles publiées se répartissent en {principales} règles principales, {elements} éléments d’énumération et {baremes} lignes de barème. Chaque ligne de tableau reçoit automatiquement l’étiquette « bareme » hors grille. Un barème peut compter plusieurs lignes."),
        src("Grilles · {avant[source_guide]} et {apres[source_guide]}. Mesures · tools/note/mesures.json."))
    page("Protocole", "Ce que le lecteur pouvait voir",
        intro("Le lecteur a reçu le guide, les consignes et les citations en contexte. Les étiquettes attendues sont restées masquées jusqu’au dépôt des réponses."),
        h("Constituer un tirage neuf"),
        p("Sur les {principales} règles principales, {directes} sont issues d’une lecture directe du CGI et de ses annexes. Les deux tirages partent de ces règles et excluent les {autres} autres."),
        p("Une clé associe le code, l’article, l’unité de texte et la position de départ. Chaque tirage exclut les clés déjà tirées. Un article peut revenir avec une autre clé. La graine fixée avant sélection détermine l’ordre des clés et des rangs. Des plafonds s’appliquent par article et par lot du CGI."),
        tableau([12, 12, 22, 18, 19, 17], ["Série", "Guide", "Graine", "Exclues", "Éligibles", "Articles"],
                [[f'v{x["version"]}', f'v{x["guide"]}', x["graine"], entier(x["exclus"]),
                  entier(x["eligibles"]), x["articles"]] for x in t["tirages"]]),
        h("Accord par source"),
        tableau([15, 25, 16, 20, 24], ["Série", "Source", "Tirés", "Strict", "Compatible"],
                [[f'v{x["version"]}', nom, g["n"], ratio(g), ratio(g, "compatible")]
                 for x in t["tirages"] for nom, g in sorted(x["groupes"].items())]),
        p("Dans une session isolée, sans accès au dépôt, le lecteur associe un code à chaque rang. L’article et les mots initiaux servent à détecter un décalage. En cas d’ambiguïté, le lecteur peut indiquer un second choix."),
        cadre("L’accord strict exige que le code principal coïncide. L’accord compatible accepte aussi le second choix. Une divergence n’identifie pas à elle seule une erreur du lecteur."),
        src("Effectifs · results/rules_corrections_v{a[version]}.json et results/rules_stats.json. Protocole · tools/rules_control_v{a[version]}.py et tools/rules_control_v{v[version]}.py. Agrégats et empreintes · tools/note/mesures.json."))
    page("Résultats", "Accords observés de v{debut} à v{v[version]}",
        intro("Chaque ligne décrit son propre tirage. Les intervalles de Wilson à {t[niveau]} % sont recalculés à partir des effectifs, avant tout arrondi."),
        tableau([10, 13, 14, 25, 14, 24], ["Série", "Strict", "Taux", "Intervalle", "Compat.", "Intervalle"],
                [[f'v{x["version"]}', ratio(x), taux(x["strict"]["pct"]), plage(x["strict"]),
                  ratio(x,"compatible"), plage(x["compatible"])] for x in t["historique"]], True),
        h("Ruptures dans la série"),
        p("En {t[decalage]}, les rangs d’un lot étaient décalés. La ligne conserve la mesure initiale. En {t[heuristique]}, une attribution par mots-clés donnait souvent le code AS par défaut. Les deux épisodes affectent la comparaison. Les versions {manquants} n’ont pas de mesure distincte archivée."),
        p("Le cumul strict de v{a[version]} et v{v[version]} donne {cumul}, soit {pct_cumul} (Wilson à {t[niveau]} % de {ic_cumul}, demi-largeur d’environ {marge_cumul} points). Il décrit deux tirages sous des guides différents et ne permet pas d’estimer l’effet propre d’un guide."),
        src("Sources · results/rules_control_v*.json, hors fichiers d’analyse et recalculs après réalignement, et tools/note/mesures.json. Les intervalles des deux colonnes portent sur le même tirage."))
    def ecarts(x, reference):
        return ", ".join(f'{codes[r["lecture"]]} ({r["n"]})' for r in x["classes"]
                         if r["reference"] == reference) or "·"

    codes = {val:cle for cle,val in t["codes"].items()}
    references = {r["reference"] for x in t["tirages"] for r in x["classes"]}
    page("Désaccords", "Où les lectures divergent",
        intro("Chaque tirage porte sur des règles différentes. L’écart d’accord ne permet pas d’isoler l’effet du guide."),
        accords_recents(t),
        p("Le lecteur indique {avant[ambigus][n]} alternatives en v{a[version]} et {apres[ambigus][n]} en v{v[version]}. Pour les {avant[desaccords]} et {apres[desaccords]} désaccords stricts respectifs, le tableau compte les choix principaux par code initial."),
        tableau([20, 40, 40], ["Référence", *[f'Choix en v{x["version"]}' for x in t["tirages"]]],
                [[codes[ref], *[ecarts(x, ref) for x in t["tirages"]]]
                 for ref in sorted(references, key=codes.get)], True),
        p("Les causes en v{a[version]} et v{v[version]} sont le guide ({avant[causes][guide]} puis {apres[causes][guide]}), la lecture ({avant[causes][lecture]} puis {apres[causes][lecture]}) et les cas limites ({avant[causes][limite]} puis {apres[causes][limite]}). CD et OB se confondent encore après admission. En v{v[version]}, la restriction du nombre de cessions oppose aussi EF et OB."),
        cadre("Ces arbitrages éditoriaux laissent les scores intacts. Le lecteur et l’outil de typage relèvent de la même famille de modèles. Des erreurs communes peuvent accroître l’accord."),
        src("Mesures et relectures · results/controles_aveugles.json et results/rules_control_v*_analyse.json."))
    page("Limites et suites", "Ce que l’on peut conclure",
        intro("Un constat se cite avec son identifiant, la date d’observation et le code visé. Ces précisions permettent de le contester ou de le reproduire."),
        h("Le temps change le sens du constat"),
        p("La fraîcheur du lot est le {instant}. Une publication ultérieure peut modifier la version consultée. Le lien source vise la rédaction datée. Le lien cible peut ouvrir une ancienne version, utile pour établir ce que le numéro désignait. Son existence à l’écran ne suffit pas à dater sa vigueur."),
        h("La couverture des erreurs reste inconnue"),
        p("Les recherches partent des formes de renvoi reconnues. Une formule inhabituelle, une note mal découpée ou une référence implicite peuvent leur échapper. Faute d’un inventaire indépendant des défauts réels, on ignore la part manquée. L’échantillon de {e[n]} fiches conserve les {e[maintenus]} cas retenus et {derogation[id]}, écarté après sélection. Il ne permet pas d’estimer la prévalence."),
        h("Quelle incertitude traduit l’intervalle ?"),
        p("Wilson donne une plage de référence pour une proportion d’accord sous un modèle binomial. Les quotas, le voisinage des règles dans un article et les choix de guide peuvent rendre les observations dépendantes. L’intervalle ne couvre ni ces biais ni le risque d’une erreur partagée."),
        cadre("L’absence d’une cible dans l’index ne prouve ni l’inapplicabilité de la disposition ni un préjudice fiscal. Aucune fiche ne prescrit de remplacer ou d’abroger un texte."),
        h("Relecture et diffusion"),
        doc.relecture())
    page("Reproduction", "Refaire les vérifications",
        intro("Les documents se reconstruisent hors ligne à partir des sorties conservées. Refaire l’extraction XML suppose de disposer aussi des archives de la DILA."),
        h("Recalculer les documents"),
        doc.code("bash tools/note/construire.sh"),
        p("Depuis la racine du dépôt, la commande régénère chiffres.json, les HTML et les PDF. Le calcul utilise Python et sa bibliothèque standard. Le PDF utilise ReportLab, lxml et pypdf, avec Arial, Georgia et Courier New sur macOS ou DejaVu sur Linux. Les gabarits contrôlent les nombres avant l’impression."),
        h("Vérifier une preuve et refaire les essais"),
        doc.code("lake build\nbash tools/audit.sh\nbash tools/mutation.sh\nlake env lean verification.lean"),
        p("Pour la dernière ligne, enregistrer les commandes Lean données dans la section sur la preuve. Pour actualiser le relevé versionné du build, lancer {python} tools/note/releve.py. La reconstruction des chiffres vérifie l’empreinte des sources et le résultat des mutations."),
        h("Repartir des fichiers LEGI"),
        doc.code("tools/reconstruire.sh --legi DOSSIER_LEGI --sortie ../reconstruction"),
        p("DOSSIER_LEGI contient la livraison globale et les incréments. Le README détaille les dépendances. La commande vérifie les empreintes des archives, des sorties datées, des contrôles et du catalogue."),
        cadre("Les effectifs publiés permettent de recalculer les accords et les intervalles. Rejouer le tirage exige la population figée. Reproduire une lecture indépendante impose une nouvelle session isolée et un nouveau tirage."),
        src("Archives DILA · echanges.dila.gouv.fr/OPENDATA/LEGI/ · {l[globale]} et incréments."))
    doc.annexes()
    return doc.pages


def anglais(c):
    doc = Edition(c, True)
    page, p, intro, h, cadre, src = doc.page, doc.bloc, doc.intro, doc.h, doc.encadre, doc.source
    page("Scope and findings", "Checking references in French tax law",
        intro("Of {cat[n]} records, {cat[maintenus]} were retained on {date}, {s[ecarte]} excluded as false positives and {s[corrige_depuis]} resolved since {origine} (day/month/year)."),
        p("The catalogue covers the General Tax Code (CGI), its annexes I to IV and the Tax Procedures Code (LPF). The index also covers the Code on Taxes on Goods and Services (CIBS). One article can have several records."),
        repartition(c["catalogue"], True),
        doc.reserves(en=True),
        h("Why keep resolved findings?"),
        p("Decree {cat[decret]} amended the sources of {cat[modifie]} references and repealed those of {cat[abroge]} others on {cat[effet]}. The records link to the decree and preserve the earlier proofs."),
        p("Future dates mark a source version’s end ({cat[fin_source]} cases) or a target version’s start ({cat[debut_cible]}). These findings still count. A correction is not guaranteed."),
        h("Provenance"),
        p("France’s Directorate of Legal and Administrative Information (DILA) supplies LEGI under {l[licence]}. We applied {l[increments]} updates in order, including deletions, to the {origine} baseline. The archive timestamp has no stated time zone."),
        cadre("A tax specialist has yet to validate these findings. A missing target in the index cannot establish a taxpayer’s liability."),
        src("Data · catalogue/defauts.json, catalogue/SCHEMA.md and results/relecture_cibles_divergentes.json."))
    page("Scope", "What the catalogue and Calc establish",
        p("A substitution provision was identified for {publication[substitution]} references, without establishing exact replacements. The legal timeline remains reserved for {publication[reserves_297]} entries. Calc has {publication[calc]} declarations, separate from Lint ({publication[lint]}). The catalogue contains {publication[catalogue_distincts]} distinct statements. None determines tax liability."),
        p("A substitution provision does not establish a match at subdivision level. Check the instrument, legal effective date and transitional rules."),
        p("The project AI’s documentary check found {publication[conforme_ia]} conforming records, {publication[ecarts_ia]} discrepancies and {publication[indetermine_ia]} unresolved. This is separate from the human review, which is still pending."),
        p("The historical sample and the submitted sample are preserved without edits. The proposed threshold requires both documentary accuracy and a reasoned classification, with discrepancies and unresolved findings kept in the denominator."),
        p("The archived keys allow the typing scores to be reproduced, but the rules concerned cannot be reused in a blind check."),
        doc.relecture(True))
    page("Method and proof", "From a citation to a checkable claim",
        intro("The snapshot covers {articles} articles and {renvois} cross-references. The dated report counts {f[confirmes]} confirmations out of {f[candidats]} candidates before review."),
        h("How the checks work"),
        p("The version interval includes its start and excludes its end. The program infers the target code. In {cat[accords_divergents]} cases the XML check passed even though the DILA link pointed to another text."),
        p("The review moved {cat[reclasses]} records from REF to HIE for references from an annex to the CGI. It excluded a valid reference to an order, a percentage read as an article number, the misread “I bis” in CGI article {lecture[source]} II and a historical reference in article {derogation[source]} II. The latter remains in the {e[n]}-record review sample alongside {e[maintenus]} retained findings."),
        h("What the Lean kernel checks"),
        p("Each theorem checks the source interval and index entry. For {lecture[id]}, the target interval covers the source start date and the observation date. For {derogation[id]}, Lean checks that both endpoints of {derogation[annee]} fall within the supplied interval from {derogation[debut_cible]} to {derogation[fin_cible]} (exclusive). The other exclusions check only the source. Remaining REF and HIE proofs test target absence. TMP compares dates. LOG checks descending letters, a present start and a missing endpoint."),
        doc.code("import CgiLean\n#print axioms {ref[theoreme]}"),
        p("The main project has {r[theoremes]} theorems, including {cat[theoremes]} catalogue checks. The dated Lean project lists {l[preuves][total]} cases in proved.csv. They include {f[confirmes_prouves]} of the {f[confirmes]} confirmed findings and {l[preuves][incertain]}, marked “incertain” (uncertain). The other {l[preuves][lectures]} confirmations rely on a reading (basis=reading). The lean_theorem column in confirmed.csv is blank. Match id in catalogue/defauts.csv to find theoreme and fichier_lean in the main project."),
        cadre("The audit checks {r[temoins]} witnesses and a separate check covers {r[catalogue]} catalogue theorems. All {r[intacts]} controls passed and all {r[alteres]} altered examples failed. Lean cannot validate the extraction or establish legislative intent."),
        src("Evidence · {ref[fichier_lean]}, tools/note/verification.json and results/mutation_results.json."))
    page("Rule classification", "How often do two readings agree?",
        intro("Strict agreement was about {synth[bas]} to {synth[haut]}%, below the {synth[objectif]}% target."),
        p("The {regles} rules comprise {principales} main rules, {elements} enumeration items and {baremes} table rows automatically labelled “bareme” outside the guide. Both samples of {v[n]} came from the {directes} main rules read directly in the CGI and its annexes. The other {autres} main rules were excluded."),
        p("A language model saw the guide and context, with v{a[guide]} labels hidden. Strict agreement requires matching primary labels. Compatible agreement allows an alternative."),
        accords_recents(c["controles"], True),
        h("How the samples were drawn"),
        p("Each draw excluded earlier samples. {releve} reports no proposed changes to the v{v[version]} sample. The archived keys allow the typing scores to be reproduced, but those rules cannot be used in a future blind check."),
        tableau([15, 26, 17, 22, 20], ["Round", "Seed", "CGI", "Annexes", "Articles"],
                [[f'v{x["version"]}', x["graine"], x["groupes"]["CGI"]["n"],
                  x["groupes"]["annexes"]["n"], x["articles"]] for x in c["controles"]["tirages"]]),
        p("Pooled strict agreement · {cumul} ({pct_cumul}, {t[niveau]}% Wilson interval of {ic_cumul}, half-width about {marge_cumul} percentage points). The margin of about ± {synth[marge]} percentage points is the rounded mean half-width of the two separate strict intervals. No gain is proven for v{v[guide]}, which has not been adopted."),
        cadre("Both tools come from the same model family and may share errors. Quotas and clustering by article limit generalisation. The share of anomalies the detector misses is unknown."),
        h("Reproduction and next steps"),
        doc.code("lake build\nbash tools/audit.sh && bash tools/mutation.sh\nbash tools/note/construire.sh"))
    doc.annexes(True)
    return doc.pages


def fiche(r, verdict=None, *, cible_incertaine=False):
    reserve = ("Contrôle externe sur Légifrance en attente" if verdict is None else
               "Contrôle sur Légifrance · " + verdict)
    source = f'Source · {CODES[r["code"]]} {r["article_source"]}'
    if r["classe"] == "TMP":
        cible = "Échéance dans la source · " + date_fr(r["cible"])
    elif r["classe"] == "LOG":
        cible = f'Départ · {CODES[r["code_cible"]]} {r["cible"].split(" à ")[0]}'
    else:
        libelle = "Cible à vérifier" if cible_incertaine else "Cible"
        cible = f'{libelle} · {CODES[r["code_cible"]]} {r["cible"]}'
    return "\n".join(("<article>", balise("h2", r["id"]),
            balise("p", STATUTS[r["statut"]], "statut"),
            '<p class="liens">' + lien(r["url_source"], source) + " " +
            lien(r["url_cible"] or r["url_source"], cible) + "</p>",
            balise("p", r["passage"], "extrait"),
            balise("p", "Explication · brouillon, à relire", "brouillon"),
            balise("p", r["explication"], "explication"),
            balise("p", f'{r["fichier_lean"]} · {r["theoreme"]}', "preuve"),
            balise("p", reserve + " · Espace de relecture", "reserve"),
            '<p class="choix">' + "".join(
                f'<label><input type="radio" name="{r["id"]}" value="{lib}"> {lib}</label>'
                for lib in ("Conforme", "Douteux", "Faux")) + "</p>", "</article>"))


def echantillon(c):
    doc = Edition(c)
    p, h = doc.bloc, doc.h
    e = c["echantillon"]
    doc.page("Mode d’emploi", "Relire {e[n]} fiches en {e[minutes]} minutes",
        doc.intro("Au {date}, le catalogue compte {cat[n]} fiches, dont {cat[maintenus]} retenues, {s[ecarte]} écartées et {s[corrige_depuis]} corrigées. L’échantillon conserve {e[maintenus]} fiches retenues et {derogation[id]}, écartée après sélection."),
        repartition(e),
        doc.reserves(),
        doc.source("{parent} · {ref_incertaine[description]}"),
        doc.source("LOG · Le lien vise le début de la plage. TMP · Il vise la source de l’échéance. Date future · Fin de la version source ou début de la version cible."),
        p("Comparer le passage à la cible. Motiver son choix entre « conforme », « douteux » si la lecture est ambiguë et « faux » en cas de contradiction."),
        p("Pour {publication[substitution]} occurrences, une clause de substitution est repérée, sans équivalence certaine de subdivision. Le calendrier du CGI est en réserve pour {publication[reserves_297]} fiches."),
        p("Calc : {publication[calc]} déclarations distinctes de Lint ({publication[lint]}). Le catalogue a {publication[catalogue_distincts]} énoncés distincts. Ces modèles ne liquident pas l’impôt."),
        h("Accord sur le typage des règles"),
        doc.typage(),
        doc.source("Textes · DILA, LEGI, {l[licence]}. Échantillon sans représentativité statistique revendiquée."),
        doc.relecture())
    verdicts = {r["id"]: r["verdict"] for r in c["externe"]["controles"]} if c["externe"] else {}
    for i in range(0, e["n"], 2):
        doc.pages.append(("Fiches de relecture", [
            fiche(r, verdicts.get(r["id"]), cible_incertaine=r["id"] == doc.valeurs["parent"])
            for r in e["fiches"][i:i+2]]))
    return doc.pages


def documents(c):
    return {"note/NOTE-METHODOLOGIQUE": dict(lang="fr", titre="Note méthodologique", pages=note(c)),
            "note/METHODOLOGY-SUMMARY": dict(lang="en", titre="Methodology summary", pages=anglais(c)),
            f'echantillon/ECHANTILLON-{c["echantillon"]["n"]}': dict(
                lang="fr", titre="Échantillon de relecture", pages=echantillon(c))}


def rendre(nom, doc, c):
    style = Path(__file__).with_name("style.css").read_text(encoding="utf-8")
    titre, pages = doc["titre"], doc["pages"]
    numeration = c["pages"][nom]
    contenu = [f'<!doctype html>\n<html lang="{doc["lang"]}"><head><meta charset="utf-8">',
        '<meta name="viewport" content="width=device-width, initial-scale=1">',
        f'<title>CGI Lean · {titre}</title><style>\n{style}</style></head><body>']
    for numero, (_, blocs) in zip(numeration, pages, strict=True):
        contenu.extend(['<section class="page">', f'<header><b>CGI Lean · {c["publication"]["version"]}</b><span>{titre}</span></header>',
            '<main>', *blocs, '</main>',
            f'<footer><span>DILA · LEGI · {c["legi"]["instant"]}</span><b>{numero} / {len(pages)}</b></footer>',
            '</section>'])
    return "\n".join(contenu + ["</body></html>", ""])
