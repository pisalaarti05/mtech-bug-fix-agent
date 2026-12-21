# Guide discussion | Decision before Batch 2

## What I tested

I studied whether supplying repository code or a diagnostic message helps two models repair a known Python target. The first batch contained five repositories. Each model saw three context conditions per repository. All 30 first attempts failed, so each received two alternative retries. None of the 60 retries passed. Each retry started from the same original response within a pair.

## Questions I should be able to answer

**How do I know that the evaluator can accept a correct repair?**

I tested the buggy checkout and developer checkout twice each. I also replaced only the designated target on the buggy checkout with the developer version. All five reference replacements passed twice. This supports the evaluation path on those tasks. It does not guarantee that every valid alternative would be accepted.

**Could the answer format explain the zero?**

The parser rejected 41 responses. I checked for a single closed Python block, retained complete candidates with a changed syntax tree and removed duplicates. Five responses produced three distinct alternatives. All three failed assertions in isolated tests. The result remained zero under that specific sensitivity check. Better instructions might change future outputs, which this replay cannot measure.

**Why are 90 attempts insufficient for a general conclusion?**

There are five independent repository units at most. The prompts share the target, and the retries share their first answer. Only four distinct changed syntax trees reached verified behavioral failures. There were no pass-rate differences to explain. I cannot conclude that retrieval or feedback is ineffective.

**Why pause before the next batch?**

The supplied description sometimes repeats the code's documentation, and some class targets are labelled as functions. These are measurable task-definition issues. They do not prove that the inputs caused the failures. I paused to check whether the experiment answers the intended research question. I will report the pause and preserve the results.

## Decision requested

Should the research question concern success under the original strict output contract, or repair given a bounded failure observation? For the first question I can complete Study 1.1 unchanged. For the second I would propose a separately registered follow-up, disclosing the interruption and keeping its results separate.

## Proposed follow-up safeguards, pending approval

- Use development examples only to design the revised prompt. Do not inspect generated answers on any untouched study task until the protocol is frozen.
- Label files, classes and functions correctly. Keep the target and full specification. Provide the same sanitised baseline observation in all three contexts. No reference patch, hidden test source or exact expected answers. If that observation uses the scored test, label the outcome as test-guided repair and disclose the dependency. An independent held-out test is needed to claim generalisation.
- Keep paired contexts and enforce common budgets. Record any loss of eligibility before inference. No sampling based on model success. Keep a ledger covering every originally considered repository.
- Define one primary parser and a separate sensitivity rule in advance. Record no-ops, parseability, applicability, execution, verification and ambiguous evidence separately. Never choose the better parser per candidate.
- Set a stopping date, compute allowance and missing-data rules before inference. Test the mechanics using good and bad fixtures. Successful model fixes must never be a launch condition.
- Report all original results and deviations, including the absence of successful repairs. Do not attribute any change between studies to one intervention when multiple factors or repositories changed.

[Evidence and limitations](batch1_root_cause.md) · [Original protocol](protocol.md) · [Pre-execution amendment](guide_review.md)
