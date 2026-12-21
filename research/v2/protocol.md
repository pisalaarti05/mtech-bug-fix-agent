# Feasibility study v1 | Frozen 21 December 2026

Use [the pinned configuration](../../configs/v2.yaml) and retain both models. Exclude all five development repositories and all synthetic cases. Prefer fresh repositories outside the 30 v1 selections. Retain one task per repository in deterministic v1 order. Record exclusions, reserve order, timestamps, potential training overlap and exact test IDs before scoring. Require two buggy assertion failures and two developer passes, full target fit and joint matching before selection.

Compare target only (A), BM25 (B) and seeded random context (C). Match snippet counts and added tokens within 5% for both tokenizers. Keep the same context for revisions. Use greedy decoding and the same per-model task budget in all arms. Seed 20261221, input limit 6144, maximum output 4096 and feedback limit 256. Preserve every cap hit for review.

Use pilot_cpu.corrected uniformly on CPU and GPU through study23.install() in a dedicated process. Render the echoed DeepSeek BOS marker as [literal BOS] only in previous candidate text, identically in both branches. Keep original parent hashes. Reject other untrusted control markers. Never switch parsers by outcome.

Score verified first attempts per model on identical tasks. Require the designated tests to pass twice in clean containers. Separate unresolved infrastructure errors. Report paired counts and score intervals, exact two-sided McNemar tests and Holm adjustment across B versus A and B versus C for each model. Retain failed first attempts as paired parents for independent neutral and diagnostic revisions. Report recovery conditional on failure separately. Do not treat arms as independent tasks.

Use the approved 23 fresh repositories. Treat paired comparisons as exploratory. Stop at the frozen sample or calendar cutoff, never by outcome. No paid resources.  Current [power calculations and pilot evidence](phase3.md) cannot establish full-run feasibility.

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

Use screen_index to reproduce the screening digest. Assign execution order separately by cohort index modulo six to balance arm permutations. Recheck contexts, budgets and task identities before generation. Plan 138 first attempts and no more than 276 additional revisions. Retain both controls. [Operator verification](phase3.md) completed before scoring.

### Completed operator checks for reproduction

1. Run [the synthetic notebook](https://colab.research.google.com/github/pisalaarti05/mtech-bug-fix-agent/blob/v2-development/notebooks/feasibility_check.ipynb) on a fresh free T4 with slot 0. Run all three code cells. Confirm feasibility-qwen.json downloaded before releasing the runtime.
2. On a new free T4 use slot 1. Upload feasibility-qwen.json in cell 2. Confirm RESTORED QWEN and download feasibility-deepseek.json in cell 3. The check measures a 6,144-token input with at most 128 generated tokens. It does not prove full-length decoding capacity or automatic crash recovery.
3. Keep both downloads and earlier pilot files private. Start Docker Desktop and run `python research/v2/feasibility_check.py` from the repository root. This checks both envelopes and separately replays saved pilot candidates under the diagnostic parser. Those branches were generated using original feedback, so they cannot estimate feedback effects under the revised rule.

## Execution lock

Use [study23.py](study23.py) at repository commit `38e4c2b167285d0c34bffb9fb240b0ef2fd0aa51` with the manifest, eligibility ledger, pinned model revisions, templates, package versions and parser at that commit. Run its verification before each batch. Use prepare_locked to check each original plan and exact tests before assigning execution order. Separate Phase 4 orchestration must preserve these semantics. Record its version before the first scored job. Any change to scoring or eligibility requires a new protocol version and replay of affected comparisons.

- Configuration digest `ed1fef7c7b01c33a0f83bde3cdc3487078c8d8b117e5cc5b6aedbbef2ab0b13c`
- Manifest digest `c14300de67e1148d0ddf6dae0df8a5095577992740a0c572e15bcd30aa69041c`
- Schedule digest `477ee40fae23a68a91761640b9ef7ce3fb8a06e6829f7b8ed05b828365d43480`

Use batches of 5, 5, 5, 5 and 3. Alternate starting model by batch. Keep each task's three arms paired. Output allowance is min(4096, max(1024, ceil(1.5 × target tokens) + 128)). Stop each cell on verified first pass. For verified failures run both independent retries in the seeded order. For infrastructure failures reuse saved generations and retry verification only. Persist private checkpoints outside the runtime after every task. Pause on systematic errors.

Stop after completing the cohort or at 00:00 IST on 21 January 2027, whichever comes first. Call require_open before every new generation. No paid fallback. Free T4 time is opportunistic. If interrupted, resume only within the window. Report missing cells, incomplete pairs and best/worst-case bounds. No replacement or outcome-driven stopping.

Report per-model matched denominators, all four paired counts, percentage-point differences with 95% paired score intervals and exact two-sided McNemar tests with Holm correction across four contrasts. For zero discordances report a one-sided 95% upper bound on discordance of 1 − 0.05^(1/n). Report recovery among shared failures, cumulative two-attempt success, cap hits, failure types, target granularity, tokens and timing separately. No pooling dependent cells as independent observations. All comparisons are exploratory.
