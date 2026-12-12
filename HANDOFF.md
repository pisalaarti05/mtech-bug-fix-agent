# ChatGPT account handoff

Updated: 2026-12-12

## Project

- Repository: <https://github.com/pisalaarti05/mtech-bug-fix-agent>
- Goal: evaluate whether repository-code retrieval changes test-verified bug-fix success for a fixed open-weight model on Goldset tasks.
- The user is completely new to coding and wants clear, patient, step-by-step guidance.

## User working preferences

- Guide the user one exact notebook section/cell at a time. Say what to click, what successful output looks like, and what to send if it differs.
- Check the latest GitHub notebook and saved outputs before asking the user to copy details.
- Take ownership of errors: inspect the code and saved evidence, prepare fixes, and choose a reasonable fallback without asking the user to invent solutions.
- The assistant runs local code and installs local dependencies as needed. The user runs only Colab steps that require Colab resources.
- Push code/notebook changes to GitHub whenever the user will need the updated version in Colab.
- Keep `PROJECT_PLAN.md` current as the work progresses.

## Current status

The repository was checked on 2026-12-12. Its latest known commit was `f02c121` (`Prepare frozen Goldset final evaluation`); it contained no saved final-evaluation run yet.

Completed:

- The agent, prompt, BM25 repository retriever, isolated patch/test runner, Colab feasibility notebook, and diagnostic workflow are implemented.
- A one-task feasibility run and a three-task development pilot were completed.
- The 2026-11-24 refinement run used Qwen2.5-Coder-7B-Instruct snapshot `c03e6d358207e414f1eca0bb1891e29f1db0e242`. Both conditions scored 0/3 passes, 3/3 failures, and 0 skips. All six runs showed the buggy revision failing and the reference fix passing, which validated the test setup. These are development results, not final evaluation.
- A final protocol and a fixed sample of 30 records from 30 distinct repositories are prepared. The sample excludes five Goldset tasks already used for feasibility/development. Goldset's separate hidden portion is unpublished; the prepared sample uses its public release.
- A separate Colab notebook for final evaluation is prepared.

## Exact next action

Open [`notebooks/colab_final_evaluation.ipynb`](notebooks/colab_final_evaluation.ipynb) in Colab. Ask the user to run only **“1. Check GPU and disk resources”** first, then inspect the output before giving the next instruction. This final notebook is pinned to the 7B model snapshot above; do not silently switch to a smaller model. If the runtime restarts, rerun from section 1.

The remaining notebook sections are:

1. Check GPU and disk resources.
2. Download the project, pinned Goldset data, and task list.
3. Verify the 30 task tests before using the model.
4. Install model libraries and load the fixed model.
5. Run each task with retrieval off and on.
6. Review the paired results and download the run records.

After the final run, help the user retain the downloaded JSON archive, analyze paired results and failures, and update the MTech report. Do not rerun the development refinement tasks as final evaluation.

## Key files

- [`PROJECT_PLAN.md`](PROJECT_PLAN.md) — project stages, user preferences, current checkpoint, and next action.
- [`research/protocol/experiment-protocol.md`](research/protocol/experiment-protocol.md) — frozen comparison and analysis rules.
- [`research/protocol/goldset-evaluation-sample.csv`](research/protocol/goldset-evaluation-sample.csv) — exact 30-task sample.
- [`research/protocol/benchmark-feasibility.md`](research/protocol/benchmark-feasibility.md) — benchmark, runtime, pilot, and refinement evidence.
- [`notebooks/colab_feasibility_pilot.ipynb`](notebooks/colab_feasibility_pilot.ipynb) — completed development/feasibility notebook.
- [`notebooks/colab_final_evaluation.ipynb`](notebooks/colab_final_evaluation.ipynb) — next notebook to run.

## Prompt for the new ChatGPT account

Continue my MTech project from <https://github.com/pisalaarti05/mtech-bug-fix-agent>. Read `HANDOFF.md`, `PROJECT_PLAN.md`, and `research/protocol/experiment-protocol.md` first. I am completely new to coding, so guide me one exact Colab cell at a time and check the saved GitHub notebook before asking me to copy output. The next action is to open `notebooks/colab_final_evaluation.ipynb` and run only “1. Check GPU and disk resources.” Do not repeat the completed development pilots or refinement. Keep the project plan updated and push any code/notebook updates to GitHub when I need to run them in Colab. I will run Colab cells; you handle local code and troubleshooting.
