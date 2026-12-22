# RepoWise AI | IJTE evidence freeze

22 December 2026

Study snapshot: [053a1f48e901d9fac1420ff7b2389e3b6088e270](https://github.com/pisalaarti05/mtech-bug-fix-agent/tree/053a1f48e901d9fac1420ff7b2389e3b6088e270/repowise/study)

The implementation, cases, prompts, primary and secondary model responses, scoring rules and recorded execution outcomes are frozen at this commit. Later manuscript work does not extend the evaluation. Document any future correction with its reason and original value. No application or experiment changes are part of this record.

## Reading the evidence

- Read cases.py, audit.jsonl and isolated.json together. Each family has ten defects and four clean controls. F means an incorrect return, N an expected missing-name exception, E a candidate exception and P a passing check. NA means outside the test population. Consecutive symbols are checks of one function.
- inputs.jsonl fixes the input order. All 70 prompts identify a target and have no related definitions. No retrieval effect is estimated.
- The four primary batches comprise 280 responses. repairs.jsonl contains 47 eligible edits with passing checks, one from Qwen 1.5B and 46 from Qwen 7B. Ineligible responses stay in the denominator. A preview is an edit which passed structural checks. It may still be wrong.
- comparison.json reports Qwen diagnoses separately. The semantic labels need independent human review. Clean alarms include parsed fault claims even if the edit failed validation. Do not credit a missing decision as a correct abstention.
- The 140 secondary outputs are separate. schema-repairs.jsonl records ten eligible DeepSeek 1.3B edits, including nine passes. Qwen 1.5B had none eligible.
- public-scans.json is a separate static scan of five snapshots. Its 39 alerts are review leads. No real-project model repair score follows.
- The former repository-level pilot, study redesign proposals and static pilot subset must not be pooled with these results.

The manuscript and author details remain outside this repository for double-blind review.