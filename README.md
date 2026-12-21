# RepoWise AI

**Phase 0 pilot · 21 December 2026**

A proposed local-first Python bug-fix assistant with selectable models, evidence, repair previews and controlled validation. No RepoWise release yet.

[Implementation plan](docs/repowise/IMPLEMENTATION_PLAN.md) · [Feasibility assessment](docs/repowise/FEASIBILITY.md) · [Progress](REVISION_PLAN.md)

[Phase 0 results and replay](docs/repowise/PHASE_0.md) · Local CPU inference tested. Generated edits remain read-only. The instructions and results below describe the previous study only.

---

> **21 December 2026 | Phase 1 complete.** The [private replay audit](research/v2/audit.md) found no verified passes for either arm among 19 eligible historical pairs. One target-only outcome remains unresolved. The earlier v1 figures below are retained for provenance. Follow the [revision plan](REVISION_PLAN.md) for Phase 2.

# Repository-Aware Bug-Fix Agent

An MTech research prototype that compares bug-fix suggestions from one language model with and without automatically retrieved Python code. It works on a disposable clone, records the exact commit, validates the suggested patch, and can run a test command before saving a local JSON record.

The current status is in [PROJECT_STATUS.md](PROJECT_STATUS.md), the roadmap is in [PROJECT_PLAN.md](PROJECT_PLAN.md), and the local file/report inventory is in [PROJECT_FILES.md](PROJECT_FILES.md). The Goldset final protocol and 30-record sample are frozen; the remaining Colab final evaluation has not yet been run. For account transfer, start with [HANDOFF.md](HANDOFF.md).

## Current implementation

The first pipeline step is in place:

- Load bug text or a public GitHub issue.
- Clone a public Git repository into a temporary folder and optionally select an exact commit.
- Retrieve Python code chunks with a small BM25 search method.
- Run either the retrieval condition or the no-retrieval baseline.
- Ask a selected Hugging Face causal language model for a unified diff.
- Validate and apply that diff only in the temporary clone.
- Optionally run a test command and save the prompt, retrieved chunks, patch, commit, and test result as JSON.

Model libraries are optional until the Colab model pilot is complete. The retriever and input handling use only Python's standard library.

## Local setup

Python 3.10 or newer and Git are required.

    py -m venv .venv
    .\.venv\Scripts\Activate.ps1
    python -m pip install --editable .

The current local environment can run the command-line interface and retrieval without model packages:

    bugfix-agent --help

## Run a repair

After selecting a model that fits the Colab pilot, install model support in the environment that will run inference:

    python -m pip install --editable ".[model]"

Then run one issue. Use a public GitHub repository URL and either issue text or a public issue URL.

    bugfix-agent --repo https://github.com/OWNER/REPOSITORY.git --issue "Describe the bug here" --model MODEL_ID --test-command "python -m pytest"

The test command executes repository code in the temporary clone. Review the repository and its test instructions before running it. The original repository is not modified. Run bugfix-agent --help to see all options, including a fixed commit and --no-retrieval.

## Goldset pilot

The Colab notebook includes a one-record Goldset runner that reuses the selected model for a matched no-retrieval/retrieval comparison. Install `python -m pip install --editable ".[model,benchmark]"` for local setup. The benchmark helper uses Goldset's verifier to confirm the recorded test fails on the buggy revision and passes on the reference revision before scoring the generated replacement. It excludes the target source and test file from retrieved context and saves each condition as a separate JSON record. This is a feasibility pilot; it is not a full benchmark result.

Run records are saved under artifacts/runs/, which is ignored by Git. Do not put access tokens or private repository URLs in committed files.

## Google Colab

Colab was used for feasibility and development pilots. The SWE-bench Lite official harness was not supported by the available runtime. Goldset prompts use a behavior specification and buggy code, not a full GitHub issue report. The completed pilots are development evidence only. Continue the frozen final evaluation with [`notebooks/colab_final_evaluation.ipynb`](notebooks/colab_final_evaluation.ipynb), one cell at a time, following the current status and protocol files.

## Project structure

- PROJECT_PLAN.md — implementation, research, and reporting roadmap.
- PROJECT_STATUS.md — current completion status and next action.
- PROJECT_FILES.md — local file inventory, including the read-only Project Report Part I source.
- HANDOFF.md — new-account setup and copyable initial prompt.
- src/bugfix_agent/ — Python application.
- research/ — literature review, experiment protocol, and results notes.
- data/ — dataset notes and local data; benchmark data is not committed.
- notebooks/ — Colab and evaluation notebooks.
- configs/ — experiment configuration files.
- workspaces/ — temporary repository checkouts and local setup files; ignored by Git.
- artifacts/ — local run outputs; ignored by Git.
