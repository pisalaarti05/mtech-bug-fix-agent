# RepoWise AI feasibility assessment

21 December 2026 · Desktop preflight and design review only · [Implementation plan](IMPLEMENTATION_PLAN.md)

**Decision: proceed to a local pilot.** The scanner, evidence view and report are practical. Offline inference speed, repair quality and API access remain unproven. No model was run, no environment was installed, no Colab session was started and no paid request was made.

## What we checked

| Area | Evidence and implication |
|---|---|
| Laptop | Windows, Ryzen 5 5500U, 7.35 GiB visible physical RAM, Python 3.12.10. Use CPU inference, one small quantized model at a time. No local GPU dependency. |
| Storage | Roughly 28.2 GiB free on C, 120.9 on D and 44.6 on E. Prefer D for weights, indexes and sandbox data. Start with a 15 GiB working allowance excluding Docker images and check actual usage before downloading another model. |
| Tools | Ollama was absent from PATH and checked standard paths. Local port 11434 refused the model-list request. Docker CLI was not visible to this session despite earlier successful user runs. The active Python lacks Ruff, Streamlit, NumPy, pytest and OpenAI SDK. Check the actual user shell first. Use a separate environment, never change the old research environment. |
| Repository | The local Git checkout has tracked edits and untracked research files. Its recorded HEAD differs from GitHub. The new branch starts at remote v2-development commit c19fdde. No cleanup by deletion. Shell GitHub DNS failed in this session, while the GitHub connector worked. Test package and model access from normal Windows before installs. |
| Data | No new benchmark has been built or validated. Original functions plus clean cases avoid dependence on historical container builds. Public repositories still need licence, commit and size checks. Controlled success rates cannot be generalized to whole repositories. |
| Cost | Local software target is zero new spend with existing equipment. Electricity, bandwidth and any paid services are separate. API access and credit balance have not been verified. |

## Provider choices

- **Laptop** — Try Qwen2.5-Coder 1.5B Instruct in a 4-bit local build first. Record the exact digest. If memory is tight, unload the embedding model before generation, shrink the evidence packet consistently or use a smaller pilot model. Test local-only Ollama configuration and disconnect networking. A loopback URL alone does not prove offline inference.
- **Colab** — Student-operated GPU batch evaluation, first a 7B-class coding model in 4-bit, then a second compatible model only if time and GPU memory permit. Inspect available VRAM and trial one development case before committing. If disconnected, resume by case ID. If GPU is unavailable, compare two local configurations that pass the pilot or delay the larger-model comparison. Do not offer Colab as an always-on app provider.
- **OpenAI** — ChatGPT Plus and API billing are separate. Check API project access, model availability and funding privately before live use. Never paste a key into chat. Start with mocked responses. With separate spending approval, price one synthetic request and cap a batch by input/output allowance and number of calls. If no funded API access, retain the adapter as unverified and omit GPT results and cloud-comparison claims. Never substitute a manual ChatGPT conversation for an API experiment.

## Phase 0 pass criteria

Use five development defects and three clean cases outside the scored set. Include an undefined name, mutable default, duplicate key, boundary error and incorrect aggregation. Use a pinned Python environment, small synthetic repository and one reproducible test per behaviour. Conditions below are engineering targets, not observed performance.

1. Clean cases pass, all five faulty originals fail as intended, and all five references pass. Confirm actual test IDs. If isolation is unavailable, postpone generated-code execution and keep the preview read-only.
2. Two quick scans agree on paths, rules and lines. Scan only intended files and demonstrate that the original tree is unchanged. Offline mode must work with no external network.
3. The local model returns usable structured output for at least six of eight cases, including allowed abstentions. Log time, peak memory, context cuts and rejected edits. Target median under 90 seconds per short request, no out-of-memory failures. If slow, keep instant static results and queued AI review.
4. Prove one complete validation and rollback cycle with a known-good edit. Separately report actual model successes. If none pass, inspect whether output formatting, wrong context or logic was responsible before scaling. Never use the reference edit as an AI result.
5. Mock a denied remote request, missing key and interrupted batch. Verify no private payload leaves the app and local operation survives. Ensure a second model result can be aligned to the same input.
6. Publish a short pilot record with actual throughput, cost assumptions, observed limitations and go/revise decision before freezing the test manifest. A preferred model winning is never an acceptance criterion.

## Workload and affordability

70 held-out cases × 3 AI configurations gives 210 generations plus a deterministic baseline. Two Colab configurations alongside local and GPT would give 280 generations. Treat these as repeated observations on 70 cases. At 30–90 seconds per local request, one 70-case local pass would take about 35–105 minutes before setup, validation or retries. Replace the estimate with pilot timings.

For 70 GPT calls averaging 1,500 input and 400 billed output tokens, estimate 105,000 input and 28,000 output tokens. Multiply by the chosen model's current per-million prices (0.105 × input rate + 0.028 × output rate), accounting separately for any other billed categories and retries. No price or funding is assumed. Keep remote calls disabled at a zero budget.

At 12–15 active hours per week, allow roughly 3–6 weeks for 40–64 hours, including an initial paper draft. A two-week target is realistic only for a narrower prototype or substantially more weekly time. The highest schedule risks are preparing valid tests, packaging on Windows and access to a second model. Drop decorative analytics and extra providers before cutting validation.

## Defensible claims

- Demonstrate offline operation, selected-source evidence and model switching. Avoid claims of uniqueness, universal model compatibility or superiority over commercial products.
- Report static findings separately from additional model diagnoses. A clean scan does not certify correctness. Keep syntax-only, warning-only and functional outcomes distinct.
- Report per-case successes and failures, false alarms, harness errors, model versions, stop reasons and costs. The guide's concerns about sample size and independent review remain limitations. Ask the guide to accept a Python-only exploratory pilot and document any change from Part 1.
- Keep the paper title neutral unless a cloud comparison actually runs. Include a short recent literature review, one real workflow figure, a measured comparison and a per-case appendix.

## Official references checked for planning

- [Ollama local and cloud settings](https://docs.ollama.com/faq)
- [Ollama model discovery](https://docs.ollama.com/api/tags)
- [Colab resource availability and runtime limits](https://research.google.com/colaboratory/faq.html)
- [ChatGPT and API billing separation](https://help.openai.com/en/articles/9039756-managing-billing-for-chatgpt-and-the-api-platform)
- [API pricing to check before any live request](https://openai.com/api/pricing/)
- [Ruff rule fixes and safety classification](https://docs.astral.sh/ruff/linter/)
