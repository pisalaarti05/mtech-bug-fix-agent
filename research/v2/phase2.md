# Phase 2 | Development workflow

The [configuration](../../configs/v2.yaml) uses JSON syntax, a subset of YAML. This is a development configuration. No protocol has been frozen and synthetic output never counts as model evidence.

## What has been tested

[CPU integration](https://github.com/pisalaarti05/mtech-bug-fix-agent/actions/runs/50737001487) used the native tokenizers from both model snapshots with remote code disabled. Direct tokenization matched rendered chat IDs including the assistant marker. Qwen used end token 151645 and DeepSeek used 32021. The shared context ceiling is 16,384. The [Qwen snapshot](https://huggingface.co/Qwen/Qwen2.5-Coder-7B-Instruct/tree/c03e6d358207e414f1eca0bb1891e29f1db0e242) is Apache-2.0. [DeepSeek's separate model license](https://huggingface.co/deepseek-ai/deepseek-coder-6.7b-instruct/blob/e5d64addd26a6a1db0f9b863abf6ee3141936807/LICENSE) includes use restrictions. No weights are distributed here.

A deterministic fake generator exercised 14 generations across the two tokenizers. Each model had three first attempts, two feedback revisions and two neutral controls. The worker observed a syntax error, a no-op and a passing repair on the first wave. Each repeat started a new container. Reopening the checkpoint generated no extra attempts. Synthetic B and C added exactly 693 Qwen tokens and 759 DeepSeek tokens each. These measurements validate the harness only.

## GPU smoke test

Open [the Colab notebook](https://colab.research.google.com/github/pisalaarti05/mtech-bug-fix-agent/blob/v2-development/notebooks/colab_v2.ipynb) on a free GPU. Run only the first three code cells first. Keep the smoke JSON, release the runtime and use a fresh runtime with slot 1 for the other model. Do not buy compute. If a package pin differs or the runtime cannot load the model, record the mismatch before revising the environment. The notebook checks the v1 CUDA torch build explicitly. One quantized model is resident at a time. No generated Python is executed in Colab.

## Isolated CPU and GPU exchange

Use a private folder outside Git. On the CPU host use Docker with Linux containers, Git, Python 3.13 and the pinned transformers, huggingface_hub and jinja2 versions. The host needs no model weights. Commands below assume the repository root. Replace PRIVATE, FP, MODEL and the JSON filenames with local paths and one of qwen or deepseek.

```sh
python research/v2/development.py PRIVATE
python research/v2/exchange.py import PRIVATE/jobs/FP MODEL first-download.json
python research/v2/cpu_v2.py first PRIVATE/records/FP.json PRIVATE/jobs/FP --model MODEL
python research/v2/exchange.py export PRIVATE/jobs/FP MODEL review-input.json
python research/v2/exchange.py import PRIVATE/jobs/FP MODEL revision-download.json
python research/v2/cpu_v2.py revision PRIVATE/records/FP.json PRIVATE/jobs/FP --model MODEL
```

1. After the first command, read PRIVATE/eligibility.json. Use only ready cases. Upload only the selected job's plan.json to the optional first-wave notebook cells. Download the resulting first-wave bundle before importing it. The bundle contains source and must stay private.
2. Run the first import, first CPU verification and export commands. The worker rechecks both buggy and developer controls twice. Only verdict type, attempt identity and optional syntax line return to the model. An unresolved verdict blocks revision. Retrying the CPU step reuses saved model output.
3. Set wave to revision and upload review-input.json. Download the resulting bundle before the final two commands. Each branch receives the same first attempt and context. Stop when the first attempt passes. Review every cap hit manually, even when parsing succeeds. The structural check can identify missing top-level definitions but cannot prove semantic completeness.
4. Checkpoint files are atomic in one runtime. Download completed bundles before releasing it. A lost runtime can lose attempts since the last download. Persistent per-attempt storage and recovery after hard disconnect are still required before final execution. Use one writer per job. Never commit private bundles, raw model output or test logs.

The first-wave budget reserves the full generation allowance, 256 diagnostic tokens and a formatting margin. The final render is checked again for every revision. B uses at most three positive BM25 matches from distinct files. C samples distinct paths outside B, bounded to 512 seeded trials and a 5% per-model formatted-token tolerance. Unmatched tasks are excluded with reasons. Six permutations rotate across task indices. Model order alternates by batch. This workflow has no self-directed repository search or model training.

## Development preflight findings

[Run 50737323720](https://github.com/pisalaarti05/mtech-bug-fix-agent/actions/runs/50737323720) checked five previously used development tasks. The [sanitized report](development_preflight.json) lists buggy and developer controls in alternating order, repeated twice. Each entry contains the verdict, exception class, collected node count and traced module calls.

| Repository | Decision | Observed reason |
|---|---|---|
| google/etils | Ready | Both strict controls and matched context budgets passed |
| erikrose/parsimonious | Exclude | IncompleteParseError instead of the required assertion |
| ilevkivskyi/com2ann | Exclude | ValueError before assertion |
| more-itertools/more-itertools | Exclude | ValueError before assertion |
| zobweyt/textcase | Exclude | No positive BM25 context fit the reserve |

For etils the matched random context used 1,515 tokens versus 1,536 BM25 tokens on Qwen and 1,989 versus 1,954 on DeepSeek. Both deviations were under 2%. Each arm reserved 1,024 output tokens. The one eligible task cannot establish feasibility across target types. Use synthetic long-file fixtures in the pilot. Do not silently relax preflight or move development tasks into final scoring.

## Free Colab GPU checks, 21 December 2026

Both pinned models generated nonempty output for the same synthetic Python addition prompt at caf7a00. Qwen emitted 24 tokens and DeepSeek emitted 33. Both stopped at their configured EOS before the 128-token limit. We restarted Python between models on the same Tesla T4 VM, so the disk cache was shared. Load times include downloads. These single runs establish compatibility only. They cannot establish relative speed or repair accuracy.

We reconstructed private reports from Colab output, matched both original checksums and ran check_smoke.py. The [aggregate measurements](gpu_smoke.json) exclude raw token sequences. Before benchmark runs, test recovery after VM loss using an externally saved checkpoint.
