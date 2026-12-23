# RepoWise AI | Desktop audit

Open **Compare** after a local review to switch models and retry on the same input. See [paired results and Colab instructions](PHASE_5.md).

On this laptop open **Start-RepoWise.cmd** in the repowise folder. For a new Windows checkout, run these commands from the repository root with 64-bit Python 3.12.10 including Tk.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r repowise\requirements-ui.txt
.\.venv\Scripts\python.exe -B repowise\desktop.py
```

The launcher looks for .venv in the checkout, then the existing sibling .venv-repowise. The current laptop uses ReportLab 4.4.9 from its existing Codex Python runtime when absent from the venv. Install the UI requirements on standalone machines. For local AI use trusted [Phase 0 binaries and weights](../docs/repowise/PHASE_0.md). Select llama-completion.exe under Runtime and the local Qwen file under GGUF model. Selection lasts for the session. No API keys required.

### Two-minute walkthrough

1. Choose the checkout and run **Quick scan** with **Analyze repository**. Inspect the ranked warnings. Double-click a heatmap row to filter the list. Color intensity follows warning counts and saturates at four. Check Scope for omissions. Pause and resume between entries. Cancel discards unfinished work after the current operation returns.
2. Choose **Load example** and **Scan + local AI**. Read the supplied issue aloud, including its operator hint. Press **Analyze repository**. Inspect the changed line and helper under Evidence. This is a guided example. [Earlier trials](PHASE_2.md) show what happened without that hint. No changes are applied.
3. Review the diff and select **Approve copy check + rollback**. The app backs up a temporary copy, checks the proposed change, restores the copy automatically and leaves the original untouched. See [Phase 4](PHASE_4.md) for the distinction between arithmetic checks and isolated tests.
4. **Export PDF** to a new filename outside the selected repository. The summary omits filenames, prompts and code. The History tab shows up to 20 static scan summaries stored in local SQLite after scanning. Only counts, rule codes, version and time are retained there.

AI mode targets one function. Double-clicking an eligible warning also requests one local review. A preview or abstention counts once toward unique files with a usable response. Other files remain unreviewed by AI. Use stationary, trusted local test trees until junction checks pass. No cloud provider is enabled.

### Phase 3 verification · 22 December 2026

At 1370d74 the checkout test counted 61 Python files, 255 functions, 4 potential bugs, 2 maintenance warnings, 76 skipped entries and zero scan errors. Heatmap rows, dashboard, scanner JSON and rendered PDF agreed. Counts depend on checkout contents. The shop scan counted two files, three functions and zero static findings. Two live CPU reviews reproduced the hinted line 5 preview in 8.668 and 6.617 seconds, including weight hashing. One file had no usable AI response. These runs reuse the same development input.

All 14 tests and Ruff passed. Tests exercised the Tk event loop with simulated picker responses. The native dialogs and launcher still need a human walkthrough. A clean standalone install and physical disconnect remain unverified. The application is read-only. AI cancellation suppresses the result and can wait for the bounded subprocess to finish.

## Quick scan CLI

Run from the repository root on Windows with the [Phase 0 environment](../docs/repowise/PHASE_0.md). Only Python 3.12 and Ruff 0.11.12 are needed. No weights or provider credentials are used.

```powershell
# For the existing pilot workspace, use ..\.venv-repowise\Scripts\python.exe
$py = '.\.venv\Scripts\python.exe'
& $py -B repowise/src/repowise/scan.py .
& $py -B -m unittest discover -s repowise -v
```

Replace the dot with a quoted folder path or omit it to open a folder picker. JSON goes to standard output. Keep reports outside the repository. They include paths, symbols and diagnostic messages. Exit 1 means scan errors occurred. Review errors and exclusions even when the findings list is empty.

The scanner inventories Python files and nested functions, including async methods. It sends each decoded source to isolated, uncached Ruff over stdin. It ignores project configuration and noqa suppressions. No selected module is imported or run. IDs derive from relative path, rule, position and message. They are stable across unchanged scans, not across line shifts.

Scope excludes links, junctions, hidden entries, common build and environment folders, selected sensitive and generated filenames, non-Python files and files over 1 MiB. A skipped directory counts once. Filename filters cannot identify every secret. Use a stationary local project, not a concurrently modified tree. Findings are review leads. F401 and F841 are maintenance notices.

## 22 December 2026 | Windows CPU check at 38d4ead

Two repository-root scans took 1.701 and 1.679 seconds. Both returned identical full reports with 51 files, 201 functions, 68 skipped entries, zero errors and six findings. Four B023 warnings concern loop variable binding and two F401 warnings concern unused imports. File content hashes outside .git were unchanged. Times cover scan() only. Skip counts vary with local artifacts.

All seven tests passed. Eight original pilot examples produced F821, B006 and F601. No warnings appeared on the three clean controls. The two logic errors remain outside this baseline. A separate test covered malformed syntax, ignored configuration, duplicate locations on one line and exclusions. Link detection was mocked. The explicit folder argument was exercised, the graphical picker was not manually tested. No physical network disconnect was performed.

## Agent team mode (23 December 2026)

Select **Scan + agent team** and analyze an issue or double-click a finding. The same selected local coding model runs separate role prompts: Bug analyst (diagnosis/location), Patch engineer (complete function replacement), Independent reviewer (approve or reject), then a deterministic structural gate. If the analyst proposes no change, the engineer is skipped and the reviewer independently checks the no-change decision. Maximum three model calls; no automatic retries, no live remote connection, no source execution. Cancel stops between calls; an in-progress bounded local subprocess may finish first.

The **Agent trace** tab shows each role's decision, timing, and reason. The existing **Evidence** tab retains full requests/responses. Disagreement, malformed output, unsupported change, or a reviewer veto produces `needs_review`, not an eligible patch. An approved candidate is only a preview; disposable copy checks and optional isolated shop tests remain user-approved. A reviewer may be wrong even when the patch is correct; the application does not treat LLM consensus as proof. The existing single-agent mode and its frozen prompt/evidence limits remain unchanged. Agent-team mode permits longer full-function packets with a conservative byte budget and 16,384-token runtime context; no silent target truncation. Local llama-completion loads the model per role, while the orchestrator also supports a provider callable for future persistent inference. Live remote invocation remains disabled in the desktop.

### Verification
The 49-test desktop/research suite passed, including seven new agent-specific tests. A single live guided shop fixture run using the existing local Qwen2.5-Coder-1.5B GGUF produced the correct analyst diagnosis (9.082 s), the correct addition patch (8.336 s), and an incorrect reviewer veto (10.528 s). Final status: `needs_review`, no patch accepted or tested, no source changed. This is a developmental smoke test, not a new research result or evidence that agent teams improve repair accuracy. No Modal credits consumed.

An additional Tk integration test exercised selecting agent mode, rendering its trace, comparison, and approval gate with a scripted provider. Passed (50 tests across the suite and added UI test); Ruff check passed for changed modules and new tests.

See [local agent smoke v1/v2](AGENT_SMOKE.md) for the complete seven-case development test. The revised v2 prompt passed the minimal release gate after Docker verification; the earlier failures remain recorded. These are not research benchmark scores.
