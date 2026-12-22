# DeepSeek extension | Phase 6

This extension was chosen after reviewing Qwen. All 70 synthetic inputs are unchanged. Keep the two new primary batches separate from the secondary schema study. No external API or paid runtime is required.

## Student-run GPU evaluation

Download [DeepSeek70.ipynb](DeepSeek70.ipynb) and upload it in a new Google Colab runtime. The notebook includes only frozen model inputs. Do not upload repository files. Choose a free T4 and stop if payment is requested.

1. Confirm the GPU and at least 10 GiB free. Install the pinned packages. Restart only if prompted and rerun this cell.
2. Leave RESUME false. Confirm 70 tasks and the digest beginning f19a3f04. After disconnection run cell 1 in a fresh runtime, change RESUME to True and upload only the latest deepseek-checkpoint JSONL when cell 2 prompts.
3. Load the [pinned 6.7B Instruct checkpoint](https://huggingface.co/deepseek-ai/deepseek-coder-6.7b-instruct/tree/e5d64addd26a6a1db0f9b863abf6ee3141936807). Confirm NF4 and token counts. Stop on errors.
4. Save deepseek-checkpoint-1.jsonl. Keep the recorded response even on a limit.
5. Allow checkpoint downloads every ten cases. Keep the latest file. Wait for 70 completed IDs.
6. Save deepseek70-results.jsonl and deepseek70-manifest.json. If blocked, download both from the Files pane. Confirm they are saved before deleting the runtime.

## Local reproduction

From repowise using the project Python environment in PowerShell. The [1.3B GGUF](https://huggingface.co/TheBloke/deepseek-coder-1.3b-instruct-GGUF/blob/main/deepseek-coder-1.3b-instruct.Q4_K_M.gguf) and llama.cpp tool stay outside Git. Only use one process per output directory. The runner validates the saved prefix before resuming.

~~~powershell
$py = '..\..\.venv-repowise\Scripts\python.exe'
$exe = '..\..\pilot-runtime\llama-completion.exe'
$deep = "$HOME\Downloads\deepseek-coder-1.3b-instruct.Q4_K_M.gguf"
$qwen = "$HOME\Downloads\qwen2.5-coder-1.5b-instruct-q4_k_m.gguf"
$out = '..\..\private-phase6'
& $py -B -m study.extension deep $exe $deep $out
& $py -B -m study.extension deep-schema $exe $deep $out
& $py -B -m study.extension qwen-schema $exe $qwen $out
& $py -B -m study.extension import "$HOME\Downloads\deepseek70-results.jsonl" "$HOME\Downloads\deepseek70-manifest.json"
~~~

## Review

The DeepSeek wrapper uses the same system instruction, Instruction and Response headings, and the same evidence as Qwen. Use identical input order, greedy decoding, 256 generated tokens and a 2048-token context. Schema runs add llama.cpp JSON enforcement only. Preserve all malformed and truncated answers. Do not run generated code on the host. New proposals require review and separate Docker tests before reporting repairs.

Guide review. Compare configurations rather than attributing differences solely to parameter count. A format constraint may improve parseability without improving diagnosis or repair. The study uses 70 distinct cases even though repeated runs produce more responses.

Student question. Why keep the original small-model run? It records what the model returned without assistance. The separate schema experiment measures the effect of requiring structured answers.

## Primary 1.3B evidence

The [raw responses](deep/local.jsonl) and [format ledger](deep/formats.json) cover 70/70 attempts. The local tokenizer measured 150 to 286 prompt tokens. Eight completions reached the output limit. The remaining 62 did not provide a parsable answer under the fixed rules. The median time including process launch and weight loading was 10.686 seconds. No primary proposal qualified for Docker. Report no usable structured decisions, including on clean cases. The absence of accepted alarms cannot be interpreted as perfect specificity.

Run python -B -m study.extension report study/deep to verify hashes and reproduce the format counts. Keep the original model output as data only.

## Secondary CPU evidence

| Constrained model | Parseable JSON | Previews on defects | Valid abstentions | Other outputs |
|---|---:|---:|---:|---:|
| [DeepSeek 1.3B](deep-schema/formats.json) | 69/70 | 10/50 | 0/70 | 59 invalid or rejected and one limit |
| [Qwen 1.5B](qwen-schema/formats.json) | 70/70 | 0/50 | 42/70 | 28 invalid |

Run python -B -m study.extension report with study/deep-schema or study/qwen-schema as its final argument to reproduce the counts. All 140 secondary attempts are separate from the 280 planned primary attempts. Parseability improved for both small models but Qwen lost its sole eligible preview. A schema cannot ensure a complete function or accurate diagnosis.

Run Verify-Schema.cmd from repowise in the Windows desktop session with Docker Desktop running. It uses the reviewed payload digest and one isolated container per eligible proposal. Results are saved to private-phase6/schema-repairs.jsonl beside the checkout. Count any exceptions and failed checks as unsuccessful candidates. Docker errors require resolution before scoring.

## Secondary Docker results

On 22 December 2026 we checked all ten [Docker records](schema-repairs.jsonl) against the reviewed batch in [schema_trials.py](schema_trials.py). The case order, model, payload hashes, pinned image and check counts matched. Each repair had to pass every check.

| Schema-constrained CPU model | Eligible patches | Passed among tested | Repaired defects |
|---|---:|---:|---:|
| DeepSeek-Coder 1.3B | 10 | 9/10 (90%) | 9/50 (18%) |
| Qwen2.5-Coder 1.5B | 0 | No patches tested | 0/50 (0%) |

The 20 clean controls are excluded from the repair denominator. DeepSeek passed 29 individual checks (P). All three checks for RW055 raised exceptions (E). Its replacement removed the seen parameter while still using it. Qwen produced parseable JSON for every case but no eligible patch.

These exploratory results cover synthetic functions only. They measure behavior on the supplied checks. Keep them separate from the primary runs and from performance on public repositories.

## Primary 6.7B results

The [70 responses](deep-gpu/deepseek70-results.jsonl) matched the [manifest](deep-gpu/deepseek70-manifest.json), final checkpoint and frozen inputs. The Tesla T4 run used NF4 and greedy decoding. Setup took 321.18 seconds and median generation took 13.61 seconds per case.

Of 70 responses, 34 reached the 256-token limit and 36 ended with invalid JSON under the fixed parser. All 50 faults lacked a usable decision and all 20 clean decisions were unusable. No patch qualified for Docker. This gives 0/50 verified repairs and 0/50 credited diagnoses. Zero accepted alarms cannot establish specificity. The first response described a repeated dictionary key in prose, illustrating why these scores measure the complete workflow. We did not extract embedded snippets or retry cases.

### Primary comparison on the same 70 synthetic functions

| Configuration | Credited diagnoses / 50 | Unusable clean decisions / 20 | Verified repairs / 50 |
|---|---:|---:|---:|
| Ruff | 30 | 0 | 0 |
| Qwen 1.5B CPU | 0 | 18 | 1 |
| Qwen 7B GPU | 45 | 0 | 46 |
| DeepSeek 1.3B CPU | 0 | 20 | 0 |
| DeepSeek 6.7B GPU | 0 | 20 | 0 |

[Qwen and Ruff evidence](PAIRED.md). Qwen 7B raised alarms on 8 of 20 clean functions. Diagnosis and repair were scored independently. The 280 primary responses represent repeated evaluation on 70 cases. Differences reflect the full configurations, including model wrappers and quantization. The study does not establish performance on real repositories.
