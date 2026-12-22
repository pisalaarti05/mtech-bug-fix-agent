# RepoWise AI | Quick scan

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
