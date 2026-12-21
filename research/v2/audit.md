# Phase 1 audit | 21 December 2026

The [v1 provenance table](../results/final-goldset-results.md) records the original runtime and package versions. The archive SHA-256 matched that table. The run used project 9af7f4eadeb58f43a7da70beb60229a01485d2a4, protocol d54f9fbeac811c62957ad3d36a64933e58caaf5d, Goldset fe4f9bfbcb46637481242af2315c6b59951710b4 and Qwen2.5-Coder-7B-Instruct c03e6d358207e414f1eca0bb1891e29f1db0e242.

Run `python research/v2/inventory.py PATH_TO_PRIVATE_ZIP` from the repository root. Compare inventory.csv with [replay.csv](replay.csv), which preserves original statuses and adds private replay verdicts. Candidate code and raw worker logs stay private. All 56 nonempty responses matched the 28 verified fingerprints in both arms, repository, parent, fix, granularity and recorded status. Two preflight exclusions had no candidates.

## Final Phase 1 decision

All 56 historical candidates were accounted for. Of the 28 task pairs, 19 met preflight. Neither arm produced a verified pass on these 19 pairs. One eligible target-only outcome remains unresolved. The audit is complete under the plan's missing-evidence rule. These findings apply to the archived v1 outputs only. They cannot establish whether retrieval helps in the proposed experiment.

| Eligible replay outcome | Target only | BM25 |
|---|---:|---:|
| Syntax or indentation error | 10 | 13 |
| Exactly unchanged | 2 | 3 |
| Designated assertion failed | 4 | 3 |
| Collection failed after replacement | 2 | 0 |
| Unresolved | 1 | 0 |
| Verified regression pass | 0 | 0 |
| Total | 19 | 19 |

Eighteen pairs have determinate outcomes on both sides. Both arms failed on all 18. In the remaining pair, python-engineio, the target-only file contained close but omitted Socket. The worker loaded the correct source digest. The test raised AttributeError at line 318 before calling any target function. The missing execution trace prevents a verified verdict. The BM25 candidate failed compilation. Counting the unknown first as failure and then as success bounds the BM25 minus target-only difference at **−5.26 to 0 percentage points** across 19 pairs. These are sensitivity bounds, not confidence intervals.

## Coverage and evidence

The [private replay summary](private_evidence.csv) contains 162 sanitized worker reports. Join [replay.csv](replay.csv) by fingerprint and the arm followed by 1 or 2. Unchanged candidates use the buggy controls instead. Each task had two buggy and two developer checks (112 reports). Of 56 candidates, eight were identical to the buggy target and were rejected without rerunning unchanged code. The other 48 received a first probe, including compilation. Both apparent passes received fresh repeats. All 116 overlapping public and private reports agreed on disk digest and verdict. No infrastructure failure required another generation or retry.

All 26 file targets matched whole original files. All 30 function or class targets matched Python syntax tree boundaries. The archived test IDs matched the manifest. Fourteen extracted responses contained triple-backtick markers. All 14 failed compilation. Unprocessed responses are unavailable, so attribution to generation or extraction is uncertain. No text was repaired before replay.

The 30 historical setup failures were individually reviewed. All 15 BM25 replacements and 11 target-only replacements failed compilation. The remaining four target-only replacements failed collection. For pyee and Adafruit_Blinka the controls ran and the changed modules omitted EventEmitter and SPI respectively. For wireup and cachetools the controls did not meet the assertion rule. Those two diagnoses remain outside scoring. The original v1 tracebacks are unavailable.

## Public controls and exclusions

[Public run 50732823801](https://github.com/pisalaarti05/mtech-bug-fix-agent/actions/runs/50732823801) produced [116 public reports](preflight.csv). Nineteen pairs met the strict preflight. Six did not have the required assertion outcome (wireup, conductor, tinyio, cachetools, python-pathfinding and rstr). Two lacked verified target imports or execution (oh-my-hermes and claude-code-auto-memory). The frozen deepmerge ID ends at an incomplete parameter, so pytest collected zero tests. No substitute IDs were used. Review these exclusions before designing a new sample. Do not infer that the repositories themselves are defective.

Within the excluded nine pairs, five candidates failed compilation, three were unchanged and two passed diagnostically. Eight remain unresolved. These include conductor (NameError in both arms), deepmerge (invalid selector in both), claude-code-auto-memory (unverified import or execution in both) and the two collection cases described above. Exclusions and unknowns are never counted as successes.

## Disputed cases and worker design


The [disputed-case run](https://github.com/pisalaarti05/mtech-bug-fix-agent/actions/runs/50732392540) produced [12 reports](controls.log.txt). The worker ran CPython 3.13.18 with pytest 8.4.2. Dependencies were installed during image build. Each invocation started a fresh non-root container without network, credentials, capabilities or personal mounts. Only a disposable source tree was mounted read-only. The limits were one CPU, 768 MiB memory, 48 processes, 64 MiB temporary storage and 120 seconds per command. The runner overlaid the developer test file on the buggy revision. It forced compilation from source and recorded the loaded path, digest, module call count and exact pytest phases. Counts cover the module, not necessarily every changed line.

* **boolean.py**. Both buggy controls failed the named assertion at line 781. Both developer controls passed. Both archived replacements were the same 3,150 characters against a 54,350-character file. The first line contains an unterminated string. Both hit 3,072 input and 768 output tokens. These limits do not prove why v1 accepted the files. Reject the historical passes. The private Docker run confirmed SyntaxError at line 1 twice, once per arm.
* **python-pathfinding**. Both archived digests equal the public developer module after stripping outer whitespace. This allowed the runner to materialize identical bytes on the buggy checkout without publishing the archive. Both arms passed twice. The buggy control consistently raised AttributeError at world.py line 16 when calling cleanup on an integer. The developer control passed twice. The plan requires a buggy assertion failure, so these are diagnostic passes only.

## What v1 could not establish


[run_goldset_record](../../src/bugfix_agent/benchmark.py) strips whitespace and a matching outer fence before saving model_response. Original raw text cannot be reconstructed reliably. Pinned [Goldset](https://github.com/andysalvo/goldset/blob/fe4f9bfbcb46637481242af2315c6b59951710b4/goldset/exec.py) replaces the first literal match. Its pytest subprocess uses a file and a bare-name -k expression, then parses failures from output. The caller accepts a runnable outcome with an empty failure set. These checks do not establish exact node coverage, loaded source identity or execution. The archive cannot distinguish package shadowing, bytecode reuse, incorrect substitution or verdict parsing.

## Reproduction

The completed private run used the Windows launcher at 1a97b3e, Python 3.13.18 in Docker and pytest 8.4.2. The original private log has SHA-256 7d290fbdc924109d93b81dfbbf1c28c2336bfe6313cec9993a2522205cea0b6f. The local image ID was sha256:2563b831e1adabf14ad77e5116feefcf0bb470f9314469eed93323b1d0ecf3c4. Retain these files privately.

Run Run-Private-Replay.cmd with the frozen ZIP in Downloads on a Windows Docker Desktop host. On Linux use private_replay.py with the ZIP path. To regenerate the final sanitized records from a complete private log, run from the repository root with the actual paths substituted.

```sh
python research/v2/verify_private.py PRIVATE_LOG PRIVATE_ZIP
python research/v2/replay_summary.py
PYTHONPATH=src python -m unittest discover -s tests
```

Six offline tests passed. The earlier reconcile.py builds the intermediate public screening ledger only. Run it in a separate working tree to avoid overwriting the final ledger. Future experiments should save raw and applied digests separately, retain exact pytest IDs and validate control failures before generation.
