# Phase 5 | Compare models on one saved input

22 December 2026 · [Local traces](evidence/paired.json) · [Approved input](evidence/colab-input.json) · [Student notebook](RepoWise_Colab.ipynb)

## Local demonstration

Start RepoWise, load the shop example and run **Scan + local AI**. In **Compare**, choose **Switch GGUF**, select the other Qwen file in Downloads and press **Retry same input**. The retry ignores changes to the issue box and rechecks the saved source hashes. For a different issue run a new scan. Review each model's status, timing and text. A preview is still subject to [copy verification](PHASE_4.md).

The Windows test ran Qwen2.5-Coder-Instruct Q4_K_M on CPU using llama.cpp b13565, four threads, seed 42, greedy decoding, JSON grammar, 2048 context and 256 output tokens. The [0.5B weights](https://huggingface.co/Qwen/Qwen2.5-Coder-0.5B-Instruct-GGUF/blob/main/qwen2.5-coder-0.5b-instruct-q4_k_m.gguf) matched the publisher digest. The [1.5B setup](../docs/repowise/PHASE_0.md) was reused. Both hashes are in the traces.

| Shop prompt | 0.5B result | Seconds | 1.5B result | Seconds |
|---|---|---:|---|---:|
| Requirement only | Unchanged logic rejected | 3.852 | Abstained | 7.727 |
| Expected and actual totals added | Prose in replacement field | 3.867 | Abstained | 5.988 |
| Function and operator hint added | Expression instead of function | 2.865 | Correct addition preview | 7.520 |

These are three variants of one defect, not three independent tasks. All six requests reached EOS without a detected context cut. The smaller model identified subtraction in its second explanation but did not return executable replacement text. The larger model produced the correct preview only with the explicit hint. Timings include file hashing and process startup. They are illustrative on this laptop. There is no general model ranking or execution-based success rate.

Reproduce from the checkout root with the existing environment. The script alternates which model goes first. It uses the three previously archived input packets. It never sends the recorded answers as prompts.

```powershell
$py = '..\.venv-repowise\Scripts\python.exe'
& $py -B repowise\compare_local.py ..\pilot-runtime\llama-completion.exe "$HOME\Downloads\qwen2.5-coder-0.5b-instruct-q4_k_m.gguf" "$HOME\Downloads\qwen2.5-coder-1.5b-instruct-q4_k_m.gguf"
```

## Student-run Colab walkthrough

Use [Google Colab](https://colab.research.google.com/) and **File → Upload notebook** to open RepoWise_Colab.ipynb. Select a free GPU under Runtime → Change runtime type. Stop if payment is requested. The notebook contains only three fixed synthetic requests. No GitHub access, Drive mount, repository, keys, references or test files are required. The **Export shop batch** button saves the same inputs for inspection outside the project. You do not need to upload that JSON.

1. **Check the free GPU.** Run the first code cell and confirm the device and at least 10 GiB free VRAM. It installs the pinned model libraries. If Colab requests a restart, restart and rerun this cell before continuing. Stop if installation fails.
2. **Inspect inputs.** Keep RESUME false initially. Confirm three cases named shop, shop-observed and shop-issue. If disconnected, open a new free GPU session, run cell 1, set RESUME to True in cell 2 and upload the latest checkpoint JSONL when prompted. Never upload a project folder.
3. **Load Qwen 7B.** Wait for the model revision, NF4 settings, GPU and package manifest. Stop on insufficient memory. Do not change the model or mix revisions mid-run.
4. **Trial case.** Read the response and save checkpoint-1.jsonl. Keep incorrect or malformed text. Never run the output. If resuming, completed IDs are reused.
5. **Remaining variants.** Allow this notebook's checkpoint downloads and wait for three saved case IDs. If downloads were blocked, download the files from the Colab Files pane. Resume only from your own checkpoint.
6. **Finish.** Download repowise-results.jsonl and repowise-manifest.json. Keep both. Compare the SHA-256 of the JSONL to results_sha256 in the manifest. Disconnect and delete the runtime. Never paste generated code into a terminal.

On the laptop run the guided shop example, then **Compare → Import Colab** and select the complete results JSONL followed by the matching manifest JSON. Only the exact matching case appears. To see another variant copy its issue from the local traces into the issue field and run a fresh scan. Rows are validated as data, never executed. The desktop checks the file digest, batch, model revision and generation settings. Review GPU and package details separately. Checksums detect accidental mix-ups, not authenticity. GPU timings cover generation only and the notebook has no JSON grammar constraint. Keep these differences visible when comparing configurations.

## Real import review, 22 December 2026

The [results](evidence/colab/repowise-results.jsonl) matched the [manifest](evidence/colab/repowise-manifest.json) and final checkpoint. Qwen 7B NF4 on Tesla T4 took 8.8878, 3.4497 and 4.5255 seconds for generation in notebook order. All three responses identified line 5 and suggested adding the fee.

Engineering review found 0/3 strict JSON responses. After inspecting this development run we allowed a single complete Markdown JSON block in the Colab importer. All three now pass preview validation. Raw text remains unchanged. Regression tests reject trailing prose, multiple blocks and truncation.

Guide review counts one example with three prompts. Keep it outside the evaluation. Record raw format compliance separately and use the same parsing policy across study models. Docker access was denied, so no isolated execution claim follows.

For the viva, explain why a preview can pass without a verified repair. The parser checks the structure and syntax. Only an isolated test run can establish behaviour on the specified inputs.

## Review at 7f30a03

**Engineering.** The live UI retry ran 1.5B in 6.871 s then 0.5B in 2.903 s with the scanner blocked on retry. Inputs matched. Added row checksums after review and reran all 26 tests plus lint. Import tests used simulated results. Notebook syntax and embedded inputs were checked locally without executing cells. No paid calls. Remote preview is limited to approved examples. Mock consent, credential and budget checks do not constitute a live provider. No credentials are read. Ollama remains unavailable.

**Guide.** Keep every prompt variant out of held-out evaluation. Require successful Docker positive and negative controls before scoring verified repairs. Confirm a real Colab import before claiming GPU results. Independent Phase 6 fixture preparation can proceed.

**Student.** Show the identical input identifier and the rejected smaller-model output beside the larger model's preview. **Viva question — Does the larger model always perform better?** This example cannot answer that. We varied the prompt for one defect and observed a speed and output-quality difference. A broader held-out comparison is needed.
