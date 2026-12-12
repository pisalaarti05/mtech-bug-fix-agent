# Project Status

**Status checked:** 2026-12-12  
**Canonical GitHub repository:** <https://github.com/pisalaarti05/mtech-bug-fix-agent>  
**Canonical local repository:** `C:\Users\pisal\Documents\Codex\mtech-bug-fix-agent`

This file is a status snapshot only. The work plan is maintained separately in [`PROJECT_PLAN.md`](PROJECT_PLAN.md). The complete local file map, including the original Project Report Part I, is in [`PROJECT_FILES.md`](PROJECT_FILES.md).

## Overall status

The software and pilot stages are substantially complete. The frozen final evaluation is prepared but **has not been run or saved to GitHub**. The project is not finished until the final evaluation is run, analyzed, and incorporated into the MTech report.

## Completed

- Implemented the Python bug-fix agent, BM25 code retrieval, model adapter, patch handling, isolated test runner, and Goldset runner.
- Set up Colab resource checks, model installation, task verification, and paired run diagnostics.
- Completed a one-task feasibility run, a three-task development pilot, and one refinement round. These are development results, not the final evaluation.
- In the 2026-11-24 refinement, Qwen2.5-Coder-7B-Instruct snapshot `c03e6d358207e414f1eca0bb1891e29f1db0e242` scored 0/3 passes in both conditions (3 failures and 0 skips per condition). For all six runs, the buggy revision failed and the reference fix passed, validating the test setup.
- Froze the final experiment protocol and selected 30 public Goldset tasks from 30 distinct repositories. The sample excludes five records previously used for feasibility or development.
- Created the separate final evaluation notebook. Its run is fixed to the same 7B model snapshot and writes resumable result records plus a downloadable archive.
- Identified the original Project Report Part I as read-only reference material in the old ChatGPT project mirror. It is not part of the canonical GitHub repository; no revised/final report is present there yet. See [`PROJECT_FILES.md`](PROJECT_FILES.md) for its exact local path.

## Pending

1. Open `notebooks/colab_final_evaluation.ipynb` in Colab and run only **“1. Check GPU and disk resources.”** Inspect the result before proceeding.
2. Continue through the notebook one section at a time: setup, verify the 30 records, load the fixed model, run both conditions, then review and download the result archive.
3. Analyze the paired outcomes, failures, and exclusions. Keep the downloaded JSON archive.
4. Update the MTech report using the final evidence. The current report file is Part I only and must remain unchanged as a reference; create a separate revised report artifact when that stage is reached.
5. Complete the literature review and decide whether journal submission preparation remains in scope after the report is complete.

## Last known Colab resources

The successful resource report on 2026-11-24 showed Python 3.13.16, PyTorch 2.14.1+cu130, a Tesla T4 with 14.46 GiB free VRAM, and 112.54 GiB free disk. These are historical measurements, not a guarantee about a new runtime. Always rerun section 1 after a runtime restart.

## Important interpretation

- Do not claim that retrieval improved results from the three-task refinement; both conditions scored 0/3.
- Do not compare the earlier 3B pilot against the 7B refinement as a controlled comparison.
- The final 30-record public sample is not Goldset's unpublished hidden held-out set. Report this limitation.
- Do not rerun the completed development refinement as the final evaluation.

## Next action for the new account

Read [`HANDOFF.md`](HANDOFF.md), [`PROJECT_FILES.md`](PROJECT_FILES.md), and [`PROJECT_PLAN.md`](PROJECT_PLAN.md), then follow the exact next action above: ask the user to run only the resource-check section of the final evaluation notebook and inspect its output.
