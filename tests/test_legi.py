"""Contrôles de l'extraction à partir de petits XML indépendants de l'archive."""
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from tools import legi


class LegiTest(unittest.TestCase):
    def test_versions(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            root = base / "dossier é"
            root.mkdir()
            destination = base / "sortie.json"

            def article(ident, debut, num="L. 12", title="Livre des procédures fiscales"):
                path = root / f"LEGIARTI{ident}.xml"
                path.write_text(f"""<ARTICLE>
                    <META_COMMUN><ID>{ident}</ID></META_COMMUN>
                    <META_ARTICLE><NUM>{num}</NUM><ETAT>VIGUEUR</ETAT>
                    <DATE_DEBUT>{debut}</DATE_DEBUT><DATE_FIN>2050</DATE_FIN></META_ARTICLE>
                    <CONTEXTE><TEXTE><TITRE_TXT>{title}</TITRE_TXT></TEXTE></CONTEXTE>
                    <LIENS><LIEN typelien="CITATION" id="3">À <i>l'article</i> 3</LIEN></LIENS>
                    <BLOC_TEXTUEL><CONTENU> Écrit «<b>à</b>» &amp; "cité". </CONTENU></BLOC_TEXTUEL>
                    </ARTICLE>""", encoding="utf-8")
                return path

            def version(ident, debut, num="L. 12"):
                return dict(id=ident, num=num, etat="VIGUEUR", debut=debut, fin="2050",
                            liens=[dict(type="CITATION", sens=None, nature=None, num=None, date=None,
                                        cid=None, numtexte=None, id="3", label="À l'article 3")],
                            texte='Écrit «à» & "cité".', path=f"dossier é/LEGIARTI{ident}.xml")

            bad = root / "LEGIARTI-invalide.xml"
            bad.write_text("<ARTICLE>")
            # Les dates égales se trouvent dans deux lots différents et les
            # numéros équivalents restent distincts dans le texte des versions.
            paths = [article("z", "2010"), article("b", "2008", "L12"),
                     article("c", "2012", '53 "été"', "Code général des impôts, annexe IV"),
                     article("hors", "2000", title="Code civil"), article("vide", "2000", "")]
            paths.extend([bad] * 100)
            paths.extend([article("a", "2010"), paths[0], article("d", "2005", "L1")])
            counts = legi.extract(base, paths, destination, workers=2)
            self.assertEqual(counts, (6, {"lpf": 2, "an4": 1}))
            expected = {"lpf": {"L12": [version("b", "2008", "L12"), version("z", "2010"),
                                        version("a", "2010"), version("z", "2010")],
                                "L1": [version("d", "2005", "L1")]},
                        "an4": {'53-"été"': [version("c", "2012", '53 "été"')]}}
            self.assertEqual(destination.read_bytes(), json.dumps(expected, ensure_ascii=False).encode())

    def test_serialisation(self):
        stream = io.BytesIO()
        legi.write_articles({}, stream)
        self.assertEqual(stream.getvalue(), b"{}")


if __name__ == "__main__":
    unittest.main()
