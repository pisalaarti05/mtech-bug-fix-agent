# Batch 1 failure analysis | Before Batch 2

**Decision: pause generation.** Preserve Study 1.1 unchanged and label this investigation post hoc. The initial recommendation to continue based on valid checkpoints alone missed a systematic output-format problem. Data integrity and the ability to answer a research question are separate checks.

## Where the 90 attempts went

Five repositories × two models × three contexts yielded 30 first attempts. Two independent retries of each failed parent yielded another 60. The repository is the sampling unit. No meaningful superiority claim follows from this batch. The [original counts](phase4.md) remain authoritative.

| Disjoint outcome | Count | Interpretation |
|---|---:|---|
| Extraction rejected | 41 | 33 DeepSeek and 8 Qwen. Six unfinished blocks all occurred with BM25. |
| Syntax failure | 11 | DeepSeek prose passed through as plain text and failed Python compilation. |
| Identical Python syntax tree | 21 | 10 unchanged and 11 failing assertions. Formatting differences can move a no-op into the assertion category. |
| Missing definitions | 1 | DeepSeek omitted collect_sessions and _extract_tool_usage. The module failed to import. |
| Changed tree with verified runtime failure | 10 | Repeated TypeErrors on tasks 2 and 4. |
| Changed tree with verified assertion failure | 6 | Qwen B and C on task 2, repeated across stages. |

The AST comparison uses Python ast.dump without source locations. It ignores comments and formatting but does not prove semantic equivalence. Of 90 attempts, 50 task-specific raw outputs were distinct. Just 16 changed attempts reached an assertion or runtime failure, representing four distinct task-specific syntax trees. The same tree reappeared across all three stages within each of these comparisons. No DeepSeek response reached a verified behavioral verdict. All 30 retry pairs had different prompt token IDs, but 17 pairs returned identical text. Across both branches 26 of 60 retries exactly repeated their parent.

## Task evidence

1. sqlparse supplies a class described as a function. Its short spec repeats the class docstring. Qwen returned the existing implementation or wrapped it in commentary.
2. validate-docbr also supplies a class described as a function. Its Portuguese spec repeats the documented CNPJ behavior. Qwen changed validation logic. A raised TypeError in a generator expression. B and C failed the designated assertion.
3. hermes-hud provides a fix summary, but Qwen's three initial replacements removed only the final newline. DeepSeek's incomplete response did not define the required collector.
4. ai-market-pulse asks for a gross exposure denominator. Qwen renamed a constructor keyword from market_value to gross_exposure and raised TypeError in _build_position. The capped B outputs were incomplete.
5. boltons repeats the singularization docstring. Qwen's accepted outputs preserved the original syntax tree. DeepSeek supplied prose, examples or truncated output.

## Evaluator and design risks

- The strict extraction rule is a valid end-to-end format requirement, but counting rejections as evidence of algorithmic inability overstates the result. Do not silently swap parsers. Syntax and extraction labels also mix code and prose failures.
- Goldset's function label can denote a class. The generic instruction asks for a Python function even when a whole class is supplied. Exact target copying is unsurprising where the stated behavior duplicates the source and no failing example is given. Prompt ambiguity is a plausible contributor, not a proven cause.
- Error feedback is a category and sometimes a line number. It rarely identifies the violated behavior. For extraction errors the previous code may still contain the entire response. Greedy retries can repeat it. Random context is a single draw. All six length stops clustered in B, so keep truncation visible by arm. Neither that imbalance nor the zeros establishes a causal retrieval effect.
- The controls prove the buggy and developer checkouts behave differently. The stronger check applies only the reference replacement to the buggy checkout. A reference pass shows the harness can detect that fix. It does not establish the model had enough information to find it.
- Original 1.1 results remain immutable. Separate sensitivity checks cannot be substituted into official pass counts, retry eligibility or the original paired comparisons.

## Private parser sensitivity

[Diagnostic script](b1_diagnostic.py) checks every extraction failure for exactly one closed Python block. Six responses lacked a complete block, 22 yielded invalid code or missing top-level definitions, eight reproduced the original tree and five contained changed candidates with the required top-level names. Those five reduce to three distinct replacements across tasks 2, 4 and 5. This is a targeted diagnostic, not an exhaustive search for recoverable fixes. The script repeats the controls and uses the same isolated scorer, writing only to a separate private directory.

## Positive controls and remaining pool

[Public CPU run 50800731330](https://github.com/pisalaarti05/mtech-bug-fix-agent/actions/runs/50800731330) used [scope_check.py](scope_check.py). All five developer replacements passed twice through the same parser, substitution and Docker scorer on buggy checkouts. The full workflow succeeded. This rejects a universal always-fail explanation for these five tasks. It cannot rule out false negatives on arbitrary model responses. No private generations were uploaded to CI.

After whitespace normalization the entire spec appeared verbatim inside the buggy source for 15/23 tasks, including 3/5 in Batch 1 and 12/18 remaining. This check measures redundancy, not whether a specification is logically sufficient. It is unrelated to the earlier check for duplicate retrieval snippets.

## Earlier recommendation before private replay

Hold Batch 2. First obtain the isolated block-only sensitivity results. Even if none pass, close 1.1 as an interrupted feasibility run if the objective is to investigate repair rather than strict output compliance. Report the original five tasks, the outcome-informed reason for stopping and all deviations. Do not claim the planned 23-task study was completed.

For an independently versioned exploratory redesign, use only the original development set to test mechanics before reopening the 18 untouched tasks. Exclude Batch 1 from the new primary comparison. Retain the two models and A/B/C controls. Identify class, function or file correctly. Supply the same bounded baseline failure observation to all arms, excluding test code, solution text, paths and secrets. Check the complete model-visible input for actionable information and re-run budget matching. Never derive a new issue description from the developer patch. Require exactly one complete replacement. Predefine strict delivery and single-block recovery as separate outcomes. Log raw output compliance, no-op by syntax tree and successful application before test outcomes. Verify the reference replacement for every eligible task.

Test identical controls, formatting edge cases and fail-closed evidence gates. Declare how tasks without a safe informative observation will be reported before generation. Re-freeze sample, parser, budgets, retry policy and stopping rule. Do not tune on the remaining tasks or use a minimum observed success rate as a launch gate. If comparability under the original strict instructions is the main objective instead, complete 1.1 unchanged after diagnostics and report the output-format limitation. Never merge protocol versions.

## Completed private replay | 21 December 2026

[Verification code](verify_b1_diagnostic.py) checked the five private report checksums, the mapping from source attempts to each deduplicated candidate, candidate hashes and the stored test evidence. All 20 baseline controls reproduced the required outcomes. The three distinct recovered replacements each reached the designated test and failed an assertion.

| Repository | Original DeepSeek output | Distinct blocks | Result |
|---|---|---:|---|
| validate-docbr | Random context, feedback | 1 | Assertion failed |
| ai-market-pulse | Target only, first and both retries | 1 | Assertion failed |
| boltons | Random context, feedback | 1 | Assertion failed |

This rule recovered no additional pass among the five affected outputs. It cannot rule out every possible parser issue. It does not test what models would have generated if their feedback had changed. These are post-hoc checks on the same responses. The denominator remains five repositories, 30 first attempts and 60 dependent revisions. Do not add the three checks to the attempt count.

### Decision after replay

Keep Batch 2 paused for a protocol review. An observed zero is not a reason to drop tasks or change prompts. The substantive concerns are target labels that can misdescribe classes, ambiguous task inputs and a response contract that confounds delivery with repair. The present data cannot isolate the causal contribution of any one of these issues.

The original stopping rule forbids outcome-driven termination. Completing Study 1.1 unchanged is the way to retain the original 23-task design. If the research question requires a different task definition, report the interruption as a protocol deviation informed by Batch 1. Preserve all results. Obtain agreement on the revised question and freeze a separately labelled exploratory study before any new model execution. Never present the remaining 18 as the completed 23-task design. No redesign has been adopted.

## Extended reference audit, before further generation

[Run 50805073296](https://github.com/pisalaarti05/mtech-bug-fix-agent/actions/runs/50805073296) checked all 23 reference replacements. Twenty-two passed twice. Task 16, he-yufeng/FindJobs-Agent, passed full developer-checkout controls but its function-only reference replay was unresolved. The [developer diff](https://github.com/he-yufeng/FindJobs-Agent/commit/e419f7761573cc4d7a2978e6b12591f77c86c671) adds a module constant outside the target and references it inside the new function. The [parent module](https://github.com/he-yufeng/FindJobs-Agent/blob/cbd76673e05ceeb8ee7429315cadcb0dcfc9d7b8/llm_utils.py) lacks the constant. This is a concrete scope mismatch. The aggregate trace did not establish the exception type. A self-contained alternative may exist. This finding cannot explain Batch 1, which did not contain this task.

There are six files, four classes, twelve ordinary functions and one async function. The original metadata grouped classes with functions. Two mislabelled classes remain in the ungenerated portion. Do not use the developer patch or this finding to supply task-specific hints to models.

For 1.1 retain Task 16 in the ledger and flag the unresolved reference control. Do not silently count it as a model failure or substitute another task. In a separately approved redesign require independent target-only reference validity before generation for every task. Seventeen of the remaining 18 currently meet that check. This is an upper bound before revised prompt and budget checks.
