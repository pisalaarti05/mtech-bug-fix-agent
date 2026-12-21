# Phase 3 pilot | Awaiting operator runs

Only the project owner runs Colab. [Open the pilot](https://colab.research.google.com/github/pisalaarti05/mtech-bug-fix-agent/blob/v2-development/notebooks/phase3.ipynb). Code is pinned to 993afc8 and the etils plan must match the Phase 2 digest before model loading. The other four cases remain excluded. No development or synthetic task enters final scoring.

1. Choose Runtime → Change runtime type → T4 GPU, free only. Use a fresh session. Leave resume unchecked and set slot to 0 for Qwen. Run the six code cells in order using Shift+Enter. Do not repeat the model load cell.
2. Cell 1 checks versions. Cell 2 reads pinned public sources without executing them. Look for PLAN OK. Cell 3 loads one model. Cell 4 prints READY. Stop on an error and keep only the traceback for troubleshooting.
3. Cell 5 generates target-only, BM25 and matched random attempts in the predetermined order. Confirm the first JSON download before continuing. Cell 6 runs three synthetic file attempts and two independent revisions of a deliberately malformed fixture. It also reopens the six first attempts with generation disabled. The injected failure is separate from model outputs.
4. Keep both downloads private outside Git. Verify the complete file downloaded and the SAVED line reports 8 entries. Record elapsed minutes including any idle time. Disconnect and delete the temporary runtime once safe. Repeat on a fresh free GPU with slot 1 for DeepSeek.
5. For a lost runtime use the same slot and resume checked. Upload the latest matching pilot JSON at cell 4. Only downloaded attempts survive. After an error with the session intact, retry the failed generation cell once the cause is resolved. Do not overwrite a good backup. A first or partial download is useful even if the complete download failed.
6. Share only the PILOT SUMMARY and SAVED lines plus elapsed minutes. Keep the bundles for private Docker verification. Never paste generated code or test logs into a public issue.

## Pending decisions

Real first attempts need isolated CPU verification before either revision branch. Measure CPU, GPU, failure and storage costs separately. Exclude fixture work from real repair rates. Test durable per-attempt recovery before final runs. Set a free-capacity cutoff, screen fresh repositories and freeze the manifest and protocol only after feasibility review.

## Paired sensitivity

[Reproduce with Python](power.py). Entries are minimum absolute differences in percentage points for 80% marginal power using a two-sided exact McNemar test at 0.0125, the conservative first Holm threshold for four comparisons. The calculation averages over a binomial discordant count for independent repository pairs. Columns assume different probabilities that the two arms disagree.

| Repositories | 10% | 20% | 30% | 40% |
|---|---:|---:|---:|---:|
| 60 | unattainable | 18.31 | 23.36 | 27.08 |
| 80 | unattainable | 16.42 | 20.36 | 23.78 |
| 100 | unattainable | 14.85 | 18.43 | 21.29 |

At 10% discordance even all disagreements favoring one arm cannot deliver 80% power here. Small gains may go undetected. Report paired uncertainty and avoid interpreting a nonsignificant comparison as equivalence.
