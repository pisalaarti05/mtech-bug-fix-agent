# RepoWise AI | Phase 0 pilot

21 December 2026 · [Pilot code and evidence](https://github.com/pisalaarti05/mtech-bug-fix-agent/commit/32804225b9e60b2a6ff9167e8f6bbba71d7e221e) · Development cases only

**Conditional GO for the read-only scanner. Hold verified AI repairs, benchmark freeze and release.** The laptop can run short local requests. Keep Ruff findings visible even if AI disagrees. Require human review of every preview. Confirm operation on a physically disconnected laptop and restricted test execution before expanding claims.

## Evidence

Windows x64, Ryzen 5 5500U, 7.35 GiB usable RAM, Python 3.12.10 in a fresh venv. A direct llama.cpp CPU subprocess replaced unavailable Ollama for this experiment. It uses an explicit local file, offline mode and no model server. The shell could not resolve GitHub or PyPI. Browser downloads worked. No whole-device disconnect or network traffic capture was performed. Ollama integration remains untested.

| Development run | Usable / 8 | Previews | Abstentions | Excluded | Median seconds | Peak MiB |
|---|---:|---:|---:|---:|---:|---:|
| [Initial](../../repowise/evidence/initial.json) | 3 | 0 | 3 | 5 | 4.221 | 1705.59 |
| [Reason first](../../repowise/evidence/reason-first.json) | 3 | 2 | 1 | 5 | 4.816 | 1707.57 |
| [Separate bug and abstention formats](../../repowise/evidence/split.json) | 7 | 1 | 6 | 1 | 4.958 | 1708.66 |

All three runs used the same eight examples in alphabetical order. The first used manually supplied expected warnings, then actual Ruff scans confirmed those inputs. The second changed prompt and field order. The third kept the second prompt and constrained the output to the pilot defect categories plus other or none. These are tuning runs with repeated inputs, not independent samples or model comparisons. The schema exposes candidate categories. Freeze a common schema before any scored study.

Usable means a complete structured abstention with explanation or a changed, compilable, single-function preview of the expected name with an in-range location and explanation. This checks form only. One final abstention (c) contradicts its prose. Even excluding that response leaves six. Explanations still require review. The initial run sometimes paired a repair with a clean decision. The second produced fixes for a and c but claimed duplicate keys were forbidden. Python silently retains the last value.

| Test | Original | Ruff | Final Qwen decision | Reference |
|---|---|---|---|---|
| test_a, undefined name | NameError | F821 L2 | Correct line and fix | Pass |
| test_b, shared list | Assertion failed | B006 L1 | Missed | Pass |
| test_c, overwritten key | Assertion failed | F601 L2 | Abstained despite discussing duplicate | Pass |
| test_d, inclusive age | Assertion failed | None | Missed age 18 | Pass |
| test_e, sum | Assertion failed | None | Incomplete JSON at generation limit | Pass |
| test_f, strict threshold | Pass | None | Abstained | — |
| test_g, maximum | Pass | None | Abstained, incorrect extra claim about empty lists | — |
| test_h, fresh list | Pass | None | Abstained | — |

The final preview for a matches the reference text exactly. AI diagnosis count by issue and line is 1/5, with 0/3 clean alarms. AI execution-based repair rate is **unmeasured**. Docker Desktop's engine pipe denied access. Only the fixed, authored fixture sources and references ran in isolated-mode Python subprocesses. Python isolated mode is not a security sandbox. No arbitrary model text was run or applied.

- Two flat fixture scans took 35.44 and 36.33 ms for eight files with identical paths, rules and lines. Four decoys stayed outside the file list. The observed coverage is 3/5 under three selected Ruff rules. This does not test recursive traversal or real project coverage.
- On a disposable copy the known edit and backup took 25.75 ms including the digest check. F821 disappeared, the other warnings remained, and test_a passed in 49.50 ms. Restoring the backup reproduced the NameError in 54.51 ms. Both trees matched the original file hashes.
- The final eight requests took 48.561 s summed, about 9.9 requests/minute. At this mean, 70 similarly short calls would take about 7.1 minutes excluding validation. Each timer includes process launch and model loading after a smoke test. OS file caching may affect results. Peak is the largest Windows process peak working set, excluding Python and other apps. No observed OOM or context shift. Input lengths were 111–134 tokens, context 2048, generation cap 256, greedy, seed 42, four threads. The incomplete answer used 255 decode runs. Do not extrapolate to full repositories.
- Four local tests cover the archived input hashes and classification, denial and missing-key guards before payload construction, continued local operation, interrupted checkpoint recovery, duplicate and mismatch rejection, same-input mock comparison and untrusted edit rejection. No live cloud adapter or second model was tested.
- No paid requests, subscriptions or Colab sessions. Equipment, electricity and bandwidth excluded. The 1.12 GB weight remains in Downloads because D was outside this session's write scope.

## Reproduce on Windows

Use a fresh checkout of repowise-development and Python 3.12.10 x64. From the repository root, create a separate environment. Use [the CPU ZIP](https://github.com/ggml-org/llama.cpp/releases/download/b13565/llama-b13565-bin-win-cpu-x64.zip) and [official Qwen2.5-Coder-1.5B-Instruct Q4_K_M](https://huggingface.co/Qwen/Qwen2.5-Coder-1.5B-Instruct-GGUF/blob/main/qwen2.5-coder-1.5b-instruct-q4_k_m.gguf). Save both to D:\RepoWise when writable. The pilot verifies the model SHA-256 before inference. The lock pins the Windows Ruff wheel.

```powershell
python -m venv .venv
$py = '.\.venv\Scripts\python.exe'
& $py -m pip install --require-hashes -r repowise\requirements.lock
$root = 'D:\RepoWise'
$zip = "$root\llama-b13565-bin-win-cpu-x64.zip"
if ((Get-FileHash $zip).Hash -ne 'B04710B727A01A358D53FE5ACC00DB001967B2BC3DB7B7821A4FAC5E297C39EF') { throw 'Check runtime download' }
Expand-Archive $zip "$root\cpu"
$exe = "$root\cpu\llama-completion.exe"
$model = "$root\qwen2.5-coder-1.5b-instruct-q4_k_m.gguf"
# Disconnect networking after setup for the full offline demonstration.
& $py -m unittest discover -s repowise -v
& $py repowise\pilot.py $exe $model | Set-Content -Encoding utf8 "$root\replay.json"
```

Use --initial or --reason-first after the model path for earlier variants. Compare row IDs, input hashes, and statuses. Timing will vary. Keep reruns outside Git and never supply private projects. Version b13565 identifies llama.cpp commit 223a76a1f.

## Part 1 and viva

The Part 1 objective is a repository-aware bug-fix assistant. This pilot establishes the small path from a behaviour description and function plus static evidence to a reviewable suggestion. It does not establish issue retrieval, cross-file context, developer acceptance, precision or recall on public repositories. Keep the historical study separate. The key demonstration is why a passing reference test matters even when a warning disappears. Before scoring, test a disconnected run, verify sandbox limits and keep these eight cases out of the held-out set. Colab handoff follows the local pilot under the implementation plan.
