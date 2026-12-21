> **21 December 2026 | Phase 1 complete.** The [private replay audit](research/v2/audit.md) found no verified passes for either arm among 19 eligible historical pairs. One target-only outcome remains unresolved. The earlier v1 figures below are retained for provenance. Follow the [revision plan](REVISION_PLAN.md) for Phase 2.

# ChatGPT account handoff

Updated: 2026-12-12

## Project

- Repository: <https://github.com/pisalaarti05/mtech-bug-fix-agent>
- Canonical local checkout: `C:\Users\pisal\Documents\Codex\mtech-bug-fix-agent`
- Goal: evaluate whether repository-code retrieval changes test-verified bug-fix success for a fixed open-weight model on Goldset tasks.
- The user is completely new to coding and wants clear, patient, step-by-step guidance.
- Original Project Report Part I (read-only): `C:\Users\pisal\.codex\.chatgpt-projects\g-p-6ae58f180674819195f3e06eb4f963e3\sources\Pisal_Arti_Arjun_SY_MTech_Project_Report_Part_I.docx`

## User working preferences

- Guide the user one exact notebook section/cell at a time. Say what to click, what successful output looks like, and what to send if it differs.
- Check the latest GitHub notebook and saved outputs before asking the user to copy details.
- Take ownership of errors: inspect the code and saved evidence, prepare fixes, and choose a reasonable fallback without asking the user to invent solutions.
- The assistant runs local code and installs local dependencies as needed. The user runs only Colab steps that require Colab resources.
- Push code/notebook changes to GitHub whenever the user will need the updated version in Colab.
- Keep `PROJECT_PLAN.md` current as the work progresses.

## Current status and plan

- Current completion snapshot: [`PROJECT_STATUS.md`](PROJECT_STATUS.md), local path `C:\Users\pisal\Documents\Codex\mtech-bug-fix-agent\PROJECT_STATUS.md`.
- Work plan and next steps: [`PROJECT_PLAN.md`](PROJECT_PLAN.md), local path `C:\Users\pisal\Documents\Codex\mtech-bug-fix-agent\PROJECT_PLAN.md`.
- Full inventory of relevant files on this PC: [`PROJECT_FILES.md`](PROJECT_FILES.md), local path `C:\Users\pisal\Documents\Codex\mtech-bug-fix-agent\PROJECT_FILES.md`.
- The final 30-task evaluation is prepared but has not been run or saved to GitHub. Its exact next action is to open `C:\Users\pisal\Documents\Codex\mtech-bug-fix-agent\notebooks\colab_final_evaluation.ipynb` in Colab and run only **“1. Check GPU and disk resources.”** Inspect the output before giving another step.
- Do not rerun development pilots as final evaluation. The final notebook is pinned to Qwen2.5-Coder-7B-Instruct snapshot `c03e6d358207e414f1eca0bb1891e29f1db0e242`; do not silently switch to another model.

## Key files

- [`PROJECT_STATUS.md`](PROJECT_STATUS.md) — current status only.
- [`PROJECT_PLAN.md`](PROJECT_PLAN.md) — plan and user preferences; separate from the status file.
- [`PROJECT_FILES.md`](PROJECT_FILES.md) — exact local file locations and report inventory.
- Original Project Report Part I (read-only): `C:\Users\pisal\.codex\.chatgpt-projects\g-p-6ae58f180674819195f3e06eb4f963e3\sources\Pisal_Arti_Arjun_SY_MTech_Project_Report_Part_I.docx`.
- [`README.md`](README.md) — project overview.
- [`research/protocol/experiment-protocol.md`](research/protocol/experiment-protocol.md) — frozen comparison and analysis rules.
- [`research/protocol/goldset-evaluation-sample.csv`](research/protocol/goldset-evaluation-sample.csv) — exact 30-task sample.
- [`research/protocol/benchmark-feasibility.md`](research/protocol/benchmark-feasibility.md) — benchmark, runtime, pilot, and refinement evidence.
- [`notebooks/colab_feasibility_pilot.ipynb`](notebooks/colab_feasibility_pilot.ipynb) — completed development/feasibility notebook.
- [`notebooks/colab_final_evaluation.ipynb`](notebooks/colab_final_evaluation.ipynb) — next notebook to run.
- Python package source modules: `C:\Users\pisal\Documents\Codex\mtech-bug-fix-agent\src\bugfix_agent\`; see `PROJECT_FILES.md` for each module name.

## Prompt for the new ChatGPT account

Continue my MTech project using the current PC's files. The canonical repository is `C:\Users\pisal\Documents\Codex\mtech-bug-fix-agent`; GitHub remote: <https://github.com/pisalaarti05/mtech-bug-fix-agent>.

Read these local files before proceeding:

1. `C:\Users\pisal\Documents\Codex\mtech-bug-fix-agent\HANDOFF.md`
2. `C:\Users\pisal\Documents\Codex\mtech-bug-fix-agent\PROJECT_FILES.md`
3. `C:\Users\pisal\Documents\Codex\mtech-bug-fix-agent\PROJECT_STATUS.md` — current status only.
4. `C:\Users\pisal\Documents\Codex\mtech-bug-fix-agent\PROJECT_PLAN.md` — plan and my coding preferences.
5. `C:\Users\pisal\Documents\Codex\mtech-bug-fix-agent\README.md`
6. `C:\Users\pisal\Documents\Codex\mtech-bug-fix-agent\research\protocol\experiment-protocol.md`
7. `C:\Users\pisal\Documents\Codex\mtech-bug-fix-agent\research\protocol\goldset-evaluation-sample.csv`
8. `C:\Users\pisal\Documents\Codex\mtech-bug-fix-agent\research\protocol\benchmark-feasibility.md`
9. `C:\Users\pisal\Documents\Codex\mtech-bug-fix-agent\notebooks\README.md`
10. `C:\Users\pisal\Documents\Codex\mtech-bug-fix-agent\notebooks\colab_final_evaluation.ipynb`
11. `C:\Users\pisal\Documents\Codex\mtech-bug-fix-agent\notebooks\colab_feasibility_pilot.ipynb` for completed development results.
12. Original Project Report Part I: `C:\Users\pisal\.codex\.chatgpt-projects\g-p-6ae58f180674819195f3e06eb4f963e3\sources\Pisal_Arti_Arjun_SY_MTech_Project_Report_Part_I.docx`. This is read-only reference material. Upload it as a source to this new Project if it is not present there; never modify or move the source file.
13. `C:\Users\pisal\Documents\Codex\mtech-bug-fix-agent\docs\DECISIONS.md`
14. `C:\Users\pisal\Documents\Codex\mtech-bug-fix-agent\research\literature\README.md` and `C:\Users\pisal\Documents\Codex\mtech-bug-fix-agent\research\results\README.md` — these are placeholders; the literature review and final results are still pending.
15. Python package source files:
    - `C:\Users\pisal\Documents\Codex\mtech-bug-fix-agent\src\bugfix_agent\__init__.py`
    - `C:\Users\pisal\Documents\Codex\mtech-bug-fix-agent\src\bugfix_agent\benchmark.py`
    - `C:\Users\pisal\Documents\Codex\mtech-bug-fix-agent\src\bugfix_agent\cli.py`
    - `C:\Users\pisal\Documents\Codex\mtech-bug-fix-agent\src\bugfix_agent\issue.py`
    - `C:\Users\pisal\Documents\Codex\mtech-bug-fix-agent\src\bugfix_agent\model.py`
    - `C:\Users\pisal\Documents\Codex\mtech-bug-fix-agent\src\bugfix_agent\patching.py`
    - `C:\Users\pisal\Documents\Codex\mtech-bug-fix-agent\src\bugfix_agent\prompts.py`
    - `C:\Users\pisal\Documents\Codex\mtech-bug-fix-agent\src\bugfix_agent\repository.py`
    - `C:\Users\pisal\Documents\Codex\mtech-bug-fix-agent\src\bugfix_agent\retrieval.py`
    - `C:\Users\pisal\Documents\Codex\mtech-bug-fix-agent\src\bugfix_agent\runner.py`
    - `C:\Users\pisal\Documents\Codex\mtech-bug-fix-agent\src\bugfix_agent\README.md`

I am completely new to coding. Guide me one exact Colab cell at a time in simple language. Check the latest saved GitHub notebook before asking me to copy output. The next action is to run only “1. Check GPU and disk resources” in `notebooks\colab_final_evaluation.ipynb`. Do not repeat the completed development pilots or refinement. Keep `PROJECT_STATUS.md` and `PROJECT_PLAN.md` separate and updated. Push code/notebook changes to GitHub whenever I need them in Colab. I run Colab cells; you handle local code and troubleshooting.
