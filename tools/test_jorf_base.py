"""Contrôle des deux scripts JORF sur une loi miniature, sans corpus réel."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

SCRIPTS = {"lf_instr.py": "lf2026_instructions.json", "lint_verdicts.py": "lint_lf2026_verdicts.json"}
# Simuler la box et désactiver les lectures manuelles qui exigent la loi complète.
RUN = """
import runpy, sys, jorf_base, lf_l7_reading
from pathlib import Path
jorf_base.BOX_BASE = Path.cwd() / 'box'
lf_l7_reading.R = []
sys.argv.pop(0)
runpy.run_path(sys.argv[0], run_name='__main__')
"""


class JorfBaseTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.tools = self.root / "tools"
        self.tools.mkdir()
        for name in (*SCRIPTS, "corpus.py", "refs.py", "jorf_base.py", "lf_l7_reading.py"):
            shutil.copyfile(Path(__file__).with_name(name), self.tools / name)
        self.data = self.root / "data"
        self.data.mkdir()
        self.local = self.root / "cgi-lean-data/jorf"
        self.box = self.tools / "box"

    def run_script(self, script, env, args):
        environ = dict(os.environ, HOME=str(self.root))
        environ.pop("CGI_LEAN_JORF_BASE", None)
        if env is not None:
            environ["CGI_LEAN_JORF_BASE"] = env
        return subprocess.run([sys.executable, "-E", "-c", RUN, script, *args],
                              cwd=self.tools, env=environ, capture_output=True, text=True)

    def check_source(self, base, env=None, args=()):
        folder = base / "articles"
        folder.mkdir(parents=True)
        raw = "L'article 1 du code général des impôts est abrogé."
        (folder / "JORFARTI1.xml").write_text(f"""
            <ARTICLE><META_ARTICLE><NUM>7</NUM></META_ARTICLE>
            <CONTEXTE><TEXTE cid="JORFTEXT000053508155"/></CONTEXTE>
            <BLOC_TEXTUEL><CONTENU>{raw} Test , suite.</CONTENU></BLOC_TEXTUEL></ARTICLE>""")
        (self.data / "corpus.json").write_text('{"articles":[]}')
        (self.data / "legi_articles.json").write_text('{}')
        (self.data / "faults_final.json").write_text('[]')
        finding = dict(kind="LNT-TXT", code="cgi", article="1", legi_id="1", version_debut="2026",
                       lf_articles=["7"], introduced_by_lf=True, quote="Test , suite.", message="Virgule")
        (self.data / "lint_lf2026_findings.json").write_text(json.dumps([finding]))
        for script, output in SCRIPTS.items():
            with self.subTest(script=script):
                result = self.run_script(script, env, args)
                self.assertEqual(result.returncode, 0, result.stderr)
                data = json.loads((self.data / output).read_text())
                if script == "lf_instr.py":
                    self.assertEqual(data, [dict(lf="7", code="cgi", article="1", op="repeal",
                                                 raw=raw + " Test , suite.")])
                else:
                    self.assertTrue(data[0]["in_jorf"])
                    self.assertEqual(data[0]["verdict"], "confirme_faible")

    def test_auto_box(self):
        self.local.mkdir(parents=True)
        self.check_source(self.box)

    def test_auto_home(self):
        self.check_source(self.local)

    def test_env(self):
        self.box.mkdir()
        self.check_source(self.root / "source", env="~/source")

    def test_cli(self):
        self.check_source(self.root / "ma source", env="absent", args=["--jorf-base", "~/ma source"])

    def test_missing_before_read_or_write(self):
        for script, output in SCRIPTS.items():
            path = self.data / output
            path.write_text("original")
            for env, args, expected in [(None, [], self.box), ("absent", [], "absent"),
                                        (str(self.tools), ["--jorf-base", "absent"], "absent")]:
                with self.subTest(script=script, env=env, args=args):
                    result = self.run_script(script, env, args)
                    self.assertEqual(result.returncode, 2, result.stderr)
                    self.assertIn(str(expected), result.stderr)
                    self.assertIn("CGI_LEAN_JORF_BASE", result.stderr)
                    self.assertEqual(path.read_text(), "original")


if __name__ == "__main__":
    unittest.main()
