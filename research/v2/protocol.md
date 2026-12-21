# Phase 3 protocol draft | Feasibility study approved, execution pending

No final generation is authorised by this draft. Use [the pinned configuration](../../configs/v2.yaml) and retain both models. Exclude all five development repositories and all synthetic cases. Prefer fresh repositories outside the 30 v1 selections. Retain one task per repository in deterministic v1 order. Record exclusions, reserve order, timestamps, potential training overlap and exact test IDs before scoring. Require two buggy assertion failures and two developer passes, full target fit and joint matching before selection.

Compare target only (A), BM25 (B) and seeded random context (C). Match snippet counts and added tokens within 5% for both tokenizers. Keep the same context for revisions. Use greedy decoding and the same per-model task budget in all arms. Seed 20261221, input limit 6144, maximum output 4096 and feedback limit 256. Preserve every cap hit for review.

Use the original extractor throughout the development revision comparison. Diagnose embedded fences separately. Before final runs fix and test a single parser on independent fixtures, including nested examples, multiple blocks, prose, empty outputs and incomplete functions. Freeze its version before any scored generation. Never choose the more favorable parser per output.

Score verified first attempts per model on identical tasks. Require the designated tests to pass twice in clean containers. Separate unresolved infrastructure errors. Report paired counts and score intervals, exact two-sided McNemar tests and Holm adjustment across B versus A and B versus C for each model. Retain failed first attempts as paired parents for independent neutral and diagnostic revisions. Report recovery conditional on failure separately. Do not treat arms as independent tasks.

Use the approved 23 fresh repositories. Treat paired comparisons as exploratory. Stop at the frozen sample or calendar cutoff, never by outcome. No paid resources. Record free capacity, cutoff, task manifest, reserves, code and model hashes, controls and analysis decisions before signing off. Current [power calculations and pilot evidence](phase3.md) cannot establish full-run feasibility.

## Outcome-independent screening decision, 21 December 2026

The pinned Goldset pool reproduced the first 30 v1 selections. Rank each repository's single selected task in the original SHA-256 order, move the 30 previously sampled repositories to the end and exclude pilot repository overlap. Both screens used the same 142 fingerprints. Each ready row binds its prepared plan, parent, developer revision and test IDs in a digest. The CSV files are eligibility records only. They do not freeze the scored sample or execution order.

| Input limit | Pilot overlap | Budget | Context | Control | Unresolved | Ready | Fresh ready |
|---|---:|---:|---:|---:|---:|---:|---:|
| [4,096](eligibility.csv) | 1 | 67 | 28 | 23 | 0 | 23 | 18 |
| [6,144](eligibility_6144.csv) | 1 | 56 | 25 | 29 | 1 | 30 | 23 |

[Baseline run](https://github.com/pisalaarti05/mtech-bug-fix-agent/actions/runs/50751231777) and [expanded run](https://github.com/pisalaarti05/mtech-bug-fix-agent/actions/runs/50752202293) used CPU tokenization, matched context and isolated controls. Categories are mutually exclusive by screening stage. Control means the required repeated assertion and developer pass pattern was absent. Unresolved tinygrad/tinygrad requires diagnosis before any inclusion. Changing the limit can change matched contexts. Never pool the two screens. No GPU memory validation at 6,144 has occurred.

Even with the unresolved case, at most 31 qualify at 6,144. Under the paired sensitivity model, 30 tasks cannot reach 80% power at 10%, 20% or 30% discordance. At 40% discordance the detectable difference is about 36.21 percentage points. Avoid a confirmatory claim.

## Approved scope, 21 December 2026

The owner chose Option A. [The fixed cohort](feasibility23.json) covers all 23 fresh qualifying repositories, including 17 function and six file tasks with 24 designated test IDs. [Pinned metadata check](https://github.com/pisalaarti05/mtech-bug-fix-agent/actions/runs/50753519901). No reserve or substitution. The seven previous repositories remain excluded. Fix dates span 2024-12-03 through 2026-08-01. Public code exposure remains possible. Report feasibility, failure modes and paired uncertainty. The sample cannot support a definitive claim of superiority.

Use screen_index to reproduce the screening digest. Assign execution order separately by cohort index modulo six to balance arm permutations. Recheck contexts, budgets and task identities before generation. Plan 138 first attempts and no more than 276 additional revisions. Retain both controls. No final run until the operator checks, revised parser, model and code versions, recovery, available free capacity and calendar cutoff are documented.

### Operator checks

1. Run [the synthetic notebook](https://colab.research.google.com/github/pisalaarti05/mtech-bug-fix-agent/blob/v2-development/notebooks/feasibility_check.ipynb) on a fresh free T4 with slot 0. Run all three code cells. Confirm feasibility-qwen.json downloaded before releasing the runtime.
2. On a new free T4 use slot 1. Upload feasibility-qwen.json in cell 2. Confirm RESTORED QWEN and download feasibility-deepseek.json in cell 3. The check measures a 6,144-token input with at most 128 generated tokens. It does not prove full-length decoding capacity or automatic crash recovery.
3. Keep both downloads and earlier pilot files private. Start Docker Desktop and run `python research/v2/feasibility_check.py` from the repository root. This checks both envelopes and separately replays saved pilot candidates under the diagnostic parser. Those branches were generated using original feedback, so they cannot estimate feedback effects under the revised rule.
