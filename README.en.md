# CGI Lean

On **13 December 2026**, the catalogue retained **261 broken or questionable cross-references** in the CGI and its annexes from dated LEGI snapshots: **208 active and 53 with a future effective date**, out of 273 records. These are documentary findings, not 261 conclusions about applicable law.

| Record | Cross-reference | What a tax lawyer should check |
| --- | --- | --- |
| `HIE-01-0002` | Annex II, art. 286 I → CGI 302 D, repealed | Identify the recodified provision for wine warehousekeepers’ stock accounts. A substitution clause exists; the record does not establish the specific replacement by itself. |
| `HIE-01-0029` | Annex II, art. 371 A bis → CGI 1649 quater C, repealed | The rule on management assistance still cites the former legal basis for the approval of these centres. This example does not change any OGA finding. |
| `HIE-01-0107` | Annex IV, art. 151 → CGI 1791, linked version ended on 1 May 2026 | Identify the penalty provision for the loss or misappropriation of gaming tickets. The record notes a substitution clause without settling the precise replacement. |

**What Lean checks.** Mechanised checks (`decide` and structural checks on tables extracted from LEGI), not abstract mathematical theorems or a formalisation of legal interpretation.

**Limits.** Review by a tax lawyer is pending. This project is not legal advice or a tax calculator. The explicit caveats on CGI article 297 and the reserved OGA assessments remain in place.

[Offline catalogue](catalogue/index.html) · [Catalogue CSV](catalogue/defauts.csv) · [Getting started](docs/GETTING-STARTED.md) · [Methods and caveats](#results) · [Français](README.md)

## Results

[Documentary assessments linked to the Finance Act for 2025](docs/QUALIFICATION-FINANCE-LAW-2025.md)

[Getting started](docs/GETTING-STARTED.md) · [Glossary](docs/GETTING-STARTED.md#key-terms)

CGI Lean flags cross-references and inconsistencies for review in dated LEGI snapshots. Lean verifies properties of the extracted data, not legal interpretation. This project is not a tax calculator or legal validation.

**A finding to review.** Search the [offline catalogue](catalogue/index.html) for `HIE-01-0002`. Article 286 I of Annex II cites CGI article 302 D. The program finds the source and cannot find the target in the list of articles selected for that date. Enable JavaScript or look up the record in the [catalogue CSV](catalogue/defauts.csv).

**Check this proof without the LEGI archives.** With Python and Lean installed, run `python3 examples/preuve.py HIE-01-0002` from the project root. Compare the result with the [expected output](examples/preuve.txt). The [guide](docs/GETTING-STARTED.md#check-the-proof) explains what the proof covers.

“Confirmed” means the finding passed the automated checks in the dated report. Following the [initial target review](results/relecture_cibles_divergentes.json) and further checks, the catalogue corrects target assignments and excludes four false positives. The share of anomalies the detector misses is unknown. Structural proofs concern the extracted data. They cannot establish legislative intent or tax consequences. **No tax professional has validated these results. This project does not provide legal advice.**

The automated report for 13 December 2026 records 265 confirmations out of 719 candidates before review. The catalogue has 273 records: 208 active, 53 with a future change in legal status, 8 whose signal no longer appears in the later report, and 4 excluded. The 261 retained records represent 233 source–target pairs, 163 distinct source provisions and 136 distinct targets, keyed by code and provision. Do not add these counts to the separate historical register. A future date may apply to the source or the target; it does not by itself establish that a reference was corrected.

For 114 records (88 active and 26 with a future change), the repealing instrument for the old target falls within one of three substitution provisions examined. This does not establish a specific replacement for each occurrence. The other 147 (120 active and 27 with a future change) are outside this matching exercise, not a list of ineffective references. A printed old number can still have legal effect under a substitution provision. The catalogue distinguishes the displayed reference, the end of a version and its legal effect. Two references to CGI article 297 have a caveat: the statutory deferral of recodification to 1 January 2027 does not match the September boundary displayed for the version consulted.

Some entries with a future change may display a “repealed” badge on Légifrance even though the version interval and the effective-date provision point to a later date. LPF articles L. 26 and L. 32 illustrate the display issue. Check the version history and transitional rules; do not infer an effective date from the badge alone. Notes below a provision are distinguished from its operative text.

The [confirmed findings CSV](results/fraicheur_20261213/confirmed.csv) preserves the findings before review. To see the retained findings, filter the [catalogue](catalogue/defauts.csv) for `actif` and `vigueur_differee`. A future date may mark the end of the source version or the start of a target version. It does not guarantee a correction.

The `lean_theorem` column in `confirmed.csv` is empty even when `basis` is `proved`. The [dated report](results/fraicheur_20261213/index.html) counts proofs in its own Lean project. Look up the `id` in the [catalogue CSV](catalogue/defauts.csv) to find `theoreme` and `fichier_lean` in the main project. The [catalogue](catalogue/SCHEMA.md#reading-the-catalogue-in-english) also documents findings since corrected and excluded records. For excluded records, Lean checks that the index contains the source and that its version covers the observation date. Each record describes any additional checks.

**Four records are caveated.** See the two cases below and the two CGI article 297 timeline entries using the catalogue’s “Caveats” filter.

- In `REF-01-0165`, article 164 FG of Annex IV refers to the “data controller mentioned in article 2” without naming the text. Article 2 of the order of 14 June 1982 describes how the bank account register processes data without naming the controller. Article 2 of the order of 23 August 2021, which introduced article 164 FG, lists SIENA and FIU.net, two information exchange systems. This list concerns secure communication channels. The 1982 order is therefore closer in subject matter, but that alone cannot identify the intended text. Article 2 of Annex IV has expired. The record remains active with a caveat.
- In `REF-01-0060`, CGI article 1847 refers to “article 1666 of this code”. The version cited by DILA could not be found in the dataset.

**Why exclude `REF-01-0024`?** The exception in CGI article 1640 B, II, 1, a) applies “au titre de l’année 2010” (for the year 2010). Article 1609 bis was in force throughout that year. Its last version ceased to apply on 1 January 2011. The version of article 1640 B in force since 5 May 2017 retains this historical provision. On 16 December 2026, the project lead confirmed the documentary finding of a project AI agent on 15 December 2026. The exclusion rests on the year specified in the text. No explicit LEGI link confirms this reading.

Lean checks that 1 January and 31 December 2010 fall within the period supplied for article 1609 bis. Verifying the source of those dates and interpreting the reference remain matters for review.

**Why exclude `REF-01-0059`?** After a second reader working independently gave a blind assessment, the project leads checked LEGI and excluded this false positive. In CGI article 1840 G ter, paragraph II, they read “au I bis de l'article 1594” as a reference to article **1594 I bis**. That article requires a commitment to use the property to operate a hotel, tourist residence or holiday village for eight years. The numbering and wording support this reading. LEGI has no explicit link between the two articles.

For this record, Lean also checks that the supplied target interval covers the start of the source version (2026-02-21) and the observation date (2026-12-13). Interpreting the reference remains a matter for review.

**Rule typing** classifies each rule by function, such as a filing obligation or a deadline. Checks v30 and v31 compare these labels with those of a language model that reads the passages without seeing the expected answers. Agreement measures how often readings match. CI stands for confidence interval.

The 944 checks, counted as Lean declarations, are split across Catalogue 273, R 236, T 152, Lint 106, Calc 94, S 62, N 18 and F 3. The 273 catalogue declarations contain 245 distinct statements after removing names and normalising spacing: 28 repeat a statement. This is not a measure of legal accuracy or coverage.

<!-- chiffres -->
| Measure | Result |
| --- | --- |
| LEGI corpus on 2026-12-13 | 7,440 articles and 23,407 cross-references |
| Report on 2026-12-13 before review | 265 confirmed out of 719 candidates, including 261 with a structural proof |
| Changes in the report since 2026-11-08 | 273 confirmed at baseline, 265 unchanged, 8 since corrected, 0 new and 0 modified |
| Separate historical register | 261 confirmed out of 706 candidates, including 257 with a structural proof |
| [Catalogue after review](catalogue/index.html) · 273 records | **261 findings retained on 2026-12-13** (208 active and 53 with a future date), 8 corrected since 2026-11-08 and 4 excluded |
| Root Lean project | 944 checked Lean declarations |
| Rule typing [v30](results/rules_control_v30.json), [guide v7](archive/work_l4v/work_l4v30/controle_aveugle/GUIDE_v7.txt), strict agreement | 51/60 (85.0%, Wilson 95% CI 73.9% to 91.9%) |
| Rule typing [v30](results/rules_control_v30.json), [guide v7](archive/work_l4v/work_l4v30/controle_aveugle/GUIDE_v7.txt), compatible agreement | 53/60 (88.3%, Wilson 95% CI 77.8% to 94.2%) |
| Rule typing [v31](results/rules_control_v31.json), [guide v8](archive/work_l4v/work_l4v31bis/controle_aveugle/GUIDE_v8.txt), strict agreement | 48/60 (80.0%, Wilson 95% CI 68.2% to 88.2%) |
| Rule typing [v31](results/rules_control_v31.json), [guide v8](archive/work_l4v/work_l4v31bis/controle_aveugle/GUIDE_v8.txt), compatible agreement | 50/60 (83.3%, Wilson 95% CI 72.0% to 90.7%) |
| Descriptive total across both samples, strict agreement | 99/120 (82.5%, Wilson 95% CI 74.7% to 88.3%) |

**Sampling population.** The [47,620 published rules](results/rules_corrections_v30.json) comprise 27,879 main rules, 9,635 enumeration items and 10,106 table rows automatically labelled `bareme` outside the guide. One schedule may span several rows.

Of the 27,879 main rules, [17,933 were identified by direct reading](results/rules_stats.json) of the CGI and its annexes. These formed the starting population for both draws. The other 9,946 main rules were excluded. Each draw selected 60 rules after excluding earlier samples. The two samples show **about 80 to 85% strict agreement**. These rates do not apply to all published rules. The 90% target was missed.

Rules classified using the guide retain their v7 labels. A language model checked the labels blind under v7 in v30, then used candidate guide v8 on 60 new rules in v31. This release does not adopt v8. Two different samples under different guides cannot establish that v8 improves typing.

According to the [historical record](archive/work_l4v/work_l4v31bis/README.md), none of the proposed label changes concerned the v31 sample. The 182 archived key files allow the typing scores to be reproduced. Rules covered by those keys cannot be used in a future blind check. This does not imply that all other experimental files are distributed.

Strict agreement requires matching primary labels. Compatible agreement also counts a match on an alternative label for an ambiguous passage. The review and labelling tools belong to the same model family and may share errors. The margin is about ± 9 percentage points (the rounded mean of the half-widths of the two separate strict agreement intervals). The pooled interval has a half-width of about 6.8 percentage points. These figures describe agreement between readings and cannot establish legal accuracy. See the [blind check summary](results/controles_aveugles.json).
<!-- /chiffres -->

The internal L4 tracker counted 17,932 directly read rules out of the 17,932 main rules in its frozen population. Its denominator is not the 27,879 main rules of this edition. The [v30 correction record](results/rules_corrections_v30.json) counts 17,940 direct entries, seven of which are outside the scope of prescriptions, leaving the published 17,933. The exact source of the one-rule difference from the frozen L4 population has not been established.

The [LEGI report](results/fraicheur_20261213/bilan.json) and [change table](results/diff_fraicheur_20261213.csv) compare the XML records at the two dates. “Since corrected” means the finding disappeared and a legal act explains the version change, including repeal. The [historical register](data/faults_final.json) also draws on a separate corpus. Its figures should be read separately. The theorem count covers `CgiLean/` and excludes the independent Lean project in the dated report.

## Review documents

See the [methodology summary](docs/note/METHODOLOGY-SUMMARY.pdf), [French methodology note](docs/note/NOTE-METHODOLOGIQUE.pdf) and [30 records for review](docs/echantillon/ECHANTILLON-30.pdf). The sample keeps all 30 original records, including 26 active, 3 with a future date and one excluded (`REF-01-0024`). Explanations in the sample are drafts.

The [review of older sources](docs/OLD-SOURCES.md) lists the versions confirmed to cover 11 December 2026 and the cases still awaiting review.

Run `tools/note/construire.sh` to regenerate the [figures](docs/note/chiffres.json), HTML and PDF files offline. For PDF rendering, `PYTHON_PDF` can point to a separate interpreter with ReportLab, lxml and pypdf. The reference editions use ReportLab 4.4.9, lxml 6.1.1 and pypdf 6.21.4 with Arial, Georgia and Courier New on macOS. Output bytes may differ with DejaVu on Linux. Run `python3 tools/note/empreintes.py` to check the [document hashes](docs/publication/NOTE.sha256) without regenerating the files.

## Planned human review

<!-- relecture -->
**Pending** · The 20 plain-language explanations and the planned human Légifrance review are pending. At least 28/30 findings must conform.
<!-- /relecture -->

The historical sample and the [copy submitted to the reviewer](docs/echantillon/RELECTURE-JURISTE-30.pdf) each have 16 pages. They share 29 findings; the submitted copy replaces REF-01-0024 with HIE-01-0029. A conforming finding must pass both source-and-date verification and classification (including substitution clauses). A discrepancy or unresolved finding remains in the denominator. The project AI’s documentary check found 24 conforming, 4 discrepancies and 2 unresolved; it is not the human review.

Calc remains separate in `CgiLean/Calc/`: 94 checks of the encoded arithmetic, not tax liability. Lint accounts for 106 declarations.

## Rebuild the dated results

The rebuild requires a POSIX shell, Python 3.11 or later, the system library `libarchive` and the [Lean with Lake](https://lean-lang.org/install/) (version pinned in `lean-toolchain`) already on your `PATH`. The directory must support symbolic links. Repository checks also use Git and Bash. Allow at least 26 GiB of free space, including a 25 GiB reserve. The reference environment uses Python 3.14.3 and SQLite 3.53.4. Binary output may vary across library versions.

1. Prepare an isolated Python environment with the [pinned packages](requirements.txt). Given local packages in `../wheels/`, run `python3 -m venv .venv`, then `. .venv/bin/activate` and `python3 -m pip install --no-index --find-links ../wheels -r requirements.txt`.
2. Gather the previously downloaded archives from [DILA's public LEGI directory](https://echanges.dila.gouv.fr/OPENDATA/LEGI/). Append each filename alone to this base URL. Put `Freemium_legi_global_20261108-140000.tar.gz` in `../legi/` and all increments in `../legi/increments/`. The [archive manifest](docs/publication/ARCHIVES.sha256) lists local paths and expected SHA-256 digests. Keep the files compressed.
3. Run this offline command from the repository root.

```sh
tools/reconstruire.sh --legi ../legi --sortie ../reconstruction
```

The [rebuild](docs/FRAICHEUR-LEGI.md) verifies the archives, reruns extraction and checks, builds the dated proofs and checks the outputs in the [versioned SHA-256 list](results/sha256_fraicheur_20261213_a.txt), accounting for the [report caption](#verify-the-report-checksum). It also recalculates the v29, v30 and v31 assessments and the summary, verified against a [separate list](results/sha256_controles_aveugles.txt). [The L4 archive](archive/work_l4v/README.md) preserves the working folders. Historical identifiers, annotations and archived answers remain fixed inputs. Rebuilding does not recreate past readings. The script builds the update list required by the catalogue. Omitting `--sortie` writes verified files to `results/`, `catalogue/` and `CgiLean/`.

Git references in earlier analyses identify development stages. This distribution has its own history. Completed assessments can be checked using the included records. Earlier classification experiments and comparisons outside LEGI are outside the scope of this rebuild.

## Verify

```sh
tools/ci.sh
```

Local checks run the Python tests, the check for shifts between batches (v18) in a disposable copy, `lake build`, the proof audit, mutation tests, document checks and a privacy scan. Any failure stops the run. Use `python3 tools/publication/chiffres.py --check` to check the guides, README figures, licences, licence references in the review documents and the citation abstract. Omit `--check` to refresh the generated sections.

### Python checks on Linux

The Python test suites were rerun under Python 3.12.16 with the default start method. Only the eight targeted extraction and second-review tests were rerun here with the defaults of Python 3.11.18 and 3.13.18. Neither version has a verified full rerun for this edition.

On Python 3.14.3, in an environment that prohibits creation of `AF_UNIX` sockets, these parallel tests fail before running application work. [Python defaults to `forkserver` on Linux starting with 3.14](https://docs.python.org/3.14/library/multiprocessing.html#contexts-and-start-methods). The eight targeted tests pass with forced `fork`; this does not replace a native CI run with `forkserver`. The reference replay dependencies are pinned for Python 3.14.3 in [requirements.txt](requirements.txt).

### Verify the report checksum

The caption of the [13 December report](results/fraicheur_20261213/index.html), updated on 16 December 2026, explains that the review retained 261 of the 265 confirmed findings and excluded 4. The [rebuild guide](docs/FRAICHEUR-LEGI.md#vérifier-le-bilan-sans-les-archives-legi) lists the full SHA-256 hashes. Run the command for your copy from its root directory.

**Working copy before release.** The historical lists `results/sha256_fraicheur_20261213_a.txt` and `results/sha256_fraicheur_20261213_b.txt` retain the original hash (`9599add4…`). Checking either list directly fails only for this page. For the annotated page (`6785cbc8…`), `tools/reconstruire.py` and CI use `docs/publication/BILAN.sha256`.

```sh
(cd results && shasum -a 256 -c ../docs/publication/BILAN.sha256)
```

**Distributed edition.** The same command checks the anonymised page against the hash in the distributed copy (`af5d62a5…`). To verify all 238 files, including the page, use either of the two lists in that copy.

```sh
(cd results && shasum -a 256 -c sha256_fraicheur_20261213_a.txt)
```

## Cite and contribute

Example for one record, including the observation date and article version.

<!-- citation -->
Samuel De Queiroz (Prompt ID), *CGI Lean*, version 1.0.0. LEGI, 2026-12-13, CGI, Annex II, art. 286 I, `LEGIARTI000038668407`, `HIE-01-0002`.
<!-- /citation -->

See [CITATION.cff](CITATION.cff) and [CONTRIBUTING.md](CONTRIBUTING.md).

## Licensing

<!-- licence -->
[Code](LICENSE) is licensed under Apache-2.0 and [project data](LICENSE-DATA) under the Etalab Open Licence 2.0.
<!-- /licence -->

Contains information from DILA's LEGI database under the Open Licence 2.0. The source texts retain their own terms of reuse. See [NOTICE](NOTICE) for the update date and attribution.
