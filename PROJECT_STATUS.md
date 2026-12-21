> **21 December 2026 | Phase 1** Follow the [v2 revision plan](REVISION_PLAN.md). The results below are historical v1 records. Both arms recorded 2/28 passes, with 1/28 remaining after syntax screening. All v2 verdicts await isolated verification.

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
