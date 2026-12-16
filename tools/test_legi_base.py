"""Exécute les deux contrôles sur des copies temporaires, sans corpus réel."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

SCRIPTS = {"legi.py": "legi_articles.json", "second_check.py": "second_check.jsonl"}
# Simuler le répertoire courant.
RUN = """
import runpy, sys, legi_base
from pathlib import Path
legi_base.BOX_BASE = Path.cwd() / 'box'
sys.argv.pop(0)
runpy.run_path(sys.argv[0], run_name='__main__')
"""


class LegiBaseTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.tools = self.root / "tools"
        self.tools.mkdir()
        for name in (*SCRIPTS, "corpus.py", "refs.py", "legi_base.py"):
            shutil.copyfile(Path(__file__).with_name(name), self.tools / name)
        self.data = self.root / "data"
        self.data.mkdir()
        self.local = self.root / "cgi-lean-data/legi/legi/global"
        self.box = self.tools / "box"

    def run_script(self, script, env, args):
        environ = dict(os.environ, HOME=str(self.root))
        environ.pop("CGI_LEAN_LEGI_BASE", None)
        if env is not None:
            environ["CGI_LEAN_LEGI_BASE"] = str(env)
        return subprocess.run([sys.executable, "-E", "-c", RUN, script, *args],
                              cwd=self.tools, env=environ, capture_output=True, text=True)

    def check_source(self, base, env=None, args=()):
        folder = base / "LEGITEXT000006069577/article"
        folder.mkdir(parents=True)
        (folder / "LEGIARTI1.xml").write_text("""
            <ARTICLE><META_ARTICLE><NUM>1</NUM><ETAT>VIGUEUR</ETAT></META_ARTICLE>
            <CONTEXTE><TEXTE><TITRE_TXT>Code général des impôts</TITRE_TXT></TEXTE></CONTEXTE>
            </ARTICLE>""")
        (self.data / "corpus.json").write_text('{"articles":[]}')
        fault = dict(id=1, screen="confirme_officiel", kind="REF-01", code="cgi",
                     article="2", target_code="cgi", target="1")
        (self.data / "faults_verdicts.json").write_text(json.dumps([fault]))
        for script, output in SCRIPTS.items():
            with self.subTest(script=script):
                result = self.run_script(script, env, args)
                self.assertEqual(result.returncode, 0, result.stderr)
                data = json.loads((self.data / output).read_text())
                if script == "legi.py":
                    self.assertEqual(data["cgi"]["1"][0]["path"], "LEGITEXT000006069577/article/LEGIARTI1.xml")
                else:
                    self.assertTrue(data["target_live"])

    def test_auto_box(self):
        self.local.mkdir(parents=True)
        self.check_source(self.box)

    def test_auto_home(self):
        self.check_source(self.local)

    def test_env(self):
        self.box.mkdir()
        self.check_source(self.root / "source", env="~/source")

    def test_cli(self):
        self.check_source(self.root / "LEGITEXT source [1]", env="absent", args=["--legi-base", "~/LEGITEXT source [1]"])

    def test_missing_before_read_or_write(self):
        for script, output in SCRIPTS.items():
            path = self.data / output
            path.write_text("original")
            for env, args, expected in [(None, [], self.box), ("absent", [], "absent"),
                                        (self.tools, ["--legi-base", "absent"], "absent")]:
                with self.subTest(script=script, env=env, args=args):
                    result = self.run_script(script, env, args)
                    self.assertEqual(result.returncode, 2, result.stderr)
                    self.assertIn(str(expected), result.stderr)
                    self.assertIn("CGI_LEAN_LEGI_BASE", result.stderr)
                    self.assertEqual(path.read_text(), "original")


if __name__ == "__main__":
    unittest.main()
