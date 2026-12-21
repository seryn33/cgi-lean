"""Contrôle v29 uniquement dans une copie minimale, sur des textes inventés."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
CODES = "TX AS EX RD FG OB DL PR SA DF RV RT CD EF NR"
ARCHIVES = "12 13 15 16 17 18 19 20 22 23b 24 25 26 27 28".split()


class ControleV29(unittest.TestCase):
    version = 29
    guide = 6
    archives = ARCHIVES
    fichiers = ("rules_direct.py", "rules_control_v29.py", "rules_archives_l4.py")
    references = {"76": "OB"}

    def setUp(self):
        tmp = tempfile.TemporaryDirectory(dir=ROOT)
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.data = self.root / "data"
        self.data.mkdir()
        (self.root / "tools").mkdir()
        for name in self.fichiers:
            shutil.copyfile(ROOT / "tools" / name, self.root / "tools" / name)
        self.source = self.data / f"rules_reading_guide_v{self.guide}.txt"
        self.copie = f"GUIDE_v{self.guide}.txt"
        self.source.write_text("Guide fictif\n" + CODES)
        articles = []

        def fixture(i, code, body, quote):
            stem = f"privé-{i}"
            articles.append(dict(code=code, stem=stem, body=body))
            para = body.splitlines()[-1]
            return dict(n=i, code=code, stem=stem, article=str(i), quote=quote,
                        unit=len(body.splitlines()) - 1, start=para.index(quote),
                        carries_rule=True, read_kind="taux", also="condition",
                        predicted_v5="obligation", reader="secret", predicted_v8="XX")

        def records(name, rows):
            (self.data / f"rules_reading_direct_{name}.jsonl").write_text(
                "".join(json.dumps(r) + "\n" for r in rows))

        # 60 clés par archive. Les 75 lots ont chacun une clé inédite.
        for lot in range(1, 76):
            code = "cgi" if lot > 14 else f"an{1 + lot % 4}"
            quote = f"Le texte inventé porte le numéro {lot}."
            body = quote
            if lot == 1:
                body = "Phrase de base.\nIl en est de même ici.\nIl en va de même là.\n" + quote
            if lot == 2:
                body = "Classement :\nTitres | Valeurs\n|\nCode 5\nCatégorie fictive\n|\n" + quote
            if lot == 3:
                body = "Sont retenus :\n1° Les cas suivants :\na) Le matin ;\nb) " + quote
            rows = [fixture(lot, code, body, quote)]
            if lot <= len(self.archives):
                prior = [fixture(1000 + lot * 60 + j, code, "Ancienne citation.", "Ancienne citation.")
                         for j in range(60)]
                folder = self.root / ("work_l4v" + self.archives[lot - 1])
                folder.mkdir()
                (folder / "correspondance_rang_regle.json").write_text(json.dumps(dict(regles=prior)))
                rows.extend(prior)
            records(f"lot{lot:02}", rows)
        ref = fixture(76, "an1", "Texte court.", "Texte court.")
        records("blind3_ref", [ref])
        records("v29_ref", [dict(ref, read_kind="obligation")])
        (self.data / "corpus.json").write_text(json.dumps(dict(articles=articles)))

    def cli(self, *args, ok=True, stdin=None):
        p = subprocess.run([sys.executable, "-B", f"tools/rules_control_v{self.version}.py", *args],
                           cwd=self.root, text=True, input=stdin, capture_output=True)
        self.assertEqual(p.returncode == 0, ok, (p.returncode, p.stderr))
        return p.stdout

    def draw(self, directory="enonce", private="map.json", **kwargs):
        return self.cli("draw", "--seed", "7", "--enonce", directory, "--map", private, **kwargs)

    def test_blind_and_reproducible(self):
        self.assertEqual(self.draw(), "")
        stdout = self.draw("copie", "-")
        self.assertEqual(stdout, (self.root / "map.json").read_text())
        mapping = json.loads(stdout)
        self.assertEqual(mapping["composition"], {"CGI": 45, "annexes": 15})
        self.assertEqual(mapping["eligibles"], 76)
        self.assertEqual(len({d["stem"] for d in mapping["regles"]}), 60)
        self.assertTrue(all(int(d["article"]) <= 76 for d in mapping["regles"]))
        self.assertNotRegex(stdout, "taux|obligation|read_kind|predicted|secret")
        folder = self.root / "enonce"
        self.assertEqual({p.name for p in folder.iterdir()}, {
            "pages_p00.txt", "pages_p01.txt", "pages_p02.txt",
            "CONSIGNES.txt", "FORMAT_REPONSE.txt", self.copie})
        self.assertEqual((folder / self.copie).read_bytes(), self.source.read_bytes())
        self.assertIn(self.copie, (folder / "CONSIGNES.txt").read_text())
        self.assertIn(f"v{self.version}-reponses.txt", (folder / "FORMAT_REPONSE.txt").read_text())
        for p in folder.iterdir():
            self.assertEqual(p.read_bytes(), (self.root / "copie" / p.name).read_bytes())
            if p.name != self.copie:
                self.assertNotRegex(p.read_text(), r"\b(" + "|".join(CODES.split()) + r")\b")
                self.assertNotRegex(p.read_text(), "privé|secret|taux|obligation|condition|Ancienne")
        pages = "".join(p.read_text() for p in sorted(folder.glob("pages*")))
        lines = pages.splitlines()
        self.assertEqual(len(lines), 60)
        for rank, (line, entry) in enumerate(zip(lines, mapping["regles"])):
            self.assertEqual(line.split("|")[:2], [str(rank), entry["article"]])
            self.assertEqual(line.count("⟦citation⟧"), 1)
            self.assertEqual(line.count("|"), 2)
        for context in ("Phrase de base.", "Classement", "Titres", "Catégorie fictive",
                        "Sont retenus", "Les cas suivants"):
            self.assertIn(context, pages)
        self.assertNotIn(" : |]", pages)
        self.assertIn("Titres │ Valeurs", pages)

        # Changer toutes les étiquettes du dépôt synthétique doit laisser
        # le matériel remis au lecteur strictement identique.
        for p in self.data.glob("*.jsonl"):
            p.write_text(p.read_text().replace("taux", "effet").replace("obligation", "delai"))
        other = self.draw("aveugle", "-")
        self.assertNotEqual(stdout, other)
        for p in folder.iterdir():
            self.assertEqual(p.read_bytes(), (self.root / "aveugle" / p.name).read_bytes())

    def test_separation(self):
        self.draw(private="enonce/secret.json", ok=False)
        self.assertFalse((self.root / "enonce").exists())
        (self.root / "enonce").mkdir()
        (self.root / "lien").symlink_to(self.root / "enonce")
        self.draw(private="lien/secret.json", ok=False)
        self.draw()
        self.assertEqual((self.root / "map.json").stat().st_mode & 0o777, 0o600)
        self.draw(private="autre.json", ok=False)
        self.draw(directory="autre", ok=False)
        self.assertFalse((self.root / "autre.json").exists())
        self.assertFalse((self.root / "autre").exists())

    def test_measure(self):
        self.draw()
        private = (self.root / "map.json").read_text()
        entries = json.loads(private)["regles"]
        answers = []
        for start in range(0, 60, 10):
            articles = [r["article"] for r in entries[start:start + 10]]
            anchors = [a + "@" + ("Texte court." if a == "76" else "Le texte inventé porte")
                       for a in (articles[0], articles[5], articles[9])]
            codes = [self.references.get(a, "TX") for a in articles]
            if start == 0:
                codes[0] = "AS~" + codes[0]
                codes[1] = "NR"
            answers.append(f"{start} " + " / ".join(anchors) + ": " + " ".join(codes))
        text = "\n".join(answers) + "\n"
        response = self.root / "reponses"
        args = ("measure", "--map", "-", "--reponses", "reponses", "--out", "score")
        for bad in (text.replace("@", "@faux ", 1), text.replace("AS~", "ZZ~"),
                    text.replace("\n10 ", "\n0 "), text + answers[0]):
            response.write_text(bad)
            self.cli(*args, stdin=private, ok=False)
            self.assertFalse((self.root / "score").exists())
        response.write_text(text)
        tampered = json.loads(private)
        tampered["regles"][0]["rang"] = 1
        self.cli(*args, stdin=json.dumps(tampered), ok=False)
        self.assertEqual(self.cli(*args, stdin=private), "")
        self.cli("measure", "--map", "map.json", "--reponses", "reponses", "--out", "copie")
        self.assertEqual((self.root / "score").read_bytes(), (self.root / "copie").read_bytes())
        score = json.loads((self.root / "score").read_text())
        self.assertEqual(score["accord_global"], dict(k=58, n=60, taux=.967, ic95=[.886, .991]))
        self.assertEqual(score["accord_compatible"]["k"], 59)
        self.assertEqual([r["rang"] for r in score["desaccords"]], [0, 1])
        self.assertEqual(sum(group["k"] for group in score["par_groupe"].values()), 58)
        self.assertEqual(sum(group["compatible"] for group in score["par_groupe"].values()), 59)
        self.cli(*args, stdin=private, ok=False)
        self.source.write_text("modifié")
        self.cli(*args[:-1], "nouveau", stdin=private, ok=False)
        self.assertFalse((self.root / "nouveau").exists())


if __name__ == "__main__":
    unittest.main()
