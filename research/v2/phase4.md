# Phase 4 | Study 1.1 private execution

Use the [pre-execution amendment](guide_review.md). Reopen the notebook from GitHub. Confirm STUDY 1.1 and revision 0ce1a026 after cell 1. Do not use an already-open older copy. [CPU integration](https://github.com/pisalaarti05/mtech-bug-fix-agent/actions/runs/50763245162) verified all 23 plan identities and ten model/batch simulations with synthetic outputs. The largest observed token-length deviation was 4.982%. No complete target string or matching whole snippet across arms B and C was found after whitespace normalization. Partial overlap and specification leakage remain possible.

Check that no previous batch download shares the required filename. Preserve any older copy separately. On each run record the final SESSION SECONDS line, interruptions and download names. Check every cap hit before starting a revision wave. Keep terminal summaries separate from private code and logs.

Use [the notebook](https://colab.research.google.com/github/pisalaarti05/mtech-bug-fix-agent/blob/v2-development/notebooks/phase4.ipynb) on a fresh free T4 per model and wave. Only the owner operates Colab. Keep all downloads private. The CPU script reads the default Windows Downloads directory. Each batch number is one-based. Run batch 1 first.

| Batch | Manifest positions | Slot 0 | Slot 1 |
|---|---|---|---|
| 1 | 1–5 | Qwen | DeepSeek |
| 2 | 6–10 | DeepSeek | Qwen |
| 3 | 11–15 | Qwen | DeepSeek |
| 4 | 16–20 | DeepSeek | Qwen |
| 5 | 21–23 | Qwen | DeepSeek |

1. Choose the batch, first wave, slot 0 and resume off. Run the four code cells in order. Cell 2 verifies every plan before model loading. Cell 3 warms the model. Cell 4 generates three arms per task. Allow multiple downloads. Confirm the last file has no numeric suffix before releasing the session. Record session seconds and any quota delays. Repeat with slot 1.
2. If interrupted, start a fresh session with the same batch, wave and slot and enable resume. Upload the most recent cumulative checkpoint for that run when prompted. Only downloaded attempts survive session loss. If the runtime is intact and only a download failed, rerun cell 4 to reuse local attempts. Keep the original files. Never substitute a different run for a failed result.
3. With Docker Desktop running, from the Windows checkout run `python research/v2/batch23.py 1 first`. Change 1 only for later batches. This verifies both private bundles and repeats the controls on clean checkouts. Stop on evidence mismatch, unresolved verification, missing downloads, systematic failures or any cap hit requiring review. Share only the terminal summary. Never execute generated code directly.
4. After first-wave audit, choose revision and the same batch, first slot 0 then slot 1 in separate sessions. Cell 2 takes the corresponding study23-b1-MODEL-review.json from private-phase4/b1 beside the checkout. A resume also needs the revision checkpoint. Only failed cells receive independent feedback and neutral branches. Confirm both final revision downloads and run `python research/v2/batch23.py 1 revision`.
5. Verify each batch before moving on. A completed first batch has 30 first attempts. The number of second attempts is twice the number of verified first failures. Review every pass and every cap hit. Keep the private-phase4 directory outside Git. Stop at the [protocol cutoff](protocol.md).

## Batch 1 audit | 21 December 2026

Five repositories, 30 unique first attempts and 60 alternative revisions. Both complete waves, 16 intermediate checkpoints and two review bundles matched the local records. The five saved control sequences each reproduced assertion/pass twice. All 90 attempt identities were distinct. Original scores are preserved.

| Model and stage | Extraction | Syntax | Incomplete | Unchanged | Runtime | Assertion | Pass |
|---|---:|---:|---:|---:|---:|---:|---:|
| Qwen first | 1 | 0 | 0 | 6 | 3 | 5 | 0 |
| Qwen feedback | 3 | 0 | 0 | 2 | 4 | 6 | 0 |
| Qwen neutral | 4 | 0 | 0 | 2 | 3 | 6 | 0 |
| DeepSeek first | 10 | 4 | 1 | 0 | 0 | 0 | 0 |
| DeepSeek feedback | 11 | 4 | 0 | 0 | 0 | 0 | 0 |
| DeepSeek neutral | 12 | 3 | 0 | 0 | 0 | 0 | 0 |

All 30 paired revisions used distinct feedback versus neutral input IDs. Raw responses were identical within 11 Qwen pairs and six DeepSeek pairs. Neither branch recovered a failed parent. Qwen task 3 first attempts changed only the final newline. They remain assertion failures. DeepSeek frequently returned explanation text. The absence of passes on these five tasks cannot establish equivalence or general model performance.

All six length stops occurred in arm B. Qwen task 4 first and neutral, DeepSeek task 3 neutral and task 5 all three stages ended inside unfinished code fences. All six were extraction failures under the locked rule. Track by arm and task without extending budgets. Total synchronized generation was 4,360.96 seconds, excluding setup and verification. Continue the predetermined order with Batch 2, DeepSeek then Qwen.