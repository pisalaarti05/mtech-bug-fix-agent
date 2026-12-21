> **Phase 2 complete.** [CPU and tokenizer checks](research/v2/phase2.md) passed. One of five development cases met both control and context rules. Both [GPU smoke tests](research/v2/gpu_smoke.json) passed. [Phase 3](research/v2/phase3.md) is underway. [Both GPU runs were audited](research/v2/phase3.md). First Docker replay verified. Original-rule revisions and the protocol freeze remain open.

> **21 December 2026 | Phase 1 complete.** The [private replay audit](research/v2/audit.md) found no verified passes for either arm among 19 eligible historical pairs. One target-only outcome remains unresolved. The earlier v1 figures below are retained for provenance. Follow the [revision plan](REVISION_PLAN.md) for Phase 2.

# Project Status

**Status checked:** 2026-12-12  
**Canonical repository:** <https://github.com/pisalaarti05/mtech-bug-fix-agent>

## Completed

- Implemented Python repair generation, repository retrieval, and Goldset regression scoring. Completed the separate feasibility and refinement pilots.
- Froze a public Goldset sample of 30 tasks across 30 repositories. Two tasks failed preflight, leaving 28 paired tasks.
- Ran all 56 final conditions using the pinned Qwen2.5-Coder-7B-Instruct snapshot. Both conditions passed the same 2 of 28 tasks (7.14%), and both failed on the other 26. The runtime evidence and all 56 unique JSON records were checked against the saved notebook.
- Prepared the separate MTech final report draft with a sourced literature review, methodology, results, discussion and limitations. The [evidence files](research/results/) support the report.

## Pending

- Guide review and any institution-specific submission formatting or approvals.

The [project plan](PROJECT_PLAN.md) maintains the roadmap and operating decisions.
