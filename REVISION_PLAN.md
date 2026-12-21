# M.Tech bug-fix agent | Revision plan v2

21 December 2026 · Planning complete · Implementation pending · Additional spending limit ₹0

**Start every session here.** Read this file and PROJECT_STATUS.md. Follow the first unchecked step below. Record the date, commit, evidence path, counts, blocker and next step in the log after each milestone. This file governs v2 where older plans conflict. Preserve all v1 records and reports. Never overwrite a frozen protocol or silently combine versions.

## Research questions and decisions

1. Does BM25 repository context improve verified first-attempt regression passes versus target only?
2. Does BM25 outperform an equal-length random repository context? Random code can be relevant by chance.
3. How often does one feedback-guided revision recover a failed attempt? If the matched retry control runs, what does diagnostic feedback add beyond revision alone?
4. What changes across models, target types, failure categories, tokens and time? These comparisons are exploratory.

Keep the known-location Python task, Goldset snapshot fe4f9bfbcb46 (resolve full revision), existing BM25 and complete function/file replacement. No fine-tuning, new dataset, paid inference or autonomous repository search. A regression pass is evidence on the designated tests, not proof of a correct general fix.

## 1 · Repair the evaluator before using GPU time

- [ ] Create a v2 development branch. Record v1 code, data, package and model revisions. Locate the 56 archived candidates, reconcile by fingerprint and condition. Update README, PROJECT_STATUS and HANDOFF pointers without deleting historical results. V1 had two recorded passes per arm and one remaining after the paper's syntax audit. Neither rate is a verified v2 result.
- [ ] Trace src/bugfix_agent/benchmark.py (run_goldset_record) through the installed Goldset replacement and pytest helpers. Add an instrumented verifier. Reproduce boolean.py and python-pathfinding first. Compare raw response, extracted replacement, actual on-disk file and imported source. Check function boundaries, indentation, code fences, package shadowing and cached imports. Do not assume a cause.
- [ ] In a disposable, isolated worker without secrets, credentials or mounted personal drives, use a clean buggy checkout for each candidate. Keep tests and reference fixes outside model context. Restrict network during testing, set resource/time limits and separate dependency setup. Do not run untrusted code in a credentialed notebook process.
- [ ] Preflight twice with identical test IDs. Require the intended assertion failure on buggy code and a real pass on the developer fix. Exclude flaky, missing, skipped or zero-test cases with reasons. Restore the buggy revision before generation. Save the actual interpreter and dependency versions. Compile the entire modified module under the same interpreter used for testing (target Python 3.13.18 where available).
- [ ] Require only the intended target changed, exact expected substitution, fresh test process, correct resolved module path and source digest at load, expected test IDs executed and no failures, errors or skips. Verify execution of the target with tracing where feasible. Repeat every apparent pass from a fresh checkout. An unverified import or contradictory repeat is unresolved, never a pass.
- [ ] Unit tests must reject a stale installed copy, invalid syntax, no-op substitution, wrong target, empty collection and skipped tests. Include known-good function and file replacements. Replay all recoverable v1 candidates without regenerating. Review all 15 non-running cases per arm individually. Preserve missing evidence as unknown.
- [ ] Save research/v2/audit.md and replay.csv with original and new verdicts, cause and supporting logs. Separate model syntax, malformed output, candidate-induced collection errors and assertion failures from harness, dependency and timeout issues. Retry infrastructure failures with the same saved candidate, never a free new model attempt. Resolve or report remaining missing pairs with sensitivity bounds.

**Exit check** All fixtures behave as intended, every accepted pass has execution evidence, and v1 discrepancies are explained or explicitly unresolved with safeguards demonstrated on new runs.

## 2 · Implement the experiment

- [ ] src/bugfix_agent/model.py — keep Qwen/Qwen2.5-Coder-7B-Instruct at the original pinned snapshot. Add deepseek-ai/deepseek-coder-6.7b-instruct as the preferred independent coding model. Its project-level code training, instruction tuning, 16K window and comparable size suit this task. This is a feasibility choice, not a performance prediction. StarCoder2-7B is a base model. IBM Granite 3.3 8B Instruct is a fallback if DeepSeek fails compatibility checks. Document any switch before freezing and revisit dataset dates for a later model.
- [ ] Pin both weights, tokenizers, templates and package versions. Check licenses, EOS handling, special tokens and loading without unreviewed remote code. Load one model at a time, batch size one, 4-bit NF4 and FP16 compute where supported. Smoke-test each model on the actual free GPU. Keep a common semantic prompt and model-native chat formatting.
- [ ] Remove silent truncation after chat formatting. Start pilot at 4,096 input tokens, try 6,144 if needed. Reserve instructions, full specification and complete buggy target first. Reserve revision space for previous candidate and feedback. Pack complete context snippets within the remainder. Verify actual final input IDs, target coverage, retained excerpts and generation marker. If a full task cannot fit both models and all arms, flag before selection. No silent target cutting.
- [ ] src/bugfix_agent/retrieval.py — reuse collect_chunks and retrieve. A = target only. B = up to three BM25 snippets. C = seeded random snippets from the same eligible buggy repository excluding B selections, target, tests, docs and reference material. Match B on snippet count and added formatted tokens within 5% per model, including headers. Use a deterministic matching rule and log deviations. Preflight eligibility before seeing outcomes. Record excluded short repositories. Reuse the same context per arm for revisions.
- [ ] Scale output to target length, starting with max(1024, ceil(1.5 × target tokens) + 128), capped at 4,096 in pilot. Respect model context and measured memory. Apply the same allowance across arms per task/model. Save stop token, token count, cap hit, extraction status and independent completeness check. A cap hit alone does not prove incomplete output. Inspect all cap hits, including syntactically valid partial files.
- [ ] src/bugfix_agent/benchmark.py — first attempt uses greedy decoding. On a verified model failure, issue a second prompt containing the original task, same context, prior candidate and a bounded diagnostic (up to 256 tokens). Use syntax location, extraction error, incomplete-output signal or sanitised pytest failure as applicable. Exclude test source, secrets, developer patch and unrelated logs. Save feedback type. Run each replacement against a clean buggy checkout. Stop after a verified pass.
- [ ] Preferred control on the same failed first attempt — independently ask for revision of the same candidate without the diagnostic, using a neutral review instruction. Both branches use greedy decoding and identical output budgets. Randomise branch order. Never pass the feedback revision to the control. This is two alternative second attempts, not a three-step repair chain. If free compute is tight, drop this extra control before freezing. Retain the random-context arm and feedback revision. Without the retry control report recovery only, not a causal feedback effect.
- [ ] Add tests for prompt fit, short/long targets, context matching, branch independence, feedback sanitisation, stop reasons, scheduler balance and restart without duplicate generations. Keep v1 notebook unchanged. Add notebooks/colab_v2.ipynb, configs/v2.yaml and a CPU replay entry point.

## 3 · Pilot, sample and freeze

- [ ] Use the five existing development records for the pilot, never final scoring. Include both target types and synthetic long-input fixtures if necessary. Test both models and all arms, force feedback paths in fixtures. Measure peak VRAM, setup time, generation, checkout, testing, storage, failure frequency and interrupted-session recovery. No performance-based model selection.
- [ ] Start with free Google Colab. Check Lightning AI Studio free credits as a fallback only if available with no payment or overage. Use CPU for audit, selection and reports. No paid GPU, API billing, auto-recharge or quota workarounds. ChatGPT subscription can support code review and writing. Do not use manual chats as benchmark runs. If free access expires, checkpoint and resume later.
- [ ] Estimate GPU-hours from pilot timings per model and arm including revisions, warm-up, reload and idle time. Estimate CPU hours separately. At N tasks, 6N first generations, at most 12N with feedback, 18N with both revision branches. At N=100 these are 600, 1,200 and 1,800 respectively. Record free capacity and a calendar cutoff before final execution. Never promise a fixed free quota.
- [ ] Target 100 valid distinct repositories. Preserve v1 eligibility filters and deterministic repository ordering. Prefer fresh repositories outside the 30 previously selected, exclude development examples and prevent repository overlap with pilots. Check dates against model disclosures and discuss contamination uncertainty. Do not assume all 142 repositories qualify. Freeze exclusions and reserve order before generation. Keep v1 replay separate. If necessary choose 80 or 60 valid tasks based only on eligibility and free capacity. Below 60 flag a feasibility study and revisit scope before freezing. These are planning targets, not power guarantees.
- [ ] Document detectable differences under several assumed discordance rates using paired power calculations. Freeze research/v2/protocol.md, task manifest, exclusion log, code revision, model revisions, budgets, seeds, test IDs, analysis rules, stopping rule and chosen controls before final runs. No stopping on favorable results. Version any subsequent change and rerun affected comparisons.

## 4 · Run and verify

- [ ] Warm up outside timing. Rotate all six A/B/C permutations evenly across tasks. Alternate model order across batches to avoid constant reloads. Keep paired conditions on the same GPU type and runtime when possible. Log hardware and session changes. Separate synchronized generation time, retrieval, tests, end-to-end latency and setup. Avoid pooled speed claims across unlike hardware.
- [ ] Save one atomic record per protocol/task/model/arm/attempt/branch with prompt evidence, revision parent, token usage, raw and applied code digests, test logs, verdict, timings and environment. Persist outside ephemeral runtime after each task. Keep raw evidence private and separate from untrusted workers. Commit only permitted, sanitised research records and manifests to the repository. Verify checkpoint integrity before resuming.
- [ ] For every batch check six first-attempt cells per task, valid branch counts, no duplicate IDs, correct input retention, no reference leakage, and verified pass evidence. Pause for systematic errors. Finish incomplete pairs before analysis. Audit all passes and report how many have independent extra tests where available.

## 5 · Results before writing

- [ ] Produce research/v2/results/ with per_task.csv, attempts.csv, summary.csv, exclusions.csv, failures.csv, timing.csv and a reproducible analysis script. Reconcile tables with unique records. Identify all unverified results explicitly.
- [ ] Primary outcome is first-attempt verified regression pass rate. For each model compare B−A and B−C on matched tasks. Show both-pass, both-fail and both discordant counts, absolute percentage-point differences, paired score intervals and exact two-sided McNemar tests with Holm adjustment across four primary comparisons. Do not pool six observations as independent tasks. For zero discordance report an exact upper bound and no directional evidence, never a misleading zero-width bootstrap interval.
- [ ] Secondary outcomes include cumulative verified success by attempt two, recoveries among failures, diagnostic versus neutral retry on shared failures, syntax/collection failures, truncation, context retention, timing and tokens. Break down function/file targets. Separate test feedback from syntax feedback. Report missingness and best/worst-case bounds. Do not call adaptive retries independent pass@k samples.
- [ ] Manually review representative wins, regressions and persistent failures under a predefined selection rule. Distinguish test overfitting from general correctness. Do not choose the best run after seeing results.

## 6 · Paper and guide review

- [ ] Working title — An Exploratory Evaluation of Repository Context and Test-Guided Python Repair with Two Open-Weight Language Models.
- [ ] Expand related work with ChatRepair, RepairAgent, SWE-agent, Agentless, RAP-Gen, RepoCoder and recent verified papers at submission. Compare localization, context source, feedback, models and evaluation. Verify references against original publications.
- [ ] Rewrite methods from the frozen protocol. Show selection flow, paired design, controls, attempt tree, actual budgets, runtime, version alignment and verification criteria. Explain how v1 exposed an evaluation issue and why v2 replaces its scores.
- [ ] Figure 1 shows the real verification and feedback workflow. Figure 2 shows failure categories by arm only if informative. Table 1 gives sample flow. Table 2 gives paired outcomes with task-level rows or a linked full supplement. Add recovery, cost and timing tables as space permits.
- [ ] Write abstract and conclusion last. Address sample uncertainty, two-model scope, non-independent retries, test reuse, random relevance, excluded large targets and hardware variation. Never equate a nonsignificant result with equivalence. Update the M.Tech report, repo status and paper consistently. Preserve the original manuscript. Verify author details, IJTE format and truthful AI-use disclosure reflecting actual assistance.
- [ ] Deliver a point-by-point response to all five major and four minor comments with evidence paths, section/table references and remaining limitations. Check every figure and number against analysis outputs before guide review.

## Reference links

[DeepSeek Coder](https://huggingface.co/deepseek-ai/deepseek-coder-6.7b-instruct) · [StarCoder2](https://huggingface.co/bigcode/starcoder2-7b) · [Granite](https://huggingface.co/ibm-granite/granite-3.3-8b-instruct) · [Colab limits](https://research.google.com/colaboratory/faq.html) · [Lightning pricing](https://code.lightning.ai/pricing/) · [OpenAI billing](https://help.openai.com/en/articles/9039756) · [ChatRepair](https://arxiv.org/abs/2304.00385) · [Agentless](https://arxiv.org/abs/2407.01489)

## Progress log

| Date | Completed | Evidence | Next |
|---|---|---|---|
| 2026-12-21 | Plan drafted, no new runs | This document | Locate v1 records and reproduce disputed passes |
