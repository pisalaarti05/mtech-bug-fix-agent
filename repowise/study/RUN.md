# Phase 6 | Paired Qwen run

Use RepoWise70.ipynb for this study. The earlier shop notebook covers three development prompts only.

## Student run sheet

Download [RepoWise70.ipynb](RepoWise70.ipynb), upload it to Google Colab under your preferred account and select a free T4. Stop if asked for payment. Run the six code cells in order.

1. Confirm the GPU and at least 10 GiB free. Wait for installation. If a restart is requested, restart and repeat cell 1.
2. Leave RESUME false. Confirm 70 and the batch digest beginning f19a3f04. On a disconnect, repeat cell 1, set RESUME true and upload only your latest study-checkpoint JSONL in cell 2.
3. Wait for the pinned public model and token checks. Stop on errors. Never edit a case or change models to continue.
4. Save study-checkpoint-1.jsonl. A limit is a valid recorded outcome. Keep it.
5. Allow multiple downloads. Keep the most recent checkpoint every ten cases. If blocked, download it from the Files pane. Wait for 70 completed IDs.
6. Download repowise70-results.jsonl and repowise70-manifest.json. Check both are in Downloads before disconnecting and deleting the runtime. Never execute output text.

## Reproduce from the repowise directory

Use the project environment. On this pilot laptop in PowerShell:

~~~powershell
$py = '..\..\.venv-repowise\Scripts\python.exe'
& $py -B -m study.paired ..\..\pilot-runtime\llama-completion.exe "$HOME\Downloads\qwen2.5-coder-1.5b-instruct-q4_k_m.gguf" ..\..\private-phase6
& $py -B -m study.notebook
& $py -B -m study.import_gpu "$HOME\Downloads\repowise70-results.jsonl" "$HOME\Downloads\repowise70-manifest.json"
~~~

Run only one CPU process per output directory. Resume from the validated ordered prefix. Use a fresh folder to reproduce a completed run. The notebook builder reads only the pilot template and frozen public task packets. GPU import checks integrity and configuration, not authorship or correctness.

## Review

The frozen input digest in paired.py binds the randomized order, task IDs, source, Ruff warnings and messages. One greedy answer per case, no grammar constraint, 2048 context and 256 generated tokens. Preserve raw responses, including malformed JSON, abstentions and limits. Use the same parser on both sides. Record strict JSON separately from previews with a single JSON fence. Check diagnosis and location against the existing rubric. No repair credit from syntax alone. Never send generated code to the trusted fixture runner.

The CPU uses a pinned GGUF Q4_K_M and llama.cpp binary with four threads and no GPU layers. Its time includes a new process and model loading per case. The NF4 Colab model stays loaded and reports GPU generation time separately. Do not compare these timings as equivalent. Quantization and hardware differ. GPU version information is retained per row when resuming.

Viva question: Why compare the same 70 prompts? It lets us check which cases each configuration handled under identical visible evidence. This experiment cannot isolate the effect of parameter count.

## Local observations on 22 December 2026

The [CPU run](cpu/local.jsonl) completed all 70 requests in order. All reported end of sequence. The [manifest](cpu/local-manifest.json) binds the file and prompt lengths. Median elapsed time was 6.995 seconds including process launch and model load. Per-request times summed to 510.89 seconds excluding preflight. CPU memory and separate cold-load times were not captured.

Reproduce the [format report](cpu/formats.json) with python -B -m study.inspect_outputs study/cpu. No bare JSON responses occurred. Seven were parseable after removing a single JSON fence. One met preview requirements, one reported an out-of-range line and five failed validation. The remaining 63 failed JSON parsing. The only preview (RW022) reported line 1 while the rubric targets line 2. A preview does not establish detection or repair credit. Invalid responses must not be counted as correct clean predictions.

After observing triple quotes, a separate diagnostic encoded only an unambiguous triple-quoted replacement field as a JSON string, leaving the code text unchanged. Of the 63 malformed responses, 56 matched this pattern. 39 passed structural preview, 11 were rejected and six had invalid locations. Seven did not qualify. This post-hoc analysis is excluded from primary results. It measures parser sensitivity only. Preserve the same primary validator for the 7B batch. No generated code was run.

For the viva, distinguish a finished generation from a usable answer. A model can describe a real issue and still produce a response the application cannot safely show as a patch. For the demonstration use the separately documented schema-constrained pilot and label its configuration clearly.
