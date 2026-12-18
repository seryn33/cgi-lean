"""Croiser les éditions publiées avec le même relevé LEGI, hors ligne."""
import contextlib
import csv
from datetime import date
import io
import json
from pathlib import Path
import re
import tempfile
import unittest
from unittest.mock import patch

from tools import reconstruire
from tools.note import chiffres, editions, empreintes, produire
from tools.publication import chiffres as publication

ROOT = publication.ROOT
VERSION = "1.0.0-rc9"


class CoherencePublication(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.note = chiffres.lire(chiffres.JSON)
        cls.fin = publication.lire(publication.LOT / "bilan.json")["final"]
        cls.catalogue = publication.lire(ROOT / "catalogue/defauts.json")

    def test_citation(self):
        cff = (ROOT / "CITATION.cff").read_text(encoding="utf-8")
        # Champs scalaires sur une ligne, avec une seule occurrence par clé.
        fin = self.fin
        jour = date.fromisoformat(fin["fraicheur"][:10])
        retenus = self.note["catalogue"]["maintenus"]
        ecartes = sum(r["statut"] == "ecarte" for r in self.catalogue)
        resume = (f"Au {jour}, le bilan LEGI de CGI Lean confirme {fin['confirmes']} signalements "
                  f"sur {fin['candidats']} candidats. Le catalogue retient {retenus} constats documentaires, sans validation juridique.")
        for cle, valeur in (("version", VERSION), ("license", "Apache-2.0"), ("abstract", resume)):
            self.assertEqual(re.findall(rf"^(?:# )?{cle}:(.*)$", cff, re.M), [f' "{valeur}"'], cle)
        self.assertRegex(cff, r"(?m)^message: .*Licence Ouverte Etalab 2\.0")
        dates = re.findall(r"^(?:# )?date-released:.*$", cff, re.M)
        self.assertEqual(len(dates), 1)
        if dates[0] != "# date-released: AAAA-MM-JJ":
            self.assertRegex(dates[0], r"^date-released: \d{4}-\d{2}-\d{2}$")
            date.fromisoformat(dates[0].split()[1])

    def test_readme(self):
        for nom, fr in (("README.md", True), ("README.en.md", False)):
            with self.subTest(nom=nom):
                texte = (ROOT / nom).read_text(encoding="utf-8")
                self.assertIn(f"*CGI Lean*, version {VERSION}.", texte)
                self.assertIn("](CITATION.cff)", texte)
                for nom_champ in ("lean_theorem", "id", "theoreme", "fichier_lean"):
                    self.assertIn(f"`{nom_champ}`", texte)
                self.assertIn("](results/relecture_cibles_divergentes.json)", texte)
                self.assertEqual(texte, publication.remplacer(texte, "chiffres", publication.chiffres(fr)))
                self.assertEqual(texte, publication.remplacer(texte, "relecture", publication.relecture(fr)))

    def test_licences(self):
        publication.verifier_licences()
        self.assertIn("Apache License", (ROOT / "LICENSE").read_text())
        for chemin in ("LICENSE-DATA", "docs/publication/licences/option-b/LICENSE-DATA"):
            licence = (ROOT / chemin).read_text(encoding="utf-8")
            self.assertIn("Licence Ouverte / Open Licence, version 2.0 (Etalab)", licence)
            self.assertIn("https://www.data.gouv.fr/pages/legal/licences/etalab-2-0", licence)
        self.assertIn("DILA, Licence Ouverte 2.0", (ROOT / "NOTICE").read_text())
        for nom, fr in (("README.md", True), ("README.en.md", False)):
            texte = (ROOT / nom).read_text(encoding="utf-8")
            self.assertEqual(texte, publication.remplacer(texte, "licence", publication.licence(fr)))
        publication.verifier_licences_editions()
        journal = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
        self.assertIn("](LICENSE)", journal)
        self.assertIn("](LICENSE-DATA)", journal)
        self.assertNotRegex(journal, r"(?i)licence[^.<>]{0,40}en attente")

    def test_export_licences(self):
        # Exercer la sélection sans toucher à la paire de la copie de travail avant diffusion.
        with tempfile.TemporaryDirectory(dir=ROOT / "tests") as dossier:
            racine = Path(dossier)
            for nom in ("README.md", "README.en.md"):
                (racine / nom).write_bytes((ROOT / nom).read_bytes())
            with patch.object(publication, "ROOT", racine), contextlib.redirect_stdout(io.StringIO()):
                with patch("sys.argv", ["chiffres.py", "--licence", "B"]):
                    publication.main()
                publication.verifier_licences()
                for nom, fr in (("README.md", True), ("README.en.md", False)):
                    texte = (racine / nom).read_text(encoding="utf-8")
                    self.assertIn(publication.licence(fr), texte)
                    self.assertNotRegex(texte, r"Choix en attente|Decision pending|PolyForm|BY-NC")
                with patch("sys.argv", ["chiffres.py", "--licence", "A"]), contextlib.redirect_stderr(io.StringIO()):
                    with self.assertRaises(SystemExit) as refus:
                        publication.main()
                    self.assertNotEqual(refus.exception.code, 0)
                publication.verifier_licences()
                for nom in publication.FICHIERS:
                    with self.subTest(fichier=nom):
                        fichier = racine / nom
                        original = fichier.read_bytes()
                        fichier.write_text("Paire incorrecte")
                        with self.assertRaisesRegex(ValueError, "option B"):
                            publication.verifier_licences()
                        fichier.write_bytes(original)

    def test_licence_en_attente_refusee_dans_les_editions(self):
        for phrase in ("Licence en attente de validation.", "Project licence decision pending."):
            with self.subTest(mention=phrase), patch.object(Path, "read_text", return_value="LICENSE LICENSE-DATA " + phrase):
                with self.assertRaisesRegex(ValueError, "mentions de licence"):
                    publication.verifier_licences_editions()

    def test_demarrage(self):
        mesures = publication.lire(ROOT / "docs/publication/DEMARRAGE.json")
        commandes = mesures["commandes"]
        self.assertEqual(set(commandes), {"article", "compteurs", "preuve", "legi"})
        for essai in commandes.values():
            self.assertEqual(essai["code"], 0)
            self.assertGreater(essai["secondes"], 0)
            self.assertGreaterEqual(essai["pic_delta_Kio"], essai["apres_delta_Kio"])
        f = publication.fiche_exemple()
        self.assertEqual(f["statut"], "actif")
        self.assertEqual(f["code"], "an2")
        self.assertEqual(f["code_cible"], "cgi")
        self.assertIn(f["theoreme"], (ROOT / "examples/preuve.txt").read_text(encoding="utf-8"))
        historiques = [r for r in self.catalogue if r["id"].startswith("REF-") and r["classe"] == "HIE"]
        self.assertEqual(len(historiques), 8)
        identifiant = "REF-01-0128"
        self.assertIn(identifiant, [r["id"] for r in historiques])
        self.assertIn(identifiant, (ROOT / "examples/article.txt").read_text(encoding="utf-8"))
        for fr, accueil, guide in ((True, "README.md", "DEMARRAGE.md"),
                                   (False, "README.en.md", "GETTING-STARTED.md")):
            with self.subTest(guide=guide):
                texte = (ROOT / "docs" / guide).read_text(encoding="utf-8")
                readme = (ROOT / accueil).read_text(encoding="utf-8")
                self.assertIn(f"](docs/{guide})", readme)
                self.assertEqual(readme, publication.remplacer(readme, "citation", publication.exemple_citation(fr)))
                self.assertEqual(texte, publication.remplacer(texte, "mesures", publication.mesures_demarrage(fr)))
                for valeur in (f["article_source"], f["cible"], f["id"]):
                    self.assertIn(valeur, readme)
                    self.assertIn(valeur, texte)
                blocs = re.findall(r"^`{3}sh\n(.*?)^`{3}$", texte, re.M | re.S)
                self.assertEqual("".join(blocs).splitlines(), [m["commande"] for m in commandes.values()])
                self.assertIn(commandes["legi"]["commande"], readme)
                # Vérifier les exemples de notation avant de contrôler les autres nombres.
                prose = publication.remplacer(texte, "mesures", "")
                self.assertIn(identifiant, prose)
                self.assertIn("sorryAx", prose)
                for exemple in ("29990101", "R80-B-14", "R*80 B-14", 'python3 examples/article.py lpf "R*80 B-14"'):
                    self.assertIn(f"`{exemple}`", prose)
                    prose = prose.replace(f"`{exemple}`", "")
                for valeur in (*blocs, identifiant, f["id"], f["article_source"], f["cible"], "SHA-256",
                               "Python 3.11", "26 Gio", "25 Gio", "26 GiB", "25 GiB", "ARCHIVES.sha256"):
                    prose = prose.replace(valeur, "")
                glossaire = (ROOT / "docs/GLOSSAIRE.md").read_text(encoding="utf-8") if fr else texte
                dates, = (l for l in glossaire.splitlines() if "`statut = vigueur_differee`" in l)
                differees = [r for r in self.catalogue if r["statut"] == "vigueur_differee"]
                debuts = sum(r["debut_futur"] is not None for r in differees)
                fins_seules = sum(bool(r["fin_source"]) and r["objet_futur"] is None
                                  and r["debut_futur"] is None for r in differees)
                self.assertEqual(list(map(int, re.findall(r"\d+", dates))),
                                 [len(differees), debuts, fins_seules])
                self.assertNotRegex(prose.replace(dates, ""), r"\d")
                termes = re.findall(r"^- .*?\*\*(.*?)\*\*", glossaire, re.M)
                self.assertLessEqual(len(termes), 15)
                requis = ({"renvoi", "version", "date future", "typage", "preuve lean"} if fr else
                          {"cross-reference", "version", "future date", "rule typing", "lean proof"})
                self.assertTrue(requis <= {t.lower() for t in termes})

    def test_deux_mesures_dans_chaque_document(self):
        journal = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
        self.assertEqual(journal, publication.remplacer(journal, "rc7", publication.journal()))
        self.assertIn(f"## {VERSION}\n", journal)
        entree = publication.journal()
        for mention in ("REF-01-0024", "agent IA du projet", "2010-1657", "sans lien LEGI explicite",
                        "261 constats sont retenus", "208 actifs", "4 faux positifs écartés"):
            self.assertIn(mention, entree)
        self.assertEqual(self.note["publication"]["version"], VERSION)
        self.assertNotRegex(journal, r"(?i)premier|\u2014")
        self.assertEqual(empreintes.LISTE.read_bytes(), empreintes.manifeste())
        documents = ["README.md", "README.en.md", "CHANGELOG.md",
                     *(f"docs/{titre}.html" for titre in empreintes.TITRES)]
        if (ROOT / "tools/publication/inventaire.py").is_file():
            documents.append("docs/publication/CHECKLIST-GO-NOGO.html")
            fiche = (ROOT / documents[-1]).read_text(encoding="utf-8")
            self.assertIn(f"cgi-lean-{VERSION}-optionB.tar.gz", fiche)
            self.assertNotIn("optionA", fiche)
            self.assertNotIn('name="licence"', fiche)
            for mention in ("Option B retenue le 16/12/2026", "Apache-2.0", "Licence Ouverte Etalab 2.0"):
                self.assertIn(mention, fiche)
        synthese = self.note["controles"]["synthese"]
        for nom in documents:
            with self.subTest(document=nom):
                texte = (ROOT / nom).read_text(encoding="utf-8")
                if nom.endswith(".html"):
                    lecture = produire.Lecture()
                    lecture.feed(texte)
                    texte = " ".join(lecture.fragments)
                en = nom == "README.en.md" or "SUMMARY" in nom
                for ligne in self.note["controles"]["historique"][-2:]:
                    self.assertIn(f'v{ligne["version"]}', texte)
                    self.assertIn(f'v{ligne["guide"]}', texte)
                    self.assertIn(editions.ratio(ligne), texte)
                    self.assertIn(editions.taux(ligne["strict"]["pct"], en), texte)
                    intervalle = editions.plage(ligne["strict"], en)
                    if not en and intervalle not in texte:
                        intervalle = intervalle.replace(" % à ", " à ")
                    self.assertIn(intervalle, texte)
                self.assertIn("Wilson", texte)
                bas, haut = synthese["bas"], synthese["haut"]
                self.assertIn(f"about {bas} to {haut}%" if en else f"environ {bas} à {haut} %", texte)
                self.assertIn("same model family" if en else "même famille de modèles", texte)
                self.assertIn(f'{synthese["marge"]} percentage points' if en else f'± {synthese["marge"]} points', texte)
                self.assertRegex(texte, r"does not adopt v8|not been adopted" if en else
                                 r"v8(?:,| n’est pas| non) (?:non )?intégré")
                self.assertIn(f'{synthese["objectif"]}' + ("%" if en else " %"), texte)

    def test_empreintes_sans_archives_legi(self):
        manifeste = publication.lire(publication.LOT / "archives.json")["archives"]
        self.assertEqual({p.as_posix(): h for p, h in reconstruire.entrees(reconstruire.ARCHIVES).items()},
                         {("increments/" if i else "") + x["nom"]: x["sha256"]
                          for i, x in enumerate(manifeste)})
        a, b = reconstruire.REFERENCES
        self.assertEqual(a.read_bytes(), b.read_bytes())
        attendus = reconstruire.references_fraicheur()
        page = reconstruire.PAGE_BILAN
        self.assertEqual(reconstruire.entrees(reconstruire.BILAN), {page: attendus[page]})
        lots = [(ROOT / "results", attendus, 238),
                (ROOT / "results", reconstruire.entrees(reconstruire.CONTROLES), 4),
                (ROOT, reconstruire.references_catalogue(ROOT), 6)]
        for base, fichiers, total in lots:
            self.assertEqual(len(fichiers), total)
            for chemin, attendu in fichiers.items():
                self.assertEqual(reconstruire.sha(base / chemin), attendu, str(chemin))

    def test_catalogue_et_selection(self):
        cat = self.note["catalogue"]
        self.assertEqual(cat["n"], len(self.catalogue))
        self.assertEqual(cat["n"], self.note["lean"]["catalogue"])
        self.assertEqual(cat["maintenus"] + cat["statuts"]["ecarte"], self.fin["confirmes"])
        self.assertEqual(cat["maintenus"], 261)
        self.assertEqual(cat["statuts"], dict(actif=208, vigueur_differee=53, corrige_depuis=8, ecarte=4))
        self.assertEqual(cat["classes"], dict(REF=127, HIE=142, TMP=3, LOG=1))
        self.assertEqual(self.note["lean"]["theoremes"], 944)
        self.assertEqual(cat["reclasses"], 8)
        self.assertEqual((cat["fin_source"], cat["debut_cible"]), (42, 11))
        self.assertEqual(cat["statuts"]["actif"] + cat["statuts"]["vigueur_differee"],
                         cat["maintenus"])
        self.assertEqual({r["fraicheur"] for r in self.catalogue}, {self.fin["fraicheur"]})
        with (ROOT / "catalogue/defauts.csv").open(encoding="utf-8", newline="") as flux:
            for ligne, fiche in zip(csv.DictReader(flux), self.catalogue, strict=True):
                from tools.catalogue_csv import CHAMPS_CSV_JSON, lire_cells_csv
                attendu = {k: v if k in CHAMPS_CSV_JSON else v or "" for k, v in fiche.items()}
                ligne = lire_cells_csv(ligne)
                attendu["reserve"] = "true" if fiche["reserve"] else "false"
                self.assertEqual(ligne, attendu, fiche["id"])
        page = (ROOT / "catalogue/index.html").read_text(encoding="utf-8")
        self.assertIn(VERSION, page)
        bloc, = re.findall(r'<script id="data" type="application/json">(.*?)</script>', page, re.S)
        self.assertTrue(json.loads(bloc) == self.catalogue, "Catalogue HTML différent du JSON")

        with chiffres.SELECTION.open(encoding="utf-8", newline="") as flux:
            ids = [r["id"] for r in csv.DictReader(flux)]
        selection = self.note["echantillon"]
        self.assertEqual(selection["n"], len(set(ids)))
        self.assertEqual(selection["n"], 30)
        self.assertEqual([r["id"] for r in selection["fiches"]], ids)
        self.assertEqual(ids[1], "REF-01-0024")
        self.assertEqual(selection["statuts"], dict(actif=26, vigueur_differee=3, ecarte=1))
        self.assertEqual(selection["maintenus"], 29)
        self.assertEqual(selection["fiches"][1]["statut"], "ecarte")
        self.assertFalse(selection["fiches"][1]["reserve"])
        index = {r["id"]: r for r in self.catalogue}
        for fiche in selection["fiches"]:
            source = index[fiche["id"]]
            self.assertEqual({k: fiche[k] for k in source}, source, fiche["id"])

    def test_reserves_du_catalogue(self):
        incertain = "REF-01-0165"
        versions = ["REF-01-0060"]
        ecarte = "REF-01-0059"
        self.assertEqual(self.note["catalogue"]["reserves"],
                         {"texte_incertain": incertain, "versions_introuvables": versions})
        index = {r["id"]: r for r in self.catalogue}
        self.assertEqual({i for i, r in index.items() if r["reserve"]}, {incertain, *versions, "HIE-01-0127", "HIE-01-0128"})
        self.assertIn("texte visé reste indéterminé", index[incertain]["description"])
        for ident in versions:
            self.assertIn("version citée par la DILA reste introuvable", index[ident]["description"])
        # L’égalité intégrale du CSV et des données de la page avec le JSON est vérifiée ci-dessus.
        self.assertEqual(index[incertain]["statut"], "actif")
        self.assertEqual(index[versions[0]]["statut"], "vigueur_differee")
        self.assertEqual(index[ecarte]["statut"], "ecarte")
        for nom in ("README.md", "README.en.md", "catalogue/SCHEMA.md",
                    *(f"docs/{titre}.html" for titre in empreintes.TITRES)):
            texte = (ROOT / nom).read_text(encoding="utf-8")
            for valeur in (incertain, *versions, ecarte, index[ecarte]["cible"], "REF-01-0024", "1609 bis"):
                self.assertIn(valeur, texte, nom)
            if nom.endswith(".html"):
                version_attendue = "1.0.0-rc7base" if "echantillon/" in nom else VERSION
                self.assertIn(version_attendue, texte, nom)
                self.assertTrue(any(all(i in p for i in [incertain, *versions, ecarte])
                                    for p in re.findall(r"<p>(.*?)</p>", texte)), nom)
        extrait = (ROOT / "docs/echantillon/ECHANTILLON-30.html").read_text(encoding="utf-8")
        articles = dict(re.findall(r"<article>\s*<h2>(.*?)</h2>(.*?)</article>", extrait, re.S))
        self.assertEqual(set(articles).intersection([incertain, *versions, ecarte]), {incertain})
        self.assertIn("Cible à vérifier", articles[incertain])
        empreintes.verifier_archives()
        self.assertIn("LEGIARTI000006327125", extrait)
        self.assertIn("Le lien vers l’article 2 de l’annexe IV désigne un candidat", index[incertain]["description"])
        for texte in ("responsable du traitement", "SIENA et FIU.net", "annexe IV est périmé",
                      "reste indéterminé", "en réserve"):
            self.assertIn(texte, articles[incertain])

    def test_population_du_typage(self):
        t = self.note["controles"]
        self.assertEqual(t["regles"], t["principales"] + t["elements"] + t["baremes_hors_grille"])
        self.assertEqual(t["principales"], t["lectures_directes"] + t["autres_principales"])
        for tirage in t["tirages"]:
            self.assertEqual(tirage["eligibles"] + tirage["exclus"], t["lectures_directes"])
        for nom, separateur in (("README.md", " "), ("README.en.md", ","),
                                ("docs/note/NOTE-METHODOLOGIQUE.html", " "),
                                ("docs/note/METHODOLOGY-SUMMARY.html", " ")):
            texte = (ROOT / nom).read_text(encoding="utf-8")
            for cle in ("regles", "principales", "elements", "baremes_hors_grille",
                        "lectures_directes", "autres_principales"):
                self.assertIn(f"{t[cle]:,}".replace(",", separateur), texte, nom)

    def test_accords_du_typage(self):
        # La note part de mesures agrégées, les README des désaccords individuels.
        recents = self.note["controles"]["historique"][-2:]
        self.assertEqual([(x["version"], x["guide"]) for x in recents], [(30, 7), (31, 8)])
        table = publication.lire(ROOT / "results/controles_aveugles.json")["par_version"]
        for ligne in recents:
            version = f'v{ligne["version"]}'
            controle = publication.lire(ROOT / f"results/rules_control_{version}.json")
            self.assertEqual(table[version]["guide"], f'v{ligne["guide"]}')
            for cle, champ in (("strict", "accord_global"), ("compatible", "accord_compatible")):
                score = ligne[cle]
                self.assertEqual((score["k"], ligne["n"]), (controle[champ]["k"], controle[champ]["n"]))
                self.assertEqual(score["k"], table[version][cle])
                self.assertEqual(round(score["pct"] / 100, 3), controle[champ]["taux"])
                self.assertEqual([round(x / 100, 3) for x in score["ic95"]], controle[champ]["ic95"])

    def test_note_et_editions(self):
        self.assertEqual(self.note["legi"]["final"], self.fin)
        calcul = chiffres.calculer()
        docs = editions.documents(calcul)
        calcul["pages"] = {nom: list(range(1, len(doc["pages"]) + 1)) for nom, doc in docs.items()}
        self.assertEqual(self.note.keys(), calcul.keys())
        for cle in calcul:
            with self.subTest(rubrique=cle):
                self.assertEqual(self.note[cle], calcul[cle])
        for nom, doc in docs.items():
            with self.subTest(edition=nom):
                if nom.startswith("echantillon/"):
                    empreintes.verifier_archives()
                    continue
                texte = (ROOT / "docs" / (nom + ".html")).read_text(encoding="utf-8")
                self.assertEqual(texte, editions.rendre(nom, doc, calcul))
