"""Tests du détecteur v18 : (1) lot21 avant réalignement ; (2) seconde zone seule (174 à 231) réinjectée dans le lot21 réaligné ;
(3) lot21 réaligné (aucune zone attendue) ; (4) sensibilité : décalages synthétiques de 15, 25 et 40 règles injectés dans chaque lot assez long."""
import json, random, importlib.util, pathlib, unittest
ROOT = pathlib.Path(__file__).resolve().parent.parent
sp = importlib.util.spec_from_file_location("d", ROOT/"work_l4v18/detect_shift_v18.py"); D = importlib.util.module_from_spec(sp); sp.loader.exec_module(D)
def shifted(rows, a, b):  # étiquette du rang r+1 posée au rang r pour r in [a, b] (lecture qui a sauté une ligne)
    out = [dict(d) for d in rows]
    for r in range(a, b + 1): out[r]["read_kind"], out[r]["carries_rule"] = rows[r + 1]["read_kind"], rows[r + 1]["carries_rule"]
    return out
def shifted_back(rows, a, b):  # étiquette du rang r posée au rang r+1 (cas lot21 : étiquettes des rangs 174 à 231 destinées à 175 à 232)
    out = [dict(d) for d in rows]
    for r in range(a, b + 1): out[r]["read_kind"], out[r]["carries_rule"] = rows[r + 1]["read_kind"], rows[r + 1]["carries_rule"]
    return out


def injection_start(rng, n, length):
    """Conserver les marges historiques, sans tirage ni comptage si la plage est vide."""
    stop = n - length - 6
    return rng.randrange(5, stop) if stop > 5 else None


class TestInjection(unittest.TestCase):
    def test_lot_court(self):
        rng = random.Random(18)
        state = rng.getstate()
        self.assertIsNone(injection_start(rng, 50, 40))  # lot 75
        self.assertIsNone(injection_start(rng, 51, 40))
        self.assertEqual(rng.getstate(), state)
        self.assertEqual(injection_start(rng, 52, 40), 5)
        for length in (15, 25):
            self.assertIn(injection_start(rng, 50, length), range(5, 50 - length - 6))


def main():
    data = D.load_lots(); models = {}
    def zones(k, rows):
        if k not in models: models[k] = D.NB([d for kk, v in data.items() if kk != k for d in v])
        nb = models[k]; Ps = [nb.proba(d["quote"]) for d in rows]; return D.viterbi([D.lab(d) for d in rows], Ps, len(nb.C))
    res = {}
    avant = D.load(ROOT/"work_l4v16/rules_reading_direct_lot21_avant_v17.jsonl")
    res["lot21_avant"] = zones("21", avant)
    res["lot21_zone2_seule"] = zones("21", shifted_back(data["21"], 174, 231))
    res["lot21_zone1_seule"] = zones("21", shifted_back(data["21"], 103, 155))
    res["lot21_realigne"] = zones("21", data["21"])
    rng = random.Random(18); sens = {}
    for L in (15, 25, 40):
        hit = 0; tot = 0; fp = 0
        for k in sorted(data):
            a = injection_start(rng, len(data[k]), L)
            if a is None:
                continue
            z = zones(k, shifted(data[k], a, a + L - 1)); tot += 1
            ok = any(zz["debut"] <= a + L - 1 and zz["fin"] >= a for zz in z); hit += ok
            fp += sum(1 for zz in z if not (zz["debut"] <= a + L - 1 and zz["fin"] >= a))
        sens[L] = dict(detectes=hit, lots=tot, zones_hors_injection=fp)
    res["sensibilite"] = sens
    for k, v in res.items(): print(k, v)
    json.dump(res, open(ROOT/"work_l4v18/detect_shift_v18_test.json", "w"), indent=1)


if __name__ == "__main__":
    main()
