# Check a CGI Lean finding

[Overview](../README.en.md) · [Français](DEMARRAGE.md)

## Key terms

- **LEGI** is France’s public legislation database, published by DILA.
- A **version** is an article’s wording for a particular period.
- The **XML state** describes a LEGI version. `VIGUEUR` means in force, `VIGUEUR_DIFF` means deferred entry into force and `ABROGE_DIFF` means deferred repeal. A version scheduled for repeal still covers the observation date if that date falls on or after the start and before the end. Even with `ABROGE` (repealed) or `MODIFIE` (amended), the [filter](FRAICHEUR-LEGI.md) includes a version that has already started and has an explicit future end date.
  - In a target’s history, `DISJOINT` means the provision was removed from the text in which it appeared. The report retains the version and its end date. The index of articles in force excludes it.
- A **cross-reference** directs readers from a source article to a target provision.
- The **index** lists articles selected at a given date.
- A **confirmed finding** passed automated checks in the dated report. The review may still exclude it.
- A **retained finding** is active or has a future date after the target review.
- A **caveat** flags uncertainty about the intended text or the version cited. Both findings with `reserve = true` are retained. The fields `reserve_motif` and `reserve_motif_en` explain why in French and English.
- **Active** means the finding persists without a recorded future boundary.
- **Future date** means the finding persists and LEGI records a future end to the source version or a future start for a target version. A correction is not guaranteed. Filter on `statut = vigueur_differee` to find all 53 records. Only 22 have a value for `debut_futur`. For the other 31, the date comes from `fin_source` and both `objet_futur` and `debut_futur` are `null`.
- **Since corrected** means a legal act explains why the signal disappeared.
- **Excluded** means a later review found a false positive. The theorem checks the dated source and, where specified, the target dates. It makes no claim that the target is missing.
- **Rule typing** classifies rules by function, such as defining a term.
- A **Lean proof** checks a precise claim about the data.
- A **SHA-256 digest** helps detect changes to a file.

## Read without installing anything

Open the [catalogue](../catalogue/index.html) with JavaScript enabled. Enter `HIE-01-0002` in “Full-text search”. Expand the record. “Extrait” shows what article 286 I of Annex II cites. “Cible” shows the target, CGI article 302 D, absent from the dated index. Only external links need a connection. Without JavaScript, search the [CSV](../catalogue/defauts.csv).

Run commands beside `README.md`. Optionally, use Python alone to list active findings and recount the [JSON](../catalogue/defauts.json) records.

```sh
python3 examples/article.py an2 "286 I"
python3 examples/compteurs.py
```

In the [article command’s output](../examples/article.txt), `REF-01-0128` now belongs to class `HIE`. It is one of eight records that retain their historical `REF` identifiers. See the [`classe` field](../catalogue/SCHEMA.md) for the current classification.

## Check the proof

Use Python 3.11 or later with [Lean and Lake](../lean-toolchain) on your `PATH`. Lake compiles the required files. Look for the theorem, `true` and the logical assumptions. The proof covers index membership. It cannot validate extraction or tax consequences.

```sh
python3 examples/preuve.py HIE-01-0002
```

In `source`, the three numbers give the observation date, the version start date and its end date. `29990101` marks an open end. To build index keys, the program removes the asterisk and replaces spaces with hyphens. Lean therefore displays `R80-B-14` for LPF article `R*80 B-14`. The two forms are not interchangeable in `examples/article.py`. Use the exact catalogue spelling, as in `python3 examples/article.py lpf "R*80 B-14"`.

At the end of the [expected output](../examples/preuve.txt), `#print axioms` lists the logical assumptions on which the proof depends. A dependency on `sorryAx` would indicate a claim accepted without proof. For this record, the list contains `propext`, `Classical.choice` and `Quot.sound`. This check requires no LEGI archives.

For the tested Python versions and the difference between default and forced `fork` runs, see [Python checks on Linux](../README.en.md#python-checks-on-linux). Depending on the Python version, parallel checks on Linux require permission to create `AF_UNIX` sockets.

## Rebuild from LEGI

Alongside Python and Lean, use a POSIX shell, `libarchive` and the [Python packages](../requirements.txt). Follow the [offline setup](../README.en.md#rebuild-the-dated-results). Keep the compressed base archive in `../legi/` and updates in `../legi/increments/` as listed in the [DILA manifest](publication/ARCHIVES.sha256). Allow 26 GiB free after copying, including a 25 GiB reserve. Use a fresh output directory.

```sh
tools/reconstruire.sh --legi ../legi --sortie ../reconstruction
```

Check the final SHA-256 totals. If they differ, check archives and versions before retrying. Open the original [field guide](../catalogue/SCHEMA.md) for navigation.

<!-- mesures -->
| Expected result | Time | Disk |
| --- | ---: | ---: |
| Page · one record out of 273 | 0.017 s | 490.0 KiB |
| [4 active findings](../examples/article.txt) | 0.048 s | 0.0 MiB |
| [261 retained on 2026-12-13 (208 active and 53 with a future date), 8 corrected since 2026-11-08 and 4 excluded](../examples/compteurs.txt) | 0.048 s | 0.0 MiB |
| [`CgiLean.Catalogue.hie_01_0002`](../examples/preuve.txt) | 13.591 s | 51.8 MiB |
| 238 LEGI outputs, 4 checks, 6 catalogue files | 108.336 s | 805.6 MiB |

[Cold runs](publication/DEMARRAGE.json) on macOS arm64, Python 3.14.3, SQLite 3.53.4, Lean 4.35.0. Timings and peak extra space come from the original measurements, excluding archives (1.38 GiB). The simulated JavaScript search used a 367.9 KiB page, excluding rendering. The page row gives the current file size. The measured rebuild checked five catalogue files before the target review was added.
<!-- /mesures -->
