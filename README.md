# Cohort Lens

**Does another submitter document the server configuration you are about to pilot?** Cohort Lens checks the accelerator, node layout, CPU and software stack together. It shows where the evidence ends and drafts a question for the vendor.

[Download the offline report](Cohort-Lens.html) · [Read the research note](RESEARCH.md) · [Inspect the protocol](PROTOCOL.md)

On GitHub, use **Download raw file** on the HTML page. Open the saved file with JavaScript enabled. Search, comparisons and TXT export work offline. Only the source links need a network connection.

## Try the eight-device B300 example

Choose **Split matches**, select **NVIDIA · B300-SXM-270GBx8_TRT**, then switch between **CPU · Oracle** and **Stack · GigaComputing**. The first record matches the CPU fields. The second matches the software fields. Neither covers both. Choose **Save request** to download a question about the selected configuration. Nothing is sent to the vendor.

## What matched?

In a single [pinned snapshot](https://github.com/mlcommons/inference_results_v6.1/blob/6623c6c8bac460c46a8768ac261bc0889c9c7f13/summary.csv), **47/50** eligible platforms had another submitter using the same accelerator label. **4/50** had a peer matching every core field. Those four platforms formed two unordered pairs.

| Conditions met by one record from another submitter | Platforms with support |
| --- | ---: |
| Same accelerator label | 47/50 |
| Same label and node layout | 41/50 |
| Same label, layout and CPU | 18/50 |
| Same label, layout and software stack | 12/50 |
| Same label, layout, CPU and software stack together | 4/50 |

The CPU and stack rows are parallel checks. Adding them would double-count some platforms. Three platforms had each kind of support separately, with no single peer satisfying both. Exact agreement on declared fields cannot establish equivalent runtime behavior.

**Scope.** Metadata from the MLPerf® Inference v6.1 Closed Datacenter GPT-OSS-120B Server benchmark, Available, Tokens/s, retrieved 28 December 2026 UTC. We selected 53 of 492 records. We held two mixed-accelerator configurations and one OS disclosure conflict for review. The remaining 50 platform records came from 22 submitter labels. These unverified counts describe metadata coverage. No performance scores are presented.

## Reproduce the report

Use Python 3.11 or later with SQLite. The CLI and verifier use the standard library and run on CPU. From the repository root in a clean checkout, run

```sh
python3 lens.py --fetch
python3 verify.py --fetch
LENS_CACHE=source-cache LENS_VERIFY=source-cache python3 -m unittest -v
```

The first command writes `review/index.html` and `review/cohorts.json`. The second checks the report against a different representation of the same upstream publication. The final command runs **18 tests** with both caches available. The environment variable syntax above is for POSIX shells.

Expected output from the first two commands

```text
50 eligible of 53 in scope. Joint support for 4.
review/index.html
Checked 53 run summaries and weight declarations. SQL verified 50 records, 2 pairs, 3 split cases.
```

### Three layers of evidence

1. **Source integrity.** [sources.json](sources.json) pins the CSV and 53 system files to a single commit and one SHA-256 per file. The CLI checks the declared system fields against their JSON descriptions. Duplicate or inconsistent paths and unexpected bytes stop the audit.
2. **Matching logic.** Synthetic tests cover wrong scenarios, units, tiers, divisions, availability, inferred runs, mixed hardware, inconsistent counts, missing fields, repeated submitters and disjoint matches. The snapshot test locks in the published coverage counts. A negative test changes an aggregate to ensure the verifier rejects it.
3. **Independent recount.** [verify.py](verify.py) uses the JSON summary, system files, 53 measurements files and 53 short run summaries pinned in [verification.json](verification.json). It checks the scenario, mode, validity marker, performance sample count and weight declaration. SQLite recomputes the six support counts for each platform and checks aggregate coverage, status counts and pair totals. This tests the analysis using the same underlying submissions. It does not certify submissions or reproduce inference runs.

### Offline repeat and checks

The network is opt-in. With `--fetch`, missing files are retrieved from the pinned public GitHub revision. The first pass downloads 54 files, and the verifier adds 107 more. Both use `source-cache/` unless you pass `--cache PATH`. Keep cached inputs and generated JSON local. The CLI refuses an existing output directory. Exit code 0 means completion and 2 means a CLI input or source error. A failed verification exits nonzero.

```sh
python3 lens.py --out repeat
python3 verify.py --report repeat/cohorts.json
cmp repeat/index.html Cohort-Lens.html
```

With no cache variables, `python3 -m unittest -v` runs 16 offline tests and skips two integration tests. Optional development checks require Ruff, Playwright for Python and a Chromium executable.

```sh
ruff check --isolated .
ruff format --isolated --check .
python3 qa_browser.py Cohort-Lens.html --chromium /path/to/chromium
```

Tested on Linux with Python 3.12.16, Ruff 0.17.8, Playwright 1.62.0 and Chromium 143.0.7499.0. The browser check covers 393 selection states at each of 1440, 390 and 320 pixels, including search, filters, source attribution and vendor request export.

## Reading the output

A platform is a submitter and platform identifier. Support counts distinct **other** submitter labels with at least one qualifying record. A node layout includes node count, accelerators per node and total accelerators. The CPU profile includes model, processors per node and reported cores. The stack includes the full framework declaration, OS and weight type. Matching ignores case and repeated whitespace. Both model fields and the [workload accuracy requirement](https://github.com/mlcommons/inference_policies/blob/d3eba2f21026d868ad65cdcad2bb81e4a17ce3d3/inference_rules.adoc#L271) stay fixed.

In the local JSON, `witnesses[].index` is a zero-based index into `records`. A `shape` entry stops at a different node layout. A `recipe` entry lists differing CPU or stack fields. A `joint` entry lists only extra differences. The HTML replaces long fields with short fingerprints for display. The comparison uses full normalized strings.

## Limits and rights

Submitters may share implementations. Descriptions can omit runtime details or mention packages for other workloads. Names and units are never guessed or converted. These counts describe one voluntary snapshot. They cannot establish individual chip performance, energy use, price, causality or market prevalence. Check the [official change log](https://mlcommons.org/results-change-log/) before acting on the evidence.

Original software and documentation are under the [MIT License](LICENSE). Third-party metadata, data rights and trademarks are excluded. See [third-party notices](THIRD_PARTY_NOTICES.md) and the [source license](SOURCE-LICENSE.md). ChatGPT/Codex assisted with research, implementation, English localization and testing.

Cohort Lens is independent of MLCommons. Result not verified by MLCommons Association. The MLPerf name and logo are registered and unregistered trademarks of MLCommons Association in the United States and other countries. All rights reserved. Unauthorized use strictly prohibited. See www.mlcommons.org for more information.
