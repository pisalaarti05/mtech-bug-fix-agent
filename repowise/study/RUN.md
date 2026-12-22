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
