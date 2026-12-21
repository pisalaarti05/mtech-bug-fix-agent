# Phase 1 audit | 21 December 2026

The [v1 provenance table](../results/final-goldset-results.md) records the original runtime and package versions. The archive SHA-256 matched that table. The run used project 9af7f4eadeb58f43a7da70beb60229a01485d2a4, protocol d54f9fbeac811c62957ad3d36a64933e58caaf5d, Goldset fe4f9bfbcb46637481242af2315c6b59951710b4 and Qwen2.5-Coder-7B-Instruct c03e6d358207e414f1eca0bb1891e29f1db0e242.

Run `python research/v2/inventory.py PATH_TO_PRIVATE_ZIP` from the repository root. Compare inventory.csv with [replay.csv](replay.csv), which preserves original statuses and reserves space for adjudication. Only the extracted response digest is published. All 56 nonempty responses matched the 28 verified fingerprints in both arms, repository, parent, fix, granularity and recorded status. Two preflight exclusions had no candidates.

## Static screening

Python 3.12.10 compiled archived replacements without executing them. Of 26 file replacements, 8 compiled and 18 raised syntax or indentation errors. The 30 function replacements require the original enclosing modules. Repeat under the test interpreter before adjudication.

| Historical passes | Target only | BM25 | Remaining uncertainty |
|---|---|---|---|
| boolean.py (327ccfcf29deb3e4) | SyntaxError line 1 | SyntaxError line 1 | Both start mid-expression. Which bytes did pytest load? |
| python-pathfinding (ef8289b71c6cbf6a) | Compiles | Compiles | Did the designated tests execute the modified module? |

## Where evidence is missing

[run_goldset_record](../../src/bugfix_agent/benchmark.py) strips whitespace and a matching outer fence before saving model_response. Original raw text cannot be reconstructed reliably. Pinned [Goldset](https://github.com/andysalvo/goldset/blob/fe4f9bfbcb46637481242af2315c6b59951710b4/goldset/exec.py) replaces the first literal match. Its pytest subprocess uses a file and a bare-name -k expression, then parses failures from output. The caller accepts a runnable outcome with an empty failure set. These checks do not establish exact node coverage, loaded source identity or execution. The archive cannot distinguish package shadowing, bytecode reuse, incorrect substitution or verdict parsing.

The offline gates validate supplied evidence only. Run PYTHONPATH=src python -m unittest discover -s tests on POSIX. Two synthetic tests passed locally. Next instrument the worker to collect actual evidence, verify function boundaries, repeat preflight and replay both disputed pairs first. Review all 30 setup failures separately. No isolated worker was available locally. No candidate was executed, no root cause established and all 56 verdicts remain unresolved.
