"""L8 : exports (CSV, JSONL, JSON, Parquet, SQLite, XLSX) et résumé."""
import argparse
import collections
import json
import pathlib
import sqlite3
import sys
import tempfile
from contextlib import closing, nullcontext
from datetime import datetime

import pandas as pd

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from corpus import ROOT

OUT = ROOT / "results"


def mention(commit):
    return f"Texte juridique : DILA, base LEGI, Licence Ouverte 2.0, via lexifina/france-law commit {commit[:10]}. Voir LICENSE pour le code et LICENSE-DATA pour les données produites, Prompt ID (Samuel De Queiroz)."


def flat(rows):
    out = []
    for r in rows:
        out.append({k: (json.dumps(v, ensure_ascii=False) if isinstance(v, (list, dict)) else v) for k, v in r.items()})
    return out


def write(name, rows, sub=OUT):
    df = pd.DataFrame(flat(rows))
    df.to_csv(sub/f"{name}.csv", index=False)
    # Le tableau JSON reprend les mêmes objets que le JSONL, sans les sauts de ligne.
    with open(sub/f"{name}.jsonl", "w") as lines, (
        open(sub/f"{name}.json", "w") if sub == OUT else nullcontext()
    ) as array:
        if array is not None:
            array.write("[")
        for i, row in enumerate(rows):
            encoded = json.dumps(row, ensure_ascii=False)
            lines.write(encoded + "\n")
            if array is not None:
                if i:
                    array.write(", ")
                array.write(encoded)
        if array is not None:
            array.write("]")
    if sub == OUT:
        df.to_parquet(sub/f"{name}.parquet", index=False)
    return len(df)


def read_data(name):
    return json.loads((ROOT / "data" / f"{name}.json").read_text())


def export_defauts(faults, refs, horodatage=None):
    (OUT / "by-family").mkdir(parents=True, exist_ok=True)
    counts = collections.Counter((f["kind"], f["basis"], f["screen"]) for f in faults)
    summary = [dict(kind=k, basis=b, screen=s, count=c) for (k, b, s), c in sorted(counts.items())]
    rejected = [dict(id=f["id"], kind=f["kind"], code=f["code"], article=f["article"],
                     reason=f["verdict_reason"]) for f in faults if f["screen"] == "rejete"]
    if horodatage:
        for rows in (faults, refs, summary, rejected):
            for row in rows:
                row["horodatage"] = horodatage

    # En mode fraîcheur, appliquer le même filtre que gen_faults_lean.py.
    proved = [f for f in faults if f["basis"] == "proved" and (not horodatage or f["screen"] != "rejete")]
    n = {"faults": write("faults", faults)}
    for family in sorted({f["family"] for f in faults}):
        write(family, [f for f in faults if f["family"] == family], OUT / "by-family")
    n["proved"] = write("proved", proved)
    n["mechanical"] = write("mechanical", [f for f in faults if f["basis"] == "mechanical"])
    n["confirmed"] = write("confirmed", [f for f in faults if f["screen"].startswith("confirme")])
    n["rejected"] = write("rejected", rejected)
    n["anomalies_base"] = write("anomalies_base", [f for f in faults if f["screen"] == "anomalie_base"])
    n["refs"] = write("refs", refs)
    write("summary", summary)
    return n, summary


def write_database(path, tables):
    with closing(sqlite3.connect(path)) as con:
        for name, rows in tables:
            df = pd.DataFrame(flat(rows))
            if df.empty and not len(df.columns):
                df["horodatage"] = pd.Series(dtype=str)
            df.to_sql(name, con, if_exists="replace", index=False)


def write_workbook(writer, faults, summary):
    pd.DataFrame(flat(faults)).to_excel(writer, sheet_name="faults", index=False)
    pd.DataFrame(summary).to_excel(writer, sheet_name="summary", index=False)


def check_totals(faults):
    assert len(pd.read_csv(OUT/"faults.csv")) == len(faults) == len(pd.read_parquet(OUT/"faults.parquet")) == sum(1 for _ in open(OUT/"faults.jsonl"))
    with closing(sqlite3.connect(OUT/"faults.sqlite")) as con:
        assert con.execute("select count(*) from faults").fetchone()[0] == len(faults)


def export_fraicheur(horodatage):
    created = datetime.strptime(horodatage, "%Y-%m-%dT%H:%M:%S")
    faults, refs = read_data("faults_final"), read_data("refs")
    n, summary = export_defauts(faults, refs, horodatage)
    # Une base neuve évite de conserver les tables et compteurs des exécutions précédentes.
    with tempfile.TemporaryDirectory(dir=OUT) as directory:
        path = pathlib.Path(directory) / "faults.sqlite"
        write_database(path, [("faults", faults), ("refs", refs), ("summary", summary)])
        path.replace(OUT / path.name)
    with pd.ExcelWriter(OUT / "faults.xlsx", engine="xlsxwriter",
                        engine_kwargs={"options": {"strings_to_formulas": False, "strings_to_urls": False}}) as writer:
        writer.book.set_properties({"created": created})
        write_workbook(writer, faults, summary)
    check_totals(faults)
    (OUT / "MENTION.txt").write_text(f"Les XML LEGI de la DILA sont à jour au {horodatage} (Licence Ouverte 2.0). "
        "Les identifiants historiques sont rapprochés du corpus lexifina/france-law e43e5b33f9. "
        "Voir LICENSE pour le code et LICENSE-DATA pour les données produites, Prompt ID (Samuel De Queiroz).\n")
    return n


def export_complet():
    F, R = read_data("faults_final"), read_data("refs")
    LX, N = read_data("lexifina_flags"), read_data("norms")
    n, summary = export_defauts(F, R)
    n["lexifina_flags"] = write("lexifina_flags", LX)
    n["lint_lf2026"] = write("lint_lf2026_findings", json.load(open(ROOT/"data/lint_lf2026_findings.json")))
    n["lint_lf2026_verdicts"] = write("lint_lf2026_verdicts", json.load(open(ROOT/"data/lint_lf2026_verdicts.json")))
    n["lf2026_instructions"] = write("lf2026_instructions", json.load(open(ROOT/"data/lf2026_instructions.json")))
    n["lf2026_apply"] = write("lf2026_apply_rows", [{k: v for k, v in r.items() if k not in ("pre", "post", "final_text_applied")} for r in json.load(open(ROOT/"data/lf2026_apply.json"))])
    n["rules"] = write("rules", json.load(open(ROOT/"data/rules.json")))
    n["units"] = write("units", json.load(open(ROOT/"data/units.json")))
    n["rules_sample_reading"] = write("rules_sample_reading", [json.loads(l) for l in open(ROOT/"data/rules_sample_reading.jsonl")])
    n["calc_params"] = write("calc_params", json.load(open(ROOT/"results/calc_params.json")))
    n["norms"] = write("norms", N)
    write_database(OUT/"faults.sqlite", [("faults", F), ("lexifina_flags", LX), ("refs", R),
                                         ("norms", N), ("summary", summary)])
    with pd.ExcelWriter(OUT/"faults.xlsx") as writer:
        write_workbook(writer, F, summary)
    check_totals(F)
    (OUT/"MENTION.txt").write_text(mention(read_data("inputs.lock")["france_law_commit"]) + "\n")
    # Conserver aussi l'ordre historique du bilan affiché par la commande sans option.
    order = ("faults", "proved", "mechanical", "lexifina_flags", "confirmed", "rejected",
             "lint_lf2026", "anomalies_base", "lint_lf2026_verdicts", "lf2026_instructions",
             "lf2026_apply", "rules", "units", "rules_sample_reading", "calc_params", "refs", "norms")
    return {name: n[name] for name in order}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fraicheur", metavar="HORODATAGE", help="Exporter uniquement les défauts du corpus daté")
    args = parser.parse_args()
    print(export_fraicheur(args.fraicheur) if args.fraicheur is not None else export_complet())
