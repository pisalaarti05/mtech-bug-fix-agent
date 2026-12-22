# Evidence review for the single-agent paper

22 December 2026. Proposed title: Evaluating AI Bug-Fix Suggestions on Controlled Python Functions. [Primary comparison](DEEPSEEK.md) and [paired review](PAIRED.md).

## Guide feedback

| Concern | Evidence and limits |
|---|---|
| M1 Sample | 50 defective functions and 20 clean controls across five families. Count 70 distinct cases, not 280 independent tasks. No population-level claims. |
| M2 Test validity | [Controls](README.md) reproduced every fault. All 153 reference checks and 61 clean checks passed. The 47 eligible primary proposals had isolated trials. Keep the old 3.57% out of comparisons. |
| M3 Retrieval | Common visible inputs and Ruff hints support a configuration comparison. Retrieval benefit remains untested here. |
| M4 Truncation | One bounded function replacement. Include malformed responses and limit stops in the denominator. DeepSeek 6.7B hit 34 limits. |
| M5 Comparison | Four configurations plus Ruff. No retries or feedback in the primary trial. CPU timing includes loading and GPU generation excludes setup. Avoid speed rankings. |
| m1 Title | Limit title and conclusions to controlled Python functions. |
| m2 Literature | Still needed before submission. Review empirical repair, validation and output constraints. |
| m3 Versions | Python 3.12.10 for local evaluation and isolated repair checks. Colab 3.13.18 generated responses only for DeepSeek 6.7B. |
| m4 Figures and table | Prepare a workflow diagram, outcome chart and per-case appendix with separate diagnosis and repair verdicts. |

## Public source pilot

[Five pinned files and measurements](public-sample.json) from the earlier feasibility cohort. We deliberately selected one known affected module per project using the later fix. This retrospective exercise cannot measure independent discovery. We checked each license and Git blob identity. RepoWise scanned 67 functions without errors using Ruff 0.11.12. No third-party code was executed.

| Project | Functions | Warnings | Scan seconds |
|---|---:|---:|---:|
| [andialbrecht/sqlparse](https://github.com/andialbrecht/sqlparse/blob/acd8e5817b5be5f9b9a7b159c1bacc45179f4e44/sqlparse/engine/statement_splitter.py) | 4 | 0 | 0.5485 |
| [alvarofpp/validate-docbr](https://github.com/alvarofpp/validate-docbr/blob/c3789082c017c5c27cb4303ea65c3fa93b0e4905/validate_docbr/CNPJ.py) | 6 | 0 | 0.0605 |
| [mahmoud/boltons](https://github.com/mahmoud/boltons/blob/55dfe5077bcb5fa76611b5f2a557ea6c442ad87c/boltons/strutils.py) | 42 | 2 | 0.0817 |
| [colcon/colcon-core](https://github.com/colcon/colcon-core/blob/250164b8e3a88497deb68d5168a11c5e7707a04f/colcon_core/package_descriptor.py) | 7 | 0 | 0.0616 |
| [jd/tenacity](https://github.com/jd/tenacity/blob/d4e868d6b8368c00b5a1fad54de36c2c8c3a0fb3/tenacity/_utils.py) | 8 | 0 | 0.0582 |

Manual inspection of boltons confirmed an unused builtins import at line 38 and two values assigned to the same formula key at line 286. The last value overwrites the first. Neither warning addresses the [singularization change](https://github.com/mahmoud/boltons/commit/1e61524a798ea73632029a013a7686036d5c126f). No warning identified any of the five historical fixes. No precision estimate follows.

Using current issue titles for retrospective navigation, [sqlparse #826](https://github.com/andialbrecht/sqlparse/issues/826) ranked the changed method first of four. [validate-docbr #76](https://github.com/alvarofpp/validate-docbr/issues/76) ranked validate second of six, after generate. These rankings are within known files only. Issue edits are possible. Exclude both from prospective scoring without verified pre-fix text.

## Full repository scans

All five pinned archives completed. The [scan ledger](public-scans.json) records report hashes, files, warnings, timings and exclusions. We recomputed the totals and checked the five pilot files against the full scans. Each reproduced its original findings. The pilot is a subset of these data.

| Project | Python files | Functions | Maintenance | Potential bugs | Scan seconds |
|---|---:|---:|---:|---:|---:|
| [andialbrecht/sqlparse](https://github.com/andialbrecht/sqlparse/tree/acd8e5817b5be5f9b9a7b159c1bacc45179f4e44) | 36 | 524 | 2 | 1 | 1.2753 |
| [alvarofpp/validate-docbr](https://github.com/alvarofpp/validate-docbr/tree/c3789082c017c5c27cb4303ea65c3fa93b0e4905) | 24 | 121 | 0 | 0 | 0.7752 |
| [mahmoud/boltons](https://github.com/mahmoud/boltons/tree/55dfe5077bcb5fa76611b5f2a557ea6c442ad87c) | 64 | 1392 | 26 | 5 | 2.6228 |
| [colcon/colcon-core](https://github.com/colcon/colcon-core/tree/250164b8e3a88497deb68d5168a11c5e7707a04f) | 136 | 695 | 5 | 0 | 4.4173 |
| [jd/tenacity](https://github.com/jd/tenacity/tree/d4e868d6b8368c00b5a1fad54de36c2c8c3a0fb3) | 21 | 446 | 0 | 0 | 0.7159 |
| Total | 281 | 3,178 | 33 | 6 | 9.8065 |

Run Scan-Public.cmd from repowise to reproduce the scans. The runner checks the license and affected source blob against [the pins](public-sample.json). Timings exclude archive download and extraction. Ruff 0.11.12 used 11 rules with inline suppressions ignored. All five reports recorded zero skipped paths, archive exclusions and scan errors. Tests are included. The 39 warnings are locations for review. Multiple warnings can share a line.

[Manuscript draft](RESULTS_DRAFT.md)
