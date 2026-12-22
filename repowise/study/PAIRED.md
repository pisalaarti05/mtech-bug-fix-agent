# Phase 6 | Paired diagnosis review, 22 December 2026

The [student batch](gpu/repowise70-results.jsonl) matched its [manifest](gpu/repowise70-manifest.json) and the same 70 frozen requests used on CPU. All 70 generations ended normally on a Tesla T4. Median GPU generation took 5.2244 seconds. Peak reported allocation was 5.62 GiB. GPU setup took 248.56 seconds. CPU timings include loading and are not directly comparable.

| Measure | Ruff | 1.5B with Ruff evidence | 7B with Ruff evidence |
|---|---:|---:|---:|
| Credited diagnoses / 50 | 30 | 0 | 45 |
| Recorded alarms / 20 clean | 0 | 2 | 8 |
| Unusable clean decisions | 0 | 18 | 0 |
| Eligible changes on defects | 0 | 1 | 46 |

The 1.5B result reflects the response interface. 46 faulty cases lacked usable diagnoses and four reported the wrong line. Do not interpret missing decisions as correct abstentions. Post-hoc triple-quote recovery is excluded.

## How the cases were reviewed

[Case ledger](comparison.json) and [replay code](repairs.py). A diagnosis requires parseable JSON (one Markdown JSON block allowed), the intended defect type in the issue or reason, and exact faulty line. This is a single assistant review, pending independent sign-off. The script records the adjudication for these two pinned batches only. It does not infer semantic correctness for new batches.

The 7B model got 10/10 each on undefined names, mutable defaults, duplicate keys and aggregation, and 5/10 on boundaries. Its 45 matches included all 30 flagged by Ruff plus 15 of the other 20. The paired detection counts versus Ruff are 15 additional hits, zero losses, 30 joint hits and five joint misses. Both models saw Ruff hints. Avoid claims about unaided detection or generalization to real repositories.

- RW003, RW010 and RW053 abstained. RW024 named the wrong line. RW011 reversed the equality behaviour despite suggesting the right operator.
- RW044 identified the mutable default at the right line but its replacement contained literal backslash escapes and failed parsing. Detection and repair are separate outcomes.
- RW005 and RW006 also contained invalid replacements. Both still raised alarms on clean code, alongside six valid previews. The other 12 controls received abstentions.
- A correct category does not guarantee every explanation is accurate. For example, RW007 identified the repeated key but misstated the result for False.

## Docker results on 22 December 2026

All 47 [saved trials](repairs.jsonl) matched the ordered model and case IDs, payload digests, image and expected test counts. From repowise run `python -B -m study.repairs --report` to check the saved records without executing candidate code.

| Configuration | Passing proposals | Individual checks passed | Repairs across 50 faults | Both diagnosis and repair |
|---|---:|---:|---:|---:|
| 1.5B with Ruff evidence | 1/1 | 3/3 | 1/50 (2%) | 0/50 |
| 7B with Ruff evidence | 46/46 | 140/140 | 46/50 (92%) | 44/50 (88%) |

The 7B repairs covered 10 undefined names, 10 duplicate keys, 9 mutable defaults, 7 boundaries and 10 aggregations. Of the 20 defects without Ruff warnings, 17 had passing repairs. On paired repair outcomes the 7B configuration alone succeeded on 45, both on RW022, and neither on four. The four untested 7B faults were three abstentions and one invalid replacement. All were retained in the denominator.

Guide review. These are observed passes on synthetic tests. The 47 proposals include two alternatives for RW022, so they cover 46 distinct faults. Report 92% for the 7B configuration alongside the 8/20 clean false alarms. The tests do not prove correctness on unseen inputs, and the 1.5B formatting failures limit conclusions about model ability.

Viva question. How can repairs exceed diagnoses? RW011 and RW024 passed despite an incorrect explanation or line. RW044 received diagnosis credit but had no runnable replacement. The smaller model also fixed RW022 while reporting the wrong line. A passing test and a correct diagnosis are separate criteria.

## Reproduce the isolated run

Start Docker Desktop in Linux mode and run Verify-Repairs.cmd from repowise in the normal Windows session. This uses the previously verified image and saves private-phase6/repairs.jsonl beside the checkout. It resumes completed rows. A Docker error stops the run. Keep any error for review.

The 47 reviewed payloads are pinned. Each receives a separate non-root, read-only container with no network, no host mounts and CPU, memory and process limits. P means pass, F wrong value or type and E a candidate exception. Tests retain order for mutable defaults. No generated code runs on the host. Clean alarms are never repairs.

Viva question. Why keep approval in the application? The larger configuration identified additional defects but also challenged eight correct functions. A preview needs tests and human review before any change.
