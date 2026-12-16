"""Rejoue les 10 cas sans lancer Lean, dans un répertoire isolé."""
from hashlib import sha256
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest


class Mutation(unittest.TestCase):
    def run_cases(self, extra_pass=""):
        project = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for relative in ("tools/mutation.sh", "CgiLean/R/Cgi000.lean",
                             "CgiLean/S/Cgi/B000.lean", "CgiLean/S/Cgi/All.lean"):
                (root / relative).parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(project / relative, root / relative)
            (root / "results").mkdir()
            bin_dir = root / ".elan/bin"
            bin_dir.mkdir(parents=True)
            lake, lean = bin_dir / "lake", bin_dir / "lean"
            lake.write_text("""#!/bin/bash
echo "$1" >> calls
[ "$1" = env ] || exit 2
shift
export TEST_LAKE=1
exec "$@"
""")
            lean.write_text("""#!/bin/bash
[ "$TEST_LAKE" = 1 ] && [ -s "$1" ] || exit 2
name=${1##*/}
echo "$name" >> sources
case "$name" in
  mut_ctl_r.lean) sleep 0.1; exit 0 ;;
  mut_ctl_*.lean|"$EXTRA_PASS") exit 0 ;;
  *) exit 1 ;;
esac
""")
            for script in (lake, lean):
                script.chmod(0o755)
            proc = subprocess.run(
                ["bash", "tools/mutation.sh"], cwd=root, check=True, capture_output=True,
                env=dict(os.environ, HOME=directory, TMPDIR=directory, EXTRA_PASS=extra_pass))
            self.assertEqual((root / "calls").read_text(), "env\n")
            self.assertCountEqual(
                (root / "sources").read_text().splitlines(),
                [f"mut_{suffix}.lean" for suffix in
                 ("ctl_r", "ctl_b", "ctl_a", "m1", "m2", "m3", "m4", "m5", "m6", "m7")])
            self.assertFalse(list(root.glob("cgi-mut-*")))
            return proc.stdout, (root / "results/mutation_results.json").read_bytes()

    def test_ordre_et_format(self):
        stdout, report = self.run_cases()
        # Empreintes brutes du rapport d'origine à 10/10.
        self.assertEqual(sha256(stdout).hexdigest(),
                         "d140d416180aa6a06c6f92c2b9d202f0a418ba79d771af067383dc14366e8399")
        self.assertEqual(sha256(report).hexdigest(),
                         "a3e0586a2ebea0cf42c270aa1019068c77f0c4c06eaee2af3633acd5d8641f07")

    def test_mutant_non_detecte(self):
        stdout, report = self.run_cases("mut_m2.lean")
        self.assertTrue(stdout.endswith(b"9 / 10 conformes\n"))
        self.assertFalse(json.loads(report)[4]["as_expected"])


if __name__ == "__main__":
    unittest.main()
