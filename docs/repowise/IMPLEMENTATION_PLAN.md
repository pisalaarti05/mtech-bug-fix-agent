# RepoWise AI implementation plan

Created 21 December 2026 · Updated 22 December 2026 · See the revision log for current progress.

**Part 1** — AI Agent for Open-Source Bug Fix Suggestions  
**Working paper** — Design and Evaluation of a Local-First AI Assistant for Python Bug Detection and Repair Suggestions  
**Decision record** — See the [original feasibility assessment](FEASIBILITY.md) and [current revision log](../../REVISION_PLAN.md).

## What a user gets

Choose a local Python project, select an installed model or an explicitly authorized remote provider, choose scan depth and press **Analyze repository**. Show findings immediately as the scan progresses. At completion show what was checked, what was skipped, original lines, explanations, proposed changes and evidence. Let the user reanalyze one issue with another model, compare results, export a report and optionally approve a change to a separate copy.

The strongest demonstration is to disconnect the network, scan a known example, inspect a diff, run a failing test before and after, then compare another model on the exact same input. Clearly label recorded Colab results and live inference. Never require internet for the local demo after setup.

## Scope and continuity

Part 1 promised repository context, issue understanding, suggestions and evaluation. Retain an optional bug-description box and an issue-to-code search alongside proactive scanning. Use historical issue text only from the pre-fix snapshot. Document the Python-only scope, controlled tests, selected public examples and any missing independent developer feedback with the guide before claiming full Part 1 coverage.

The earlier repair experiment produced 0/30 initial passes and 0/60 dependent revisions across five repositories. [Diagnostic evidence](../../research/v2/batch1_root_cause.md) motivates smaller edits and independent validation. These outcomes do not establish that retrieval is ineffective. Keep previous results, paused Batch 2 and unapproved Study 1.2 separate. Never pool old and new outcomes.

## Repository layout and boundaries

Use the existing project on repowise-development. Keep existing experiments and dependencies intact. At implementation time add a self-contained repowise/ package with its own environment and lock file.

| Planned location within repowise/ | Responsibility |
|---|---|
| src/repowise/scan and context | Traversal, AST symbols, Ruff JSON, retrieval and prompt limits |
| src/repowise/providers | Common request and response contract, Ollama and OpenAI adapters |
| src/repowise/validation | Diff restrictions, syntax, rescan, controlled tests and rollback |
| src/repowise/ui.py and reports.py | Tk desktop, interactive file heatmap, SQLite history and ReportLab PDF export. Phase 3 used installed Tk because Streamlit and Plotly were unavailable in the isolated environment. |
| experiments and notebooks | Versioned manifests, local scoring, user-run Colab generation |
| tests and examples | Unit tests, offline smoke tests and small original fixtures |
| scripts | Windows setup, launch and diagnostic commands |

Keep keys, raw private code, scans, environments, indexes, model weights and local reports outside Git. Publish only permitted fixtures, code, manifests and sanitized measurements. Before coding use a fresh checkout of this branch, never reset the existing working directory.

## Build sequence

Apply the review below automatically to every phase from 0 through 7, including delivery. Do not wait for a reminder or routine approval. Do not start the full experiment during development.

### Required review before closing each phase

1. **Engineering review.** Read the code changes and trace the implemented workflow against the acceptance criteria below. Check error paths, privacy, dependencies, reproducibility and regressions in earlier phases. Run the relevant tests, lint and a representative end-to-end example. Record skipped checks and why.
2. **Guide perspective.** Check alignment with Part 1, prior guide concerns and the approved scope. Trace each paper or demo claim to evidence. Check test validity, missing cases, fair comparisons and whether the results support the conclusion. Explain any change in approach. This internal review does not imply faculty approval.
3. **Student perspective.** Follow the setup and demo instructions on the intended hardware. Explain the design choice in plain English, show a working example and a limitation, and write one likely viva question with a defensible answer. Correct confusing instructions and flag untested steps.
4. **Resolve and retest.** Fix issues within scope, rerun affected checks and update documentation. Stop dependent work for unresolved correctness, safety, data integrity or evidence problems. Continue independent work only when the remaining limitation is documented with a concrete check and the phase by which it must pass. Revisit open items at the start of the next phase.
5. **Record the decision.** Update REVISION_PLAN.md on the development branch with the reviewed commit, checks and outcomes, both perspectives, viva answer, fixes, retest results, open items and next action. Use GO when criteria pass, CONDITIONAL GO for explicitly bounded work or HOLD when blocked. Before delivery reconcile all outstanding items with the demo, paper and dissertation. Give the user a short summary after each phase.

### Phase acceptance criteria

| Phase | Work and deliverable | Acceptance check | Active hours |
|---|---|---|---:|
| 0. Pilot | Isolated environment, one local model, five seeded defects and three clean controls. Time a scan, one edit and a test replay. | Reference tests and offline generation work. Apply the pilot criteria in the feasibility note. | 3–5 |
| 1. Scanner | Folder selection, file inventory, AST functions, pinned Ruff rules, stable finding IDs, scope and exclusions. | Quick scan without AI or network. Broken files reported. No project imports or changes. | 4–6 |
| 2. AI and retrieval | Retrieve enclosing function and relevant definitions. Start lexical, add compact embeddings with rank fusion for issue search. Implement Ollama model discovery and bounded output. | Show exact evidence, missing context, model ID, elapsed time and invalid output. Same input reusable across models. | 5–8 |
| 3. Interface | Scan progress, cancel/resume, ranked list, file heatmap, evidence, diff and PDF summary. | One button completes a local scan. Counts reconcile with JSON including unreviewed files. No arbitrary health score. | 5–7 |
| 4. Repair verification | Restrict proposed edits to a selected original span, backup, apply to copy, rescan, isolated tests, restore. | Reject stale or out-of-scope changes. Demonstrate one verified fix, one failed fix and rollback. | 4–7 |
| 5. Model switching | Remote opt-in, mock API tests, optional live API pilot, model comparison and Colab import/export. | Denied consent sends nothing. Retry one finding without rescanning. Detect mismatched or duplicate result IDs. | 5–8 |
| 6. Study | Prepare and review held-out tasks, freeze configuration, run comparisons, validate and summarize. | Account for every planned model and task, including failures, missing runs and clean controls. | 7–12 |
| 7. Delivery | Test Windows ZIP with setup and launcher on a clean environment, offline walkthrough, sample report, paper and viva notes. | A second person can follow instructions. Reproduce tables from sanitized data. | 7–11 |

**Total 40–64 active hours** including initial paper draft. Excludes unattended processing, reviewer delays and revisions. Prioritize local scan, model switch, evidence and verification. Defer GitHub cloning, other cloud providers, signed installer, auto-update and multiple languages. A ZIP with setup instructions is the first release. No bundled model weights.

## Runtime design

1. Quick mode runs local static analysis only. Standard mode explains flagged findings in order. Deep mode also inspects functions independently of static flags so models can identify additional logic defects. Show review limits before starting, default to five AI requests during pilot, and allow explicit continuation. Never label a partially reviewed repository fully AI-audited.
2. Resolve the selected root, skip junctions, symlinks, secrets, generated files, environments and large binaries. Ignore repository-provided tool settings. Never execute scanned code during inspection. Show syntax failures and skipped counts. Distinguish correctness issues from style and maintenance.
3. Build an evidence packet with relative path, original lines, nearby symbols, optional issue and retrieval ranks. Exclude reference answers and hidden tests. Budget against the selected model, reserve output space and log truncation or missing evidence. Use full small functions where feasible. Cache by file digest and configuration.
4. Providers consume the same packet and return suspected issue, supporting lines, explanation, suggested replacement or abstention, plus model version, time, usage and stop reason. Validate structured output. Record invalid, timeout and unavailable outcomes. A model name appearing in a list is insufficient to declare compatibility.
5. Local mode uses only a loopback inference endpoint and locally installed weights. Disable cloud-backed models, analytics and remote assets. Test with networking disabled. Colab is a separate batch experiment, never a live tunnel to a user's computer.
6. Cloud mode needs explicit provider selection, payload preview, secret filtering, approval and a request/token ceiling. Keep credentials in the local backend via environment or OS credential storage, never in the page, Git, notebook, logs or reports. Use an approved provider endpoint. No automatic remote fallback. Stop on budget, authentication or rate-limit failure. Estimate costs before calls and report actual usage afterwards.
7. Treat source comments and model text as untrusted data. No model-issued shell commands. Check target digest, paths and span before displaying a diff. Apply only after review to a disposable copy. Recheck syntax and static findings. Run approved fixtures only in a network-disabled restricted sandbox with resource limits and no credentials. Arbitrary repositories receive unverified suggestions by default.
8. Distinguish suggested, parses, warning cleared, tests passed, failed and untested. A disappearing warning is insufficient proof. Store only minimal history by default. Redact paths and snippets in exports unless explicitly included.

## Experiment protocol to freeze after pilot

**Question** — For the same Python tasks, how do model choices change detection, verified repairs, latency and cost? Treat hardware, model size, quantization and provider differences as configuration differences. Do not infer that hosting location causes quality differences.

- Development cases are permanently excluded. Prepare 50 original faulty Python examples across five predefined defect families, 10 per family, plus 20 clean controls including near misses. Include logic bugs outside Ruff coverage. Use expected behaviour, failing inputs, regression tests and reference fixes. Reject ambiguous fixtures before model runs. Keep related variants grouped and disclose synthetic scope.
- Separately scan five licence-checked public Python repositories at pinned commits. Include a small number of historical issue walkthroughs for Part 1. Record files scanned, time, warnings and manually checked examples. No precision claim from unverified warnings. Do not upload repositories to cloud services.
- Baseline is pinned Ruff with safe fixes. Phase 6 expansion approved 22 December 2026 after the Qwen results. Add DeepSeek-Coder Instruct 1.3B Q4_K_M on CPU and 6.7B NF4 on a student-operated free Colab GPU alongside Qwen2.5-Coder Instruct 1.5B and 7B. Freeze all four configurations. No commercial model or paid GPU in this comparison.
- Use the same 70 cases and order for 280 primary attempts (70 unique tasks), plus Ruff. Preserve every existing result. Keep instructions, visible code and static evidence identical with model-specific chat wrappers. Greedy decoding, no output constraint, 2048 context and 256 generated tokens. Check inputs, finish reasons and per-case hashes. Report paired outcomes by family and configuration. Do not infer a causal effect of model size.
- Secondary experiment only. Repeat both CPU models with the same JSON schema (140 additional attempts). Compare parseability, usable proposals, false alarms and verified repairs separately against their unconstrained runs. This is exploratory after Qwen formatting failures. No replacement of primary results or selection of the better answer per case. Use isolated verification only after reviewing new proposals. See [DeepSeek run sheet](../../repowise/study/DEEPSEEK.md).
- For detection give every model the same task text, code and static evidence including empty findings. Require one primary diagnosis with location or abstention. A correct location and defect type must match the predefined rubric. For repair use one bounded replacement from that response. Score all faulty cases including abstentions. Never reveal the reference patch or tests in the prompt. Do not give one model extra retries.
- Freeze a common input that fits all models, check the rendered prompt and generation finish status. If model tokenization differs, preserve identical visible evidence. Randomize case order with a recorded seed. Log cold setup separately from per-task latency. Use the same Python version for parsing and test execution.
- Validate each faulty original fails the intended assertion, its reference passes, and clean controls pass. Run the same tests on candidates. Separate harness errors from candidate failures. Report eligible denominators and a full planned-case accounting. No post-result task substitution.
- Report correct detections / faulty cases, clean false alarms / clean controls, verified repairs / faulty cases, unsupported or invalid suggestions, median latency, memory where measurable, tokens and billed API cost. Give raw paired wins, losses and ties, per-family counts and a per-case appendix. Report unavailable comparisons as missing, never zero. Include one success and one failure if observed.
- This is an exploratory system comparison. No claim that retrieval alone improves repairs, no universal model ranking and no claim that all bugs are found. A causal retrieval study would require its own controlled experiment.

## User-run Colab handoff

The student runs all Colab sessions. Provide a numbered notebook and short run sheet after the local pilot. Export only approved public or original task packets with case IDs and checksums. Select GPU, record available VRAM and versions, load one model, inspect a development case, generate with resumable checkpoints, download JSONL plus manifest and disconnect. Repeat for another model only if feasible. Import and validate hashes locally. Keep hidden tests and reference answers on the laptop. Never run downloaded code or request an API key in Colab.
