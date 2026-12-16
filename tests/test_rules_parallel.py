"""Vérifications de l'ordre des citations et des trois sorties de rules.py."""
import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from rules import candidate_texts
from rules_parallel import grammar, map_distinct
from rules_v5_krx import KRX


class ParallelRulesTest(unittest.TestCase):
    def test_duplicates_and_table_neighbors(self):
        phrase = "En vertu de l'art. 20, le taux est fixé à 10 %."
        repeated = phrase + " " + phrase
        short = "Le taux est fixé à dix pour cent."
        articles = [{"body": f"{repeated}\n| A | B |\n{short}\n\n{repeated}"},
                    {"body": short}]
        texts = list(candidate_texts(articles))
        self.assertEqual(texts, [repeated, repeated, short])
        matches = map_distinct(grammar, texts, chunksize=1)
        self.assertEqual(list(matches), [repeated, short])
        self.assertEqual(matches[repeated], [(phrase, [k for k, rx in KRX if rx.search(phrase)])] * 2)
        self.assertEqual(matches[short], grammar(short))
        self.assertEqual(map_distinct(grammar, [], chunksize=1), {})

    def test_corpus_v30(self):
        self.verify_outputs({
            "data/rules.json": "79c94061142c23be002fc636b7eb794a43d44bb05fe41a4b25537cb4c11d62da",
            "data/units.json": "e551d73c34de831cd49f2c7417a21b528e4bc7f33841243a686a52bf5bc454bc",
            "results/rules_stats.json": "122233c6abc7b7ae93a9426ef6209880ab00f17998b2f7f2e4a721fe9a4f88fc",
        }, v30=True)

    def test_corpus(self):
        # La lecture v29 change les types, sans déplacer aucune unité.
        self.verify_outputs({
            "data/rules.json": "9ec39d1379a9b69af50f259b343d68db2f619bbce9bd00152ea84b848588c0b6",
            "data/units.json": "e551d73c34de831cd49f2c7417a21b528e4bc7f33841243a686a52bf5bc454bc",
            "results/rules_stats.json": "f12d35821090292e8f75101997122c3bde7cfc6ae6873e5010f71978e811ee91",
        })

    def test_corpus_avant_corrections(self):
        # Garder le contrôle des trois empreintes du commit 4f8aafe.
        self.verify_outputs({
            "data/rules.json": "27d7abdda04b20aa4fce9bca2ab3f31d9ea98495920aa1374a6b73d852883cf0",
            "data/units.json": "e551d73c34de831cd49f2c7417a21b528e4bc7f33841243a686a52bf5bc454bc",
            "results/rules_stats.json": "ae19baaef3ca9e6c132220222988bfddb38f2530154caf30a020e3b0714499b2",
        }, before=True)

    def verify_outputs(self, original, before=False, v30=False):
        with tempfile.TemporaryDirectory() as directory:
            tmp = Path(directory)
            for name in ("tools", "data", "results"):
                (tmp / name).mkdir()
            for pattern in ("tools/*.py", "data/corpus.json", "data/rules_model.json",
                            "data/rules_reading_*.jsonl", "results/rules_model_cv.json"):
                for src in ROOT.glob(pattern):
                    name = src.relative_to(ROOT)
                    if not v30 and name.name in ("rules_reading_direct_v30.jsonl", "rules_reading_v30_autres.jsonl"):
                        continue
                    if before:
                        if name.name == "rules_reading_direct_v29_ref.jsonl":
                            continue
                        archive = ROOT / "work_l4v29/avant" / name
                        if archive.is_file():
                            src = archive
                    shutil.copyfile(src, tmp / name)
            subprocess.run([sys.executable, "-B", "tools/rules.py"], cwd=tmp, check=True,
                           stdout=subprocess.DEVNULL)
            if v30:
                traces = {}
                for source in ("rules_reading_direct_v30.jsonl", "rules_reading_v30_autres.jsonl"):
                    for pos, ligne in enumerate((tmp / "data" / source).read_bytes().splitlines()):
                        traces[f"{source}#{pos}"] = json.loads(ligne)
                for rule in json.loads((tmp / "data/rules.json").read_bytes()):
                    if "revision" in rule:
                        source = traces.pop(rule["revision"])
                        for field in ("code", "stem", "unit", "start", "quote"):
                            self.assertEqual(source[field], rule[field])
                        self.assertEqual(source["read_kind"], rule["kind"])
                self.assertFalse(traces)
            for name, sha in original.items():
                self.assertEqual(hashlib.sha256((tmp / name).read_bytes()).hexdigest(), sha, name)


if __name__ == "__main__":
    unittest.main()
