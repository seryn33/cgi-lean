"""Contrôles du journal E1 et des lectures antérieures, sans échantillonnage."""
import csv
import json
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from rules_direct import CODES, key


class Relecture(unittest.TestCase):
    def test_historique_et_rejeu(self):
        for script in ("tools/rules_errors_v12_v28.py", "work_l4v29/appliquer.py"):
            subprocess.run([sys.executable, "-B", script], cwd=ROOT, check=True)

    def test_journal_bijectif(self):
        w = ROOT / "work_l4v29"
        with (w / "relabels_v29.txt").open() as f:
            trace = list(csv.DictReader(f, delimiter="\t"))
        journal = {row["lot-n"]: row for row in trace}
        self.assertEqual(len(journal), len(trace))
        sources = json.loads((ROOT / "results/rules_corrections_v29.json").read_bytes())
        self.assertEqual(len(trace), sources["changees"])
        self.assertEqual(len(sources["empreintes_avant"]), 76)
        overrides = {r["n"]: r for r in map(json.loads, (
            ROOT / "data/rules_reading_direct_v29_ref.jsonl").read_text().splitlines())}
        keys = set()
        for name in sources["empreintes_avant"]:
            path = Path(name)
            old = w / "avant" / path
            lot = path.stem[-2:] if "lot" in path.stem else "B3"
            before = (old if old.is_file() else ROOT / path).read_text().splitlines()
            after = (ROOT / path).read_text().splitlines()
            for a, b in zip(map(json.loads, before), map(json.loads, after), strict=True):
                if lot == "B3" and a["n"] in overrides:
                    b = overrides.pop(a["n"])
                self.assertNotIn(key(a), keys)
                keys.add(key(a))
                if a == b:
                    continue
                row = journal.pop(f"{lot}-{a['n']}")
                self.assertTrue(row["raison"].strip())
                self.assertEqual(key(a), (row["code"], row["stem"], int(row["unit"]), int(row["start"])))
                self.assertEqual(a["article"], row["article"])
                self.assertEqual(a["read_kind"] if a["carries_rule"] else None, CODES[row["avant"]])
                self.assertNotEqual(row["avant"], row["apres"])
                self.assertEqual(b, dict(a, read_kind=CODES[row["apres"]], carries_rule=row["apres"] != "NR"))
        self.assertEqual(len(keys), 17940)
        self.assertFalse(overrides)
        self.assertFalse(journal)
