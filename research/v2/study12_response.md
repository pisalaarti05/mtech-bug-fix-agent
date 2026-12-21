# Response to the guide | Study 1.2 proposal

21 December 2026 · Student discussion draft · [Proposed design](study12_design.md)

The nine headings follow the order of the guide's supplied comments. I have paraphrased the concerns. I distinguish completed investigations from proposed changes. Study 1.2 has no results yet.

## Why I changed direction

My original paper compared two ways of prompting one model. Your review made me question whether the retrieved code reached the model, whether the test verdicts were reliable and whether the comparison could detect a real difference. I first corrected the evaluation process and replayed the old outputs. I then added a second model, a matched random-context condition and two independent revision branches. When the first five repositories produced no verified repair, I checked whether the evaluator could accept known repairs and whether the parser had discarded useful code.

I found a task-definition problem that a larger output budget cannot solve. In some cases I asked the model to fix a class while calling it a function. In others the specification repeated documentation already in the source. One reference change outside Batch 1 required a new constant beyond the allowed edit. I therefore propose to test whether a clearly defined repair task can be delivered, attempted and verified reliably. I will disclose that this redesign was informed by the first batch. I will retain all original results.

## Major comments

### M1. Too few tasks and too few successful repairs

**Your concern.** With 28 tasks and a reported 3.57% rate, even the absence of disagreements could conceal a retrieval effect.

**What I tried.** I screened 142 repositories instead of treating the original sample as sufficient. At 4,096 input tokens 23 qualified, including 18 fresh repositories. At 6,144 tokens 30 qualified, including 23 fresh repositories. I used the fresh cohort and tested five before pausing. The original 3.57% is historical and cannot be used as a validated baseline.

**What remains.** The larger search did not produce the planned 60–100 eligible repositories. Removing five already observed cases and one unresolved reference leaves at most 17 for a new study. Even zero disagreements in 17 pairs allows about 16.2% discordance at the one-sided 95% bound. Repeated attempts do not increase the independent sample.

**Proposal and status.** Open, requiring a scope decision. I propose a feasibility study with descriptive paired estimates. If the paper must establish a retrieval benefit, I need a separately justified larger sample and prospective power plan. I will not present the smaller sample as satisfying this objection. See [screening and power](protocol.md) and [design §§2, 5](study12_design.md). Planned paper locations are Methods, Table 1 and Limitations.

### M2. Unreliable testing, 15 non-running cases per condition and an invalid recorded pass

**What I tried.** I replayed all 56 archived responses. Of the 30 historical non-running cases, 26 failed compilation and four failed collection in replay. Nineteen task pairs met the stricter controls. Neither arm had a verified pass and one target-only result remained unresolved. Original tracebacks were unavailable, so I cannot assign every historical cause with certainty. See [the audit](audit.md) and [row-level replay](replay.csv).

**What I checked next.** On Batch 1 the reference replacement alone passed twice for all five tasks. Relaxing the parser recovered five outputs representing three distinct changed candidates. All three failed assertions. Across the full 23, only 22 target-only reference replacements passed twice. The unresolved Task 16 exposed an edit-scope mismatch even though full developer checkout controls passed. See [the investigation](batch1_root_cause.md).

**Proposal and status.** Historical replay completed. New-study validation pending. Require target-only positive controls before inference, exact tests, source and import hashes, fresh repeated runs and separate unresolved evidence. Report compilation and execution separately. Do not treat 90 dependent generations as 90 independent tasks. See [design §§2, 4, 6](study12_design.md). Planned paper locations are Evaluation, Figure 1 and the audit supplement.

### M3. Retrieval truncation and the missing length control

**What I tried.** Thirteen original retrieval prompts reached 3,072 tokens. I cannot reconstruct precisely which original excerpts survived. I replaced silent truncation with final chat-token checks, whole-snippet packing and revision reserves. I added a seeded random condition. All 23 planned prompt identities reproduced in [CPU simulation](https://github.com/pisalaarti05/mtech-bug-fix-agent/actions/runs/50763245162). The maximum difference in added tokens was about 4.98%. This verifies planning, not final model execution on every repository.

**Remaining objection.** A random snippet may still be relevant. Matching length does not prove irrelevance.

**Proposal and status.** Partly addressed. Save actual formatted IDs, decoded coverage and source spans. Audit relevance before generation, blind to results. Report B minus C as a comparison of selection policies. Seek agreement if strictly unrelated controls are required. See [design §3](study12_design.md). Planned paper locations are Retrieval Methods and a token-retention supplement.

### M4. Whole-file rewrites and output truncation

**What I tried.** The original 768-token limit was reached 10 and 13 times. I introduced target-scaled allowances and explicit stop records. Six of 90 Batch 1 outputs still reached the cap, all in B. All six ended in unfinished code fences. This does not establish that BM25 caused truncation. [Batch audit](phase4.md)

**Proposal and status.** Measurement improved, residual risk open. Report cap, incomplete structure and behavioral verdict separately. Audit early EOS as well as cap hits. Check full-file boundaries, definitions, compilation and maximum-length decoding. A candidate ending at the cap can still be complete. Preserve equal budgets and no selective regeneration. See [design §§3–4](study12_design.md). Planned paper locations are Generation Methods, Figure 2 and Table 2.

### M5. One model, one attempt, no feedback and baseline-first timing

**What I tried.** Qwen and DeepSeek each ran target-only, BM25 and matched random prompts. I rotated arm order and added feedback and neutral retries on the same failed parent. Batch 1 had 30 initial failures and 60 retries. Seventeen of 30 retry pairs were identical despite different input IDs. Neither branch recovered a failure. This cannot establish that feedback is ineffective. [Study 1.1 review](guide_review.md)

**Proposal and status.** Broader mechanics demonstrated. Information quality remains open. Give all arms the same safe baseline observation. Separate candidate-specific failure feedback from format instructions and compare it with a neutral retry. Counterbalance arms, alternate starting models, exclude warm-up and report matched timing components. These are adaptive retries, not independent samples. See [design §§3–5](study12_design.md). Planned paper locations are Experimental Design, Table 2 and Timing.

## Minor comments

### m1. The title overstates the evidence

I propose **An Exploratory Evaluation of Repository Context and Diagnostic Feedback for Known-Location Python Repair**. The location is supplied. I will avoid claims of autonomous fault localization, general correctness or demonstrated improvement. Status: title proposed, manuscript unchanged.

### m2. Expand the literature review

I will organize Related Work around what information each system receives and what decisions it makes. The comparison below is a reading and writing plan. I will check publication metadata and recent work again before submission.

| Source | What I will contrast with this design |
|---|---|
| [ChatRepair, Xia and Zhang](https://arxiv.org/abs/2304.00385) | Conversational feedback and repair history versus one bounded revision |
| [RepairAgent](https://arxiv.org/abs/2403.17134) | Agent decisions and tool use versus a predetermined evaluation loop |
| [Agentless](https://arxiv.org/abs/2407.01489) | Localization followed by repair versus a supplied target |
| [RAP-Gen](https://arxiv.org/abs/2309.06057) | Retrieved historical bug-fix examples versus snippets from the buggy repository |
| [DebugRepair](https://arxiv.org/abs/2604.19305) | Intermediate debugging evidence versus a limited failure observation |

I will compare benchmarks, repair scope, context, attempt budgets, test access and verification before discussing outcomes. I will avoid ranking systems using raw rates from unlike benchmarks. Status: source map prepared, synthesis pending.

### m3. Python 3.12 audit versus 3.13 execution

The earlier static audit and evaluation ran under different versions. The replay used Python 3.13.18 in Docker for compilation and execution. Some host-side AST diagnostics still use the local interpreter. They remain exploratory. In 1.2 I will use the same pinned interpreter for all authoritative parsing, compilation and test verdicts, record versions and flag discrepancies. See [runtime evidence](audit.md). Status: replay aligned, end-to-end check pending.

### m4. Figures 1 and 2 and task-level Table 2

I will replace Figure 1 with the verified workflow, including eligibility and both independent retries. Figure 2 will show where attempts stop, with counts and denominators by arm, or be removed if it repeats Table 2. Table 1 will reconcile the full cohort. Table 2 will list each task and model with A/B/C first outcomes, cap flags, feedback and neutral outcomes, and test counts. A linked supplement will carry timing, hashes and exclusions. I will distinguish target-module calls from individual pytest cases. Status: layout specified, results pending.

## What I am asking the guide to decide

1. Is a smaller feasibility study acceptable, or should I first expand the benchmark for a powered comparison?
2. May I document Study 1.1 as interrupted and run a separate follow-up, or should the original protocol be completed unchanged?
3. Is the proposed bounded failure observation acceptable for a test-guided endpoint, and is a length-matched random control with audited relevance sufficient?

I will record the decision before implementation. No guide approval is implied by this document.
