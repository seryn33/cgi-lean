"""Contrôles autonomes. Depuis la racine, python3 -B -m unittest tools.note.test_note."""
import csv
from html import escape
import re
import unittest

from tools.note import chiffres, editions, produire


class Publication(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.c = chiffres.lire(chiffres.JSON)
        cls.docs = editions.documents(cls.c)

    def test_chiffres_a_jour(self):
        actuels = chiffres.calculer()
        self.assertEqual(actuels, {k: v for k, v in self.c.items() if k != "pages"})

    def test_html_et_nombres(self):
        for nom, doc in self.docs.items():
            with self.subTest(nom=nom):
                texte = (chiffres.ROOT / "docs" / (nom + ".html")).read_text(encoding="utf-8")
                if nom.startswith("echantillon/"):
                    from tools.note.empreintes import verifier_archives
                    verifier_archives()
                    continue
                produire.verifier(texte, self.c)
                self.assertEqual(texte, editions.rendre(nom, doc, self.c))
                self.assertNotRegex(texte, r"<(?:script|iframe|img|link)\b|@import|url\(")
                self.assertEqual(texte.count("<footer><span>DILA · LEGI · " + self.c["legi"]["instant"]), len(doc["pages"]))

    def test_reserves_apres_relecture(self):
        cat = self.c["catalogue"]
        self.assertEqual(cat["reserves"], dict(texte_incertain="REF-01-0165",
                                              versions_introuvables=["REF-01-0060"]))
        self.assertEqual(cat["lecture"]["id"], "REF-01-0059")
        self.assertEqual(cat["lecture"]["cible"], "1594 I bis")
        self.assertEqual(cat["maintenus"], cat["statuts"]["actif"] + cat["statuts"]["vigueur_differee"])
        for nom, doc in self.docs.items():
            with self.subTest(nom=nom):
                texte = "".join(doc["pages"][0][1])
                for extrait in ("REF-01-0165", "REF-01-0060", "REF-01-0059", "1594 I bis",
                                "REF-01-0024", "1609 bis", "2010"):
                    self.assertIn(extrait, texte)

    def test_derogation_dans_la_selection_figee(self):
        e = self.c["echantillon"]
        self.assertEqual(e["statuts"], dict(actif=26, vigueur_differee=3, ecarte=1))
        self.assertEqual(e["maintenus"], 29)
        fiche, = [r for r in e["fiches"] if r["statut"] == "ecarte"]
        self.assertEqual(fiche["id"], "REF-01-0024")
        self.assertEqual(fiche, e["fiches"][1])
        self.assertFalse(fiche["reserve"])
        for extrait in ("2010", "01/01/2011", "sans lien LEGI explicite"):
            self.assertIn(extrait, fiche["explication"])
        for nom, doc in self.docs.items():
            texte = editions.rendre(nom, doc, self.c)
            self.assertIn("01/01/2011", texte)
            self.assertIn("explicit LEGI link" if doc["lang"] == "en" else "sans lien LEGI explicite", texte)
            if nom.startswith("note/"):
                self.assertIn("31/03/2000", texte)

    def test_chiffre_etranger_refuse(self):
        for nombre in ("987654321", "98 765 432", "97,2564", "v999998"):
            with self.assertRaisesRegex(ValueError, "hors chiffres"):
                produire.verifier(f"<p>{nombre}</p>", self.c)
        with self.assertRaisesRegex(ValueError, "littéral"):
            editions.remplir("La version v30", {})

    def test_effectifs_et_wilson(self):
        t = self.c["controles"]
        bas, haut = t["cumul_strict"]["ic95"]
        self.assertEqual(t["cumul_strict"]["affichage"]["demi_largeur"], f"{(haut - bas) / 2:.1f}")
        for ligne in t["historique"]:
            if ligne["source"].startswith("results/"):
                base = chiffres.lire(ligne["source"])
                self.assertEqual(ligne["strict"]["k"], base["accord_global"]["k"])
                self.assertEqual([round(x/100, 3) for x in ligne["strict"]["ic95"]],
                                 base["accord_global"]["ic95"])
        for ligne, tirage in zip(t["historique"][-2:], t["tirages"], strict=True):
            self.assertEqual(ligne["version"], tirage["version"])
            self.assertEqual(ligne["n"] - ligne["strict"]["k"], tirage["desaccords"])
            self.assertEqual(tirage["exclus"], sum(x["n"] for x in t["historique"]
                                                   if x["version"] < ligne["version"]))
            for nom, doc in self.docs.items():
                en = doc["lang"] == "en"
                texte = editions.rendre(nom, doc, self.c)
                self.assertIn(editions.ratio(ligne), texte)
                self.assertIn(editions.taux(ligne["strict"]["pct"], en), texte)
                self.assertIn(editions.plage(ligne["strict"], en), texte)
                if nom.startswith("note/"):
                    self.assertIn(editions.plage(ligne["compatible"], en), texte)
                    self.assertIn(editions.plage(t["cumul_strict"], en), texte)
        recents = t["historique"][-2:]
        self.assertEqual(t["cumul_strict"]["k"], sum(r["strict"]["k"] for r in recents))
        self.assertEqual(t["cumul_strict"]["affichage"]["accord"],
                         f'{t["cumul_strict"]["k"]}/{sum(r["n"] for r in recents)}')
        for score in chiffres.typage_scores(self.c):
            a, b = score["ic95"]
            self.assertEqual(score["affichage"]["ic95"], [f"{a:.1f}", f"{b:.1f}"])
            self.assertLessEqual(a, score["pct"])
            self.assertLessEqual(score["pct"], b)

    def test_limites_de_lecture(self):
        for nom, doc in self.docs.items():
            texte = editions.rendre(nom, doc, self.c)
            self.assertNotIn("01/01/2999", texte)
            if doc["lang"] == "en":
                self.assertIn("table rows automatically labelled", texte)
                self.assertIn("share of anomalies the detector misses is unknown", texte)
                self.assertIn("rounded mean half-width of the two separate strict intervals", texte)
                self.assertIn("half-width about 6.8", texte)
            else:
                self.assertIn("lignes de tableaux", texte)
                self.assertIn("fin non renseignée", texte)

    def test_relecture_externe(self):
        revue = self.c["externe"]
        for nom, doc in self.docs.items():
            en = doc["lang"] == "en"
            texte = editions.rendre(nom, doc, self.c)
            self.assertIn(f'{self.c["publication"]["seuil"]}/{self.c["echantillon"]["n"]}', texte)
            if revue is None:
                self.assertIn("Pending ·" if en else "En attente ·", texte)
                continue
            self.assertIn(f'{revue["conformes"]}/{self.c["echantillon"]["n"]}', texte)
            if nom.startswith("note/"):
                for r in revue["explications"]:
                    self.assertIn(escape(r["resume_en" if en else "texte_fr"], quote=False), texte)
                for r in revue["ecarts"]:
                    self.assertIn(escape(r["remarque"], quote=False), texte)
            else:
                for r in revue["controles"]:
                    self.assertIn("Contrôle sur Légifrance · " + r["verdict"], texte)

    def test_selection_sources_et_preuves(self):
        e = self.c["echantillon"]
        with chiffres.SELECTION.open(encoding="utf-8") as f:
            ids = [r["id"] for r in csv.DictReader(f)]
        self.assertEqual(len(ids), 30)
        self.assertEqual(ids, [r["id"] for r in e["fiches"]])
        nom, = [k for k in self.docs if k.startswith("echantillon/")]
        texte = editions.rendre(nom, self.docs[nom], self.c)
        self.assertEqual(texte.count("brouillon, à relire"), len(ids))
        self.assertEqual(texte.count('type="radio"'), len(ids)*3)
        for r in e["fiches"]:
            self.assertIn(r["extrait"], r["passage"])
            self.assertLessEqual(len(r["passage"].split()), 60)
            self.assertRegex(r["url_source"], r"^https://www\.legifrance\.gouv\.fr/codes/")
            self.assertIn(r["theoreme"], texte)
            self.assertEqual(texte.count(f'name="{r["id"]}"'), 3)
            phrases = re.findall(r"\.(?=\s+[A-ZÉÀÎÔ]|$)", r["explication"])
            self.assertIn(len(phrases), (2, 3, 4))


if __name__ == "__main__":
    unittest.main()
