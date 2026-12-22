# Phase 2 | Local issue review

Use the Phase 0 Python environment and trusted llama.cpp binary. From the RepoWise-Pilot root on this laptop run the following PowerShell commands. Leave out the model and executable to see just the evidence.

```powershell
$py = '..\.venv-repowise\Scripts\python.exe'
$exe = '..\pilot-runtime\llama-completion.exe'
$model = "$HOME\Downloads\qwen2.5-coder-1.5b-instruct-q4_k_m.gguf"
$issue = 'Order total must add the delivery fee to the price. For price 100 expected 140 but got 60. Identify the incorrect operator in order_total.'
& $py -B repowise/review.py repowise/examples/shop --issue $issue --exe $exe --model $model
& $py -B -m unittest discover -s repowise -v
```

For a static warning, supply --finding with the exact ID from [Quick scan](README.md). Only warnings inside functions qualify. An issue is optional with an ID. Inspect the selected function and definitions before using a model. Each call handles one target. Review output includes source, so keep private runs outside Git.

## How to interpret the demo

Ruff found no warning in the two files. Both operators are valid Python. A price of 100 incurs a fee of 40. Subtraction produces 60 while the requirement implies 140. The target is orders.py line 5. The helper comes from rates.py. These are original synthetic development examples. No generated code was applied or executed.

| Input to Qwen2.5-Coder 1.5B Q4_K_M | Seconds | Result |
|---|---:|---|
| [Requirement](evidence/shop.json) | 9.281 | Incorrect abstention |
| [Requirement and example values](evidence/shop-observed.json) | 7.204 | Incorrect abstention |
| [Values plus function and operator hint](evidence/shop-issue.json) | 9.211 | Correct preview replacing subtraction with addition |
| Same hinted request after review | 8.194 | Same preview |

An earlier formatting trial with the requirement as a JSON packet returned an empty reason in 9.020 s and was rejected. The three linked traces use the revised prompt. Timing includes hashing the weights and launching the process. This is one case with changing information. No accuracy, retrieval benefit or superiority claim follows. Keep all variants outside scored tasks. For a fair comparison reuse the exact packet, prompt and system message across models.

## Implementation and limits

- Rank function names and source prefixes by shared words and cosine similarity of sparse 1024-dimensional hashed character trigrams. Sum reciprocal ranks with offset 60. The default vectors measure spelling similarity, without learned semantics. Cache vectors by text in process. A different source digest requires rescanning.
- Show the full target and up to two uniquely named direct function calls. This is a heuristic without import or method resolution. Check missing names, skipped entries and scan errors. Conventional test paths are excluded, not a guarantee that a mixed repository is free of answers. Keep reference files physically separate.
- Bound the packet and rendered user content to 1450 bytes each. Reject oversized inputs. Use 2048 context and 256 output tokens. Retain model digest, time, exact prompt, stop state and invalid output. Treat abstentions as model decisions only. Never suppress static findings. Previews check syntax, location and function identity only.
- Optional Ollama path: run the same script with --list, then use --model with an installed local tag and omit --exe. Optional --embed selects a local embedding tag for issue search and sends up to 256 texts including the query to loopback. Only use a trusted local-only server with cloud disabled. No remote fallback. Discovery, embeddings and generation were tested with mocks. The live discovery request was refused. Ollama context truncation remains unknown.
- Before enabling those UI choices, test live discovery, a learned embedding model, generation, output limits and disconnected operation. Keep generated edits read-only pending restricted execution. Windows denied test junction creation. Use the known fixture tree until real junction exclusion is verified.
