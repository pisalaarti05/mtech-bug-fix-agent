# Phase 3 protocol draft | Feasibility review required before freeze

No final generation is authorised by this draft. Use [the pinned configuration](../../configs/v2.yaml) and retain both models. Exclude all five development repositories and all synthetic cases. Prefer fresh repositories outside the 30 v1 selections. Retain one task per repository in deterministic v1 order. Record exclusions, reserve order, timestamps, potential training overlap and exact test IDs before scoring. Require two buggy assertion failures and two developer passes, full target fit and joint matching before selection.

Compare target only (A), BM25 (B) and seeded random context (C). Match snippet counts and added tokens within 5% for both tokenizers. Keep the same context for revisions. Use greedy decoding and the same per-model task budget in all arms. Seed 20261221, input limit 4096, maximum output 4096 and feedback limit 256. Preserve every cap hit for review.

Use the original extractor throughout the development revision comparison. Diagnose embedded fences separately. Before final runs fix and test a single parser on independent fixtures, including nested examples, multiple blocks, prose, empty outputs and incomplete functions. Freeze its version before any scored generation. Never choose the more favorable parser per output.

Score verified first attempts per model on identical tasks. Require the designated tests to pass twice in clean containers. Separate unresolved infrastructure errors. Report paired counts and score intervals, exact two-sided McNemar tests and Holm adjustment across B versus A and B versus C for each model. Retain failed first attempts as paired parents for independent neutral and diagnostic revisions. Report recovery conditional on failure separately. Do not treat arms as independent tasks.

Choose 100, 80 or 60 eligible repositories using capacity alone before observing final results. Below 60 revisit feasibility scope. Stop at the frozen sample or calendar cutoff, never by outcome. No paid resources. Record free capacity, cutoff, task manifest, reserves, code and model hashes, controls and analysis decisions before signing off. Current [power calculations and pilot evidence](phase3.md) cannot establish full-run feasibility.

## Outcome-independent screening decision, 21 December 2026

The pinned Goldset pool reproduced the first 30 v1 selections. Rank each repository's single selected task in the original SHA-256 order, move the 30 previously sampled repositories to the end and exclude pilot repository overlap. Both screens used the same 142 fingerprints. Each ready row binds its prepared plan, parent, developer revision and test IDs in a digest. The CSV files are eligibility records only. They do not freeze the scored sample or execution order.

| Input limit | Pilot overlap | Budget | Context | Control | Unresolved | Ready | Fresh ready |
|---|---:|---:|---:|---:|---:|---:|---:|
| [4,096](eligibility.csv) | 1 | 67 | 28 | 23 | 0 | 23 | 18 |
| [6,144](eligibility_6144.csv) | 1 | 56 | 25 | 29 | 1 | 30 | 23 |

[Baseline run](https://github.com/pisalaarti05/mtech-bug-fix-agent/actions/runs/50751231777) and [expanded run](https://github.com/pisalaarti05/mtech-bug-fix-agent/actions/runs/50752202293) used CPU tokenization, matched context and isolated controls. Categories are mutually exclusive by screening stage. Control means the required repeated assertion and developer pass pattern was absent. Unresolved tinygrad/tinygrad requires diagnosis before any inclusion. Changing the limit can change matched contexts. Never pool the two screens. No GPU memory validation at 6,144 has occurred.

Even with the unresolved case, at most 31 qualify at 6,144. Under the paired sensitivity model, 30 tasks cannot reach 80% power at 10%, 20% or 30% discordance. At 40% discordance the detectable difference is about 36.21 percentage points. Avoid a confirmatory claim.

**Recommendation pending owner decision.** Treat the work as a feasibility study. Use the 23 fresh repositories at 6,144 (17 function targets and 6 files) only after GPU validation and a revised parser pilot. Keep the seven prior repositories separate. Alternatively preregister an expanded dataset and repeat eligibility screening if the original minimum is essential. Before final runs confirm real recovery, free capacity and cutoff, record model disclosure limitations, lock the parser, exact test IDs, revision hashes, reserve order and manifest. No final results have been generated.
