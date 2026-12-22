# Phase 6 controlled Python cases

Prepared on 22 December 2026 at commit 537a2bd. GO for fixture preparation. Scoring remains on hold.

Each family has 10 defective functions and four clean controls. The intended change in cases.py identifies the faulty region. Tests specify the required behaviour, allowing different correct implementations.

| Family | What to inspect |
| --- | --- |
| Undefined name | The expression reading an unbound name and the exact missing identifier |
| Mutable default | State leaking between calls, including a check with an explicit argument |
| Duplicate key | A repeated dictionary key overwriting a required entry |
| Boundary | Behaviour at a limit and on neighbouring inputs |
| Aggregation | Which values contribute to a result and how they are combined |

## Replay

### Verified results on 22 December 2026

The [Docker replay](isolated.json) matched the complete ordered audit, the shop image ID and the submitted script digest. All 50 defective originals failed at least one check. The 50 reference repairs passed 153/153 checks and 20 controls passed 61/61. This supersedes the initial pending status below. These are authored functions, not model repairs.

From repowise run `python -B -m study.prepare` then `python -B -m study.baseline` with the project environment active. The second command checks the saved replay and regenerates the [per-case Ruff comparison](ruff.json) in memory. It uses standard input without modifying repository files.

| Family | Matching rule and line | Clean warnings | Safe edits |
|---|---:|---:|---:|
| Undefined name F821 | 10/10 | 0/4 | 0 |
| Mutable default B006 | 10/10 | 0/4 | 0 |
| Duplicate key F601 | 10/10 | 0/4 | 0 |
| Boundary | 0/10 | 0/4 | 0 |
| Aggregation | 0/10 | 0/4 | 0 |

Guide review. The 60% detection rate reflects the deliberately balanced families and pinned rules. No warnings occurred in either logic family. Report model results separately for the 30 flagged and 20 unflagged defects because prompts include Ruff evidence. No safe edit changed any input. No AI scores are available yet.

Viva question. Why can Ruff flag an error without fixing it? A repeated dictionary key is visible in the syntax. Choosing the intended replacement key requires knowing the expected output.

On 22 December the [shop pair](../evidence/shop-isolated.json) passed in the laptop user's Docker session. Both isolated baselines matched 2/5, addition matched 5/5 and multiplication matched 0/5. Both copies restored exactly. The real 7B import also passed preview checks. These checks resolve the earlier shop and import prerequisites only.

Run Verify-Study.cmd in the repowise folder with Docker Desktop running. It uses the recorded image ID without downloads, mounts or networking. One disposable container runs all trusted originals and references in fresh function scopes. The output in private-phase4 includes the image, script digest and ordered outcomes. Compare all outcomes with audit.jsonl. Local script replay matched all 70 rows. Container replay subsequently matched all 70 rows. Never use this shared process for model-generated code.

From repowise with the project environment active, use Python 3.12.10 and Ruff 0.11.12.

```powershell
python -B -m study.prepare
```

This executes only the trusted authored fixtures. Never substitute generated code here. The command rebuilds and compares the parsed records. Use --write only to deliberately create a new version before evaluation. Preserve the prior version and record any changes.

- cases.py contains source, references and expected outputs. Keep it outside model context.
- inputs.jsonl contains the shuffled requests. Pass only the system message and prompt for one case at a time. Preserve the ID and digest for matching. Do not give a model access to the study directory.
- audit.jsonl records the family, location, hashes and ordered outcomes. P means pass, F means wrong result and N denotes the expected name error. A null reference identifies a clean control.
- summary.json records the seed, versions, rules and batch digest.

## Engineering and guide review

All 50 defective originals failed at least one check each. The 50 authored repairs passed 153/153 checks. All 20 clean controls passed 61/61. Original replay covered 214 checks. The project suite passed 26 tests and Ruff lint passed. These are fixture checks only.

A short function could be missed when its requirement used different wording. Every request now names its target. This measures targeted review with static hints. It cannot establish repository search accuracy or unaided model detection. Cases are synthetic and some share patterns, so report family breakdowns and avoid treating them as 70 independent repositories.

Phase 4 controls and the Phase 5 import have passed. The three shop examples are separate development inputs. Lock the batch digest and scoring criteria before model runs. Keep missing or invalid responses visible. Report detection and verified repairs against all 50 defects and false alarms against all 20 controls. Identify the intended fault for detection credit. Require passing all checks in isolation for behavioural repair credit. Report infrastructure failures separately.

## Student review

Why include clean code? A tool that flags everything would find every planted defect but raise 20 false alarms. Why repeat calls? A shared default can work once and retain data on the next call. Why keep the reference separate? It verifies that the task is solvable without showing the model the answer.
