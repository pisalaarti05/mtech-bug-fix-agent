# Phase 4 | Review and rollback

22 December 2026 · [Recorded results](evidence/phase4.json) · [Guided issue](PHASE_2.md)

**Partial pass.** Disposable changes and restoration work. Keep isolated Python verification open. The Docker Linux engine pipe was missing. The CLI launcher could not access the installation registry entry and a direct launch did not yield an accessible engine. The image was not pulled. No model-generated Python ran on the host.

## What the demo proves

| Shop variant | Values for prices 0, 100, 499, 500, 501 | Expected totals matched | Ruff findings |
|---|---|---:|---:|
| Original subtraction | -40, 60, 459, 500, 501 | 2/5 | 0 |
| Hinted Qwen addition | 40, 140, 539, 500, 501 | 5/5 | 0 |
| Authored multiplication control | 0, 4000, 19960, 0, 0 | 0/5 | 0 |

These are five inputs to one synthetic function. They do not measure five independent repairs. The arithmetic checker only recognizes an exact function structure with addition, subtraction or multiplication. It uses the pinned helper's known fee schedule of 40 below 500 and zero otherwise. It evaluates that operator on fixed integers without executing the submitted source. Passing does not count as a verified Python fix. The deliberately wrong edit is a harness control, never an AI result.

## Reproduce

On the pilot laptop, start Docker Desktop in Linux mode and double-click Verify-Shop.cmd from this folder as the normal desktop user. If the image is absent, the launcher offers a one-time download. The runner itself never pulls. Each completed attempt creates a timestamped shop-controls JSON file in private-phase4 beside the checkout. Only the final PASS message counts. The deliberately incorrect multiplication must show failed. Both trials must use the same image and match the exact baseline, candidate outputs and restoration records. This check covers only the shop example.

Follow the [desktop walkthrough](README.md). The AI review panel shows the outcome and Evidence contains the original and candidate digests, rule lists, per-input outputs, rollback result and separate Python status. A fresh run with the same operator hint produced the addition preview in 7.117 seconds. The PDF reported one copy check and zero isolated suites passed.

To replay both controls without reloading Qwen, use the checkout root in PowerShell. Use the existing sibling environment on the pilot laptop or .venv on a fresh installation.

```powershell
$py = '..\.venv-repowise\Scripts\python.exe'
& $py -B -m unittest discover -s repowise
& $py -B repowise\verify_shop.py --approve-copy
```

The optional isolated replay requires Docker Desktop in Linux container mode with a trusted local python:3.12.10-slim image. Run only after the engine is available. The desktop option looks in the per-user Docker Desktop installation. For another installation, use its absolute CLI path below.

```powershell
$docker = "$env:USERPROFILE\AppData\Local\Programs\DockerDesktop\resources\bin\docker.exe"
& $docker version
& $docker image inspect python:3.12.10-slim --format '{{.Id}}'
& $py -B repowise\verify_shop.py --approve-copy --docker $docker
```

Acceptance requires the known baseline outputs in both runs, Python status passed for addition and failed for multiplication, recorded image ID, identical restoration and unchanged originals. A missing engine, missing image, timeout or baseline mismatch is a harness limitation. Never score it as a failed repair.

## Phase review at 50cc3a9

**Engineering.** Checked the scan manifest, packet digest, target span, unchanged helper, function shape, module AST and syntax before allowing a copy. Rechecked before approval was acted on. The copy contains the selected file only. Both copies were rescanned and restored byte for byte before temporary cleanup. The optional runner accepts only the shop fixture and bounded operator changes, with no network, host mounts, extra capabilities or automatic pulls. It sets a non-root user, read-only filesystem and resource limits. The runner protocol passed mocked tests only. After correcting a mock that returned two files for a single-file rescan and including the unused import warning, all 21 tests and Ruff passed.

**Guide.** The hinted example shows the value of checking behaviour after a clean scan. It cannot support autonomous repair accuracy. General repository changes get syntax and static checks only. Keep the scored study on hold and retest Docker before making functional claims. Model selection can proceed independently.

**Student.** Show the original 100 to 60 calculation and proposed 100 to 140 result. Check the boundary at 499 and 500, then show restoration in Evidence. **Viva question — Why does the PDF say zero isolated tests passed?** The arithmetic checker examined the operator successfully. Docker was unavailable, so the Python program itself was never run in isolation.
