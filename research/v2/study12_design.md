# Study 1.2 | Proposed design for guide review

21 December 2026 · Design only · No implementation, approval, freeze or new results

**Proposed title**  
An Exploratory Evaluation of Repository Context and Diagnostic Feedback for Known-Location Python Repair

[Guide response](study12_response.md) · [Historical protocol](protocol.md) · [Batch 1 investigation](batch1_root_cause.md)

## 1. Decision and contribution

Can the pipeline turn a known buggy Python target and a bounded failure observation into a complete replacement that passes the designated regression test twice? At which step does it fail? These are the primary feasibility questions. Estimates of the benefit of BM25 and feedback are secondary and exploratory. The contribution is a reproducible account of context delivery, candidate usability, execution and verification. Do not claim autonomous localization, general correctness, a new model, or superior repair accuracy.

**Decision needed before implementation.** Seek guide agreement on feasibility as the objective. If the requirement is a sufficiently powered test of retrieval benefit, expand the benchmark under a new sampling plan first. More attempts or models on the same tasks cannot solve that problem.

Study 1.1 specified 23 repositories and no outcome-based stopping. Pausing after five was informed by outcomes. Describe it as an interruption and disclose the decision date, original plan, observed failures and scope issues. Closing early would be a deviation. Preserve the option to finish 1.1 unchanged if required. Never replace its failed rows with 1.2 results or claim a causal improvement across studies.

## 2. Cohort before generation

Use the [pinned 23-task ledger](feasibility23.json) in original rank order. The prior screen began with one task per repository, 142 in total. At 6,144 input tokens, 30 qualified, seven previously sampled repositories were removed and 23 were retained. [Full ledger](eligibility_6144.csv).

1. Preserve the five scored tasks for historical diagnosis only. Do not use them to choose prompts, examples, model settings or eligibility thresholds. The other 18 have had metadata and reference checks, but no scored model runs.
2. Apply the same single-target positive control to every candidate. Require the buggy assertion twice, full developer checkout pass twice and reference target alone passing twice on the buggy tree. Task 16 is currently unresolved because its reference function depends on a new module constant. Log it explicitly. A self-contained alternative could exist. Keep it out of the proposed primary cohort unless a versioned pre-freeze investigation resolves the reference check consistently.
3. **At most 17 candidates remain** before renewed checks. This is a feasibility ceiling, not a promised sample. No replacements, ranking by model success or cherry-picking. Freeze one row per repository including reason for every exclusion. Recheck licenses, dates, prior use, test dependencies and potential contamination. Public source exposure cannot be ruled out by commit dates.
4. Run the proposed failure-observation, prompt-fit and context checks before generating anything. Log a single first exclusion reason plus all flags. If a task has no safe informative observation, exclude it from the primary experiment and report the count. If none qualify, publish the screening result and revisit scope. Never loosen eligibility to obtain a pass.
5. Use an independent development set and synthetic fixtures only for tuning. Keep a dated record of every prompt version tried. No switching models after inspecting outcomes.

## 3. Controlled input and output

Use the two [pinned models and tokenizers](../../configs/v2.yaml), original precision, native chat templates, greedy decoding and one model per free T4 session. Inspect the actual AST boundary. Label file, class, function or async function and provide the exact replacement boundary, including indentation. Preserve all code outside it. Reject ambiguous boundaries and unsupported decorators before sampling. For file targets require the entire file. No multi-file edits.

**Baseline observation.** Execute the unchanged buggy tree twice in the private worker. Construct an allow-listed record from the same failing test in both runs. Allowed fields are target symbol, error category, relative target line if reliably attributed, and one reproducible behavior fact such as an unexpected return type, incorrect output shape, or an expected relation that failed. Obtain facts mechanically from execution. Never invent expected behavior from the reference solution. Do not transmit raw assertions, test code, test names, literal expected answers, confidential input, paths, stack dumps, credentials or developer patches. A generic AssertionError, location alone or an echo of the spec does not count. If multiple tests fail, use the first qualifying observation in frozen test-ID order. Require a second reviewer to confirm the redacted observation is informative and does not disclose an answer before freezing. If review is unavailable, flag that limitation and defer those cases.

The observation is shared verbatim by A, B and C and both models. The scored test informs the prompt. Describe this as test-guided repair. Report any independent tests separately and keep those tests hidden. No claim about unseen behavior when no independent test exists.

**Illustrative prompt, synthetic only**

> Repair the supplied Python function. Return one complete replacement in a single Python code block, without commentary. Preserve the signature and unrelated behavior.  
> Target: normalize_items  
> Specification: Return a list of normalized items.  
> Observed failure: On empty input the function returned None instead of a list.  
> Buggy target: [complete original source]  
> Repository context: [whole selected snippets, absent in A]

Use identical delimiters and instructions across conditions. Treat repository content as data. Screen control markers before use. Render and count actual final token IDs. Separate prompt order from execution order. No test or developer tree enters retrieval.

| Arm | Additional context | Interpretation |
|---|---|---|
| A | None | Baseline with the same failure observation |
| B | Up to three BM25 snippets from distinct buggy source files | Added context and length jointly |
| C | Seeded random snippets from other eligible buggy files | Matched length comparison, relevance remains uncertain |

Keep the original BM25 query of spec and buggy source. Exclude target, tests, fixtures, docs, references, generated copies and identical snippet text across B/C. Use seed 20261221 and the same snippets for both models. Match snippet count and added formatted tokens including headers within 5% for each tokenizer. Log overlap, ranks, lengths and failed matches. Before scoring, have a reviewer blind to arm and outcomes label each snippet relevant, unclear or unrelated with a short reason. Report disagreement with presumed relevance. Do not replace a random draw based on this judgement. If the guide requires strictly unrelated controls, obtain agreement on a new pre-outcome selection rule first. B versus C estimates the difference between these retrieval policies.

**Budget.** Start from 6,144 input tokens, shared 16,384 context window and maximum 4,096 output tokens. Use min(4096, max(1024, ceil(1.5 × target tokens) + 128)) per model/task across arms and retries. Reserve full prior candidate, wrapper and up to 256 diagnostic tokens before packing context. Verify rendered IDs, complete target and snippet delimiters, generation marker, hashes and actual retained lengths. Preflight all six cells together. Reject oversized inputs without trimming. Stress-test long decoding separately because the previous 6,144-token check generated at most 128 tokens. Unexpected overflow after freezing is missing evidence, never a shorter prompt substituted silently.

## 4. Scoring and revisions

Freeze one primary extractor before any study generation. Accept a complete plain Python replacement or exactly one closed Python block with only whitespace outside it. Parse the entire candidate and allow Markdown examples inside genuine docstrings. Reject prose-only responses, multiple blocks, placeholders and out-of-scope edits. Define placeholder checks on fixtures before freeze. Never repair code manually. A separate sensitivity pass may recover a single complete block surrounded by prose. Keep it out of primary scoring and retry eligibility.

Record a funnel for each model and arm. Preserve every raw digest, stop token, output count, cap hit, parser result, applied digest, execution log and final verdict privately. Keep separate flags for byte-identical, AST-identical, incomplete and capped outputs. AST equality is a proxy, not proof of semantic equivalence. Compile the full substituted module with Python 3.13.18 in the scored worker. Inspect all cap hits and syntactically valid partial outputs against required definitions and target boundaries. Use predefined rules, blind to pass outcome. Do not change budgets or reroll capped outputs.

Use clean, isolated Docker workers with networking disabled, source read-only, resource limits, no secrets or drive mounts, fresh imports, exact test IDs and pinned packages. Match source bytes at application and import. Require the designated tests to pass twice on separate clean trees. Record whether the changed symbol was actually exercised. Module tracing alone cannot prove changed-line coverage. Flag suspected test bypasses independently. Distinguish collection, syntax, runtime, assertion, incomplete, no-op and extraction failures from infrastructure or unverifiable evidence. Retry only verification of the same saved candidate. Preserve unresolved rows and explain them.

For every verified first failure, compare independent neutral and feedback revisions of that exact parent. Reuse the same context and allowance. Both receive the same previous attempt and review instruction. Only the feedback branch adds the sanitized candidate-specific diagnostic. Use failing rule and relative position for syntax, violated output rule for extraction, omitted symbol for incomplete results, or a bounded change in observed behavior for executed tests. Log unavailable detail. Never call formatting advice test feedback. Randomize branch order deterministically. Stop on a first pass. Neither branch sees its sibling. Report identical continuations, changed outputs and revision cost.

## 5. Analysis, cost and stopping

- Unit of inference is the repository. For each model and arm report counts reaching each stage, first-pass proportion over all frozen tasks, and distinguish missing cells. Report success conditional on reaching tests only as a secondary rate. Zero eligible retries means undefined recovery.
- Show both-pass, both-fail and both discordant cells for paired B versus A and B versus C per model. Report percentage-point differences and 95% paired score intervals. Retain the [frozen exploratory test conventions](protocol.md) including exact McNemar and Holm across four contrasts. Show missing-pair best and worst bounds. Never pool model, arm or retry cells as independent tasks.
- With zero disagreements in 17 fully observed pairs, the one-sided 95% upper bound is 1 − 0.05^(1/17), about 16.2%. A substantial effect could be missed. Use the actual pair count. This bound concerns discordance, not a confidence interval for retrieval benefit. No equivalence claim.
- Report recovery over shared failed parents, cumulative two-attempt success by branch, feedback type and repeated outputs. Preselect examples by manifest order per outcome group. Publish all deviations and per-task outcomes, including failures.
- With N tasks, budget 6N initial and at most 18N total generations. For N=17 these are 102 and 306. Batch 1 required 4,361 generation seconds for five tasks. Linear extrapolation gives roughly 4.1 generation hours for 17 similar tasks, excluding loading, warm-up, retries after interruptions, CPU replay and manual waiting. No quota is guaranteed. Additional spending limit ₹0. Only the owner operates Colab.
- Balance the six arm orders so counts differ by at most one. Alternate starting model across batches. Seed and save the schedule. Warm up separately and synchronize generation timing. Record setup, checkout, retrieval, decoding, tests, session interruption and elapsed wall time separately. Compare matched hardware only.
- Before launch, approve a calendar cutoff independent of interim results, plus fixed task count, compute allocation and recovery rules. No automatic extension of the 1.1 deadline. Stop on completion or cutoff. Pause on integrity failures, preserve checkpoints, document scope changes and never rerun a failed model answer to improve a score.

## 6. Approval and acceptance tests

| Gate | Evidence required before moving on |
|---|---|
| Guide decision | Written scope choice, response to sample-size concern and permission to treat 1.1 as interrupted if applicable |
| Development only | Fixtures for labels, redaction, injection markers, multi-block prose, doctests, indentation, incomplete but valid files, truncated fences, no-op, runtime, stale imports, missing tests, contradictory repeats and interrupted resume |
| Positive and negative controls | Correct target-only replacements pass twice, buggy inputs fail as specified, deliberately wrong changes cannot pass through stale imports |
| Blind preflight | Candidate and exclusion ledgers, observation review, relevance audit, rendered prompt evidence and budget checks for each model and arm |
| Freeze | New protocol ID, model and package hashes, worker image digest, parser and prompt versions, seed, branch schedule, tests, analysis script, cutoff and signed decision log |
| Publication | Independently regenerate tables, reconcile counts, audit all passes, record limitations, verify citations and write truthful AI-use disclosure |

No gate depends on observing a successful model repair. The remaining objections cannot be closed by design alone. No software changes, model calls or scored runs are part of this proposal.
