"""Contrôle du rapport et du verdict avec un faux exécutable lake."""
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest


class Audit(unittest.TestCase):
    def audit(self, message="alpha", status=0):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "tools").mkdir()
            (root / "CgiLean").mkdir()
            (root / "CgiLean/Test.lean").write_text("theorem test : True := trivial\n")
            shutil.copyfile(Path(__file__).resolve().parents[1] / "tools/audit.sh",
                            root / "tools/audit.sh")
            fake = root / ".elan/bin/lake"
            fake.parent.mkdir(parents=True)
            fake.write_text("""#!/bin/bash
[ "$1 $2" = "env lean" ] || exit 2
cat "$3" >> appels || exit 3
echo zulu
echo "$MESSAGE" >&2
echo zulu
exit "$STATUS"
""")
            fake.chmod(0o755)
            proc = subprocess.run(
                ["bash", "tools/audit.sh"], cwd=root, text=True, capture_output=True,
                env=dict(os.environ, HOME=directory, TMPDIR=directory,
                         MESSAGE=message, STATUS=str(status)))
            source = (root / "appels").read_text()
            self.assertEqual(source.count("import CgiLean\n"), 1)
            self.assertEqual(source.count("#print axioms "), 39)
            self.assertIn("#print axioms CgiLean.Catalogue.ref_01_0024\n", source)
            self.assertIn("#print axioms CgiLean.Catalogue.ref_01_0059\n", source)
            self.assertFalse(list(root.glob("cgi-audit.*")))
            self.assertEqual(proc.stderr, "")
            return proc

    def test_tri_et_comptage(self):
        proc = self.audit()
        self.assertEqual(proc.returncode, 0)
        self.assertEqual([line.split() for line in proc.stdout.splitlines()[-3:]],
                         [["1", "alpha"], ["2", "zulu"], ["AUDIT", "OK"]])

    def test_erreur_lean(self):
        proc = self.audit("erreur", 1)
        self.assertEqual(proc.returncode, 1)
        self.assertIn("erreur", proc.stdout)
        self.assertTrue(proc.stdout.endswith("AUDIT FAIL\n"))

    def test_axiomes_interdits(self):
        for name in ("sorryAx", "ofReduceBool", "trustCompiler"):
            with self.subTest(name=name):
                proc = self.audit(name)
                self.assertEqual(proc.returncode, 1)
                self.assertEqual(proc.stdout.count(name), 2)
                self.assertTrue(proc.stdout.endswith(name + "\nAUDIT FAIL\n"))


if __name__ == "__main__":
    unittest.main()
