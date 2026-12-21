# Phase 1 audit | 21 December 2026

The [v1 provenance table](../results/final-goldset-results.md) records the original runtime and package versions. The archive SHA-256 matched that table. The run used project 9af7f4eadeb58f43a7da70beb60229a01485d2a4, protocol d54f9fbeac811c62957ad3d36a64933e58caaf5d, Goldset fe4f9bfbcb46637481242af2315c6b59951710b4 and Qwen2.5-Coder-7B-Instruct c03e6d358207e414f1eca0bb1891e29f1db0e242.

Run `python research/v2/inventory.py PATH_TO_PRIVATE_ZIP` from the repository root. Compare inventory.csv with [replay.csv](replay.csv), which preserves original statuses and reserves space for adjudication. Only the extracted response digest is published. All 56 nonempty responses matched the 28 verified fingerprints in both arms, repository, parent, fix, granularity and recorded status. Two preflight exclusions had no candidates.

## Initial static screening

Python 3.12.10 compiled archived replacements without executing them. Of 26 file replacements, 8 compiled and 18 raised syntax or indentation errors. The 30 function replacements require the original enclosing modules. Repeat under the test interpreter before adjudication.

| Historical passes | Target only | BM25 | Remaining uncertainty |
|---|---|---|---|
| boolean.py (327ccfcf29deb3e4) | SyntaxError line 1 | SyntaxError line 1 | Both start mid-expression. Which bytes did pytest load? |
| python-pathfinding (ef8289b71c6cbf6a) | Compiles | Compiles | Did the designated tests execute the modified module? |

## Where evidence is missing

[run_goldset_record](../../src/bugfix_agent/benchmark.py) strips whitespace and a matching outer fence before saving model_response. Original raw text cannot be reconstructed reliably. Pinned [Goldset](https://github.com/andysalvo/goldset/blob/fe4f9bfbcb46637481242af2315c6b59951710b4/goldset/exec.py) replaces the first literal match. Its pytest subprocess uses a file and a bare-name -k expression, then parses failures from output. The caller accepts a runnable outcome with an empty failure set. These checks do not establish exact node coverage, loaded source identity or execution. The archive cannot distinguish package shadowing, bytecode reuse, incorrect substitution or verdict parsing.

At the first checkpoint the offline gates validated supplied evidence only. Run PYTHONPATH=src python -m unittest discover -s tests on POSIX. Two synthetic tests passed locally. Next instrument the worker to collect actual evidence, verify function boundaries, repeat preflight and replay both disputed pairs first. Review all 30 setup failures separately. No isolated worker was available locally. No candidate was executed, no root cause established and all 56 verdicts remain unresolved.

## Isolated replay checkpoint

The [disputed-case run](https://github.com/pisalaarti05/mtech-bug-fix-agent/actions/runs/50732392540) produced [12 reports](controls.log.txt). The worker ran CPython 3.13.18 with pytest 8.4.2. Dependencies were installed during image build. Each invocation started a fresh non-root container without network, credentials, capabilities or personal mounts. Only a disposable source tree was mounted read-only. The limits were one CPU, 768 MiB memory, 48 processes, 64 MiB temporary storage and 120 seconds per command. The runner overlaid the developer test file on the buggy revision. It forced compilation from source and recorded the loaded path, digest, module call count and exact pytest phases. Counts cover the module, not necessarily every changed line.

* **boolean.py**. Both buggy controls failed the named assertion at line 781. Both developer controls passed. Both archived replacements were the same 3,150 characters against a 54,350-character file. The first line contains an unterminated string. Both hit 3,072 input and 768 output tokens. These limits do not prove why v1 accepted the files. Reject the historical passes. The malformed archived bytes were screened locally, not imported on CI.
* **python-pathfinding**. Both archived digests equal the public developer module after stripping outer whitespace. This allowed the runner to materialize identical bytes on the buggy checkout without publishing the archive. Both arms passed twice. The buggy control consistently raised AttributeError at world.py line 16 when calling cleanup on an integer. The developer control passed twice. The plan requires a buggy assertion failure, so these are diagnostic passes only.

### Collection review

The [candidate ledger](replay.csv) records all 15 setup failures per arm individually. Of 30, 28 were logged as collection errors and two as conftest import problems (wshobson/agents). Full-module compilation failed for 11 target-only and 15 BM25 replacements. The four compiling target-only replacements removed SPI, EventEmitter or DependencyContainer, or renamed _DescriptorBase. These are observed structural defects. The original collection tracebacks are unavailable, so their precise historical causes remain uncertain.

## Full preflight and sensitivity

[Run 50732823801](https://github.com/pisalaarti05/mtech-bug-fix-agent/actions/runs/50732823801) at dc553c8 produced [116 reports](preflight.csv). Each of 28 tasks had two buggy and two developer runs, plus four pathfinding diagnostic runs. The two original v1 preflight exclusions remain outside this audit. The runner removed links and cached bytecode before mounting case trees. All 56 passing control or diagnostic reports have matching load and disk digests and observed module calls. These include developer fixes and do not represent 56 model successes.

Nineteen pairs met the strict preflight. Six did not have the required assertion outcome (wireup, conductor, tinyio, cachetools, python-pathfinding and rstr). Two lacked verified target imports or execution (oh-my-hermes and claude-code-auto-memory). The frozen deepmerge ID ends at an incomplete parameter, so pytest collected zero tests. No substitute IDs were used. Review these exclusions before designing a new sample. Do not infer that the repositories themselves are defective.

| Screening decision | Target only | BM25 |
|---|---:|---:|
| Syntax or indentation error | 12 | 16 |
| Exact no-op | 3 | 5 |
| Diagnostic pass outside scoring | 1 | 1 |
| Unresolved changed module | 12 | 6 |
| Total | 28 | 28 |

Among the 19 eligible pairs, 10 target-only and 13 BM25 modules failed local compilation. Two and three respectively were unchanged. Conditional on those static decisions holding under 3.13.18, target-only successes range from 0 to 7 and BM25 from 0 to 3. The paired BM25 minus target-only difference ranges from -36.84 to +15.79 percentage points. These are missing-outcome bounds, not measured effects. Without transferring local syntax decisions, exact no-ops alone bound the difference from -17/19 to +16/19. No v2 success rate can be reported.

### Reproduction and outstanding evidence

Run screen.py with the private archive and a directory of fingerprint.json objects containing path, content and sha from each parent Git blob. The parent commit is in the frozen manifest. The resulting screen.csv is intermediate. Run reconcile.py with timestamped public job output from the run above to regenerate both ledgers. Join evidence by fingerprint and run. The public log contains no private generated source.

On a private Linux Docker host, run python research/v2/private_replay.py PATH_TO_PRIVATE_ZIP from the repo root. Keep output private until reviewed. The reconstruction helper reproduced all 56 applied digests locally. Only the pathfinding arms have isolated candidate execution evidence. The other 54 need a private run, including confirmation of static rejections under 3.13.18 and diagnostic checks on excluded records. Raw pre-extraction responses were never saved. The v1 boolean.py false acceptance mechanism remains unresolved. Do not advance to Phase 2 until the outstanding evidence has been reconciled.
