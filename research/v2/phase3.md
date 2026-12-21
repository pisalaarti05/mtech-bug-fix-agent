# Phase 3 pilot | Revision pilot verified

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

## 21 December 2026 | First wave verified offline

Both T4 sessions produced three etils attempts, three file attempts and two forced revisions each. All 16 envelopes matched their checksums, prompt reconstruction, attempt identities and stop metadata. The six real attempts matched across first and complete downloads. All stopped at EOS. This checks internal consistency without independently decoding token IDs. See [measurements](pilot_metrics.json).

| Model | Load seconds | etils A/B/C seconds | Peak allocated bytes across pilot | Synthetic first attempts matching expected AST |
|---|---:|---|---:|---:|
| Qwen | 184.97 | 35.83 / 32.82 / 25.06 | 6055346176 | 3/3 |
| DeepSeek | 168.22 | 19.11 / 6.12 / 14.96 | 5647731712 | 1/3 |

Both Qwen forced revisions matched the expected syntax tree. DeepSeek's neutral revision dropped helpers and its feedback output included prose. These are fixture observations only. Six real generations took 133.90 seconds combined. Repeating that single case 100 times implies 3.72 GPU hours for first generation alone, excluding setup, reload, idle and revisions. This is a scenario only. One repository cannot support a capacity decision.

The original rule rejected all three Qwen replacements because of embedded fences. All three parse after outer fence removal. DeepSeek returned prose in all three. Keep original scoring separate from the diagnostic parser. No regression pass rate is established.

Run `python research/v2/pilot_cpu.py` from the Windows checkout with Docker Desktop running and the original Downloads files in place. The script repeats the controls and records both scoring paths outside Git. Use only original review bundles for corresponding revisions. Inspect unresolved results before proceeding. The project owner runs Colab.

Still open are isolated verdicts, actual failure revisions, hard-disconnect recovery, CPU and free GPU capacity estimates, sample screening, cutoff and protocol freeze. Do not start final scoring.

## 21 December 2026 | Isolated first-wave replay verified

Both sets of controls reproduced assertion/pass twice. All 12 verdicts matched their attempt hashes and saved reports. The two scoring paths used the same raw outputs. Both original review bundles matched disk evidence.

| Model and rule | A target | B BM25 | C random |
|---|---|---|---|
| Qwen original | extraction | extraction | extraction |
| Qwen diagnostic | collection | collection | one test passed twice, 13 target-module function calls per run |
| DeepSeek both rules | extraction | syntax | extraction |

The diagnostic pass is excluded from the original score. These observations cover one development repository only. Setup took 22.42 s, original replay 13.33 s and diagnostic replay 19.07 s. At 100 identical tasks one original replay per task plus setup would take about 0.38 CPU-host hours elapsed, excluding screening, revisions and retries. Do not extrapolate this as guaranteed throughput.

### Owner-run revision wave

1. Open [the revision notebook](https://colab.research.google.com/github/pisalaarti05/mtech-bug-fix-agent/blob/v2-development/notebooks/phase3_revision.ipynb) on a fresh free T4. Use slot 0 and leave resume unchecked. Run four code cells in order. At cell 2 upload qwen-review.json from the private-phase3 folder beside the checkout.
2. Confirm REVIEW OK before loading. Allow multiple downloads. Cell 4 saves five intermediate checkpoints and revision-qwen-complete.json. Record session time and verify the final download before releasing the runtime.
3. Repeat on a fresh free T4 with slot 1 and deepseek-review.json. Keep revision-deepseek-complete.json. If disconnected, use the same slot with resume checked and upload the review followed by the latest checkpoint. Simulated restart from checkpoint 3 passed for both slots. Real recovery remains untested.
4. Keep both complete bundles in Downloads. From the checkout run `python research/v2/revision_cpu.py` with Docker Desktop running. Keep private data out of Git. Report the two summary lines, any quota interruptions and CPU output.

[Draft protocol](protocol.md) remains open pending revision evidence, eligibility screening and free-capacity decisions.

## 21 December 2026 | Revision pilot complete

[Aggregate records](revision_metrics.json) were checked against private evidence using [the local verifier](verify_revisions.py). Both complete downloads and all ten intermediate downloads agreed with the stored attempts. The buggy and developer controls alternated assertion and pass twice. All 18 generations stopped at EOS. The two final revision bundles totalled 461,018 bytes. Peak allocated GPU memory across the 18 attempts was 6,143,326,208 bytes. Restart from checkpoint 3 was simulated, with no verified live disconnect test.

| Original rule | Extraction failures | Syntax failures | Verified passes |
|---|---:|---:|---:|
| First attempt | 5 | 1 | 0 |
| Feedback revision | 5 | 1 | 0 |
| Neutral revision | 5 | 1 | 0 |

DeepSeek B produced all three syntax failures. Extraction rejected every Qwen answer and the other DeepSeek answers before regression testing. The six failures in each revision condition are paired on the same six parents from **one** repository. No claim about the effectiveness of feedback, retrieval or model quality follows. Keep the diagnostic first-wave pass separate. In offline diagnostic parsing all six Qwen revisions retained the required definitions. Their functional correctness remains unknown. The special-token amendment applied to DeepSeek A in both branches.

### Time and capacity

| Model | First seconds | Feedback seconds | Neutral seconds |
|---|---:|---:|---:|
| Qwen | 93.71 | 95.63 | 88.19 |
| DeepSeek | 40.19 | 48.97 | 40.92 |

With all branches generated, the single case took 407.61 generation seconds. The four model loads added 1,033.86 seconds. At the observed speed, 60 similar cases would need 6.79 generation hours plus 0.29 hours per four-load cycle. A cycle per case would raise that to 24.02 hours before idle time. These scenarios exclude unrelated setup, warm-up and idle time that the exports do not measure separately. Free GPU availability remains unknown.

Operator timings for original CPU replays were 13.33 and 14.30 seconds, plus 22.42 and 23.70 seconds of setup. At 60 cases this corresponds to 0.47 host hours with shared setup or 1.23 with setup repeated per case. Many outputs failed before tests, so these scenarios may substantially understate costs for executable outputs.

### Decision

Do not carry the original parser into a scored study. [Independent parser tests](test_parser.py) passed for embedded examples, malformed and multiple blocks, prose, missing definitions and incomplete syntax. The diagnostic parser is a candidate for a separately versioned pilot. Preserve the original records and never select a parser based on the outcome of an individual attempt.

## Phase 3 closeout | 21 December 2026

[Aggregate evidence](feasibility_metrics.json) and [private verification script](verify_feasibility.py). Both pinned models consumed exactly 6,144 synthetic input tokens on Tesla T4. Qwen generated 17 tokens in 12.82 seconds and peaked at 6.33 GiB. DeepSeek generated 85 tokens in 18.76 seconds and peaked at 7.20 GiB. Both reached EOS. The second report contained the digest of the validated first download. This establishes cross-session file recovery. An abrupt crash between downloads could still lose work. The 128-token output cap did not exercise worst-case 4,096-token decoding.

The private verifier rechecked original identities, corrected extraction, raw output digests, on-disk candidate hashes, repeated controls and test reports for 18 saved candidates. The corrected parser produced the same distribution in each stage.

| Stage | Pass | Collection | Extraction | Syntax |
|---|---:|---:|---:|---:|
| First | 1 | 2 | 2 | 1 |
| Feedback | 1 | 2 | 2 | 1 |
| Neutral | 1 | 2 | 2 | 1 |

All passes came from Qwen C on the same etils task. Each distinct applied candidate passed a single designated pytest case twice. The trace counted 13 target-module function calls per run. Earlier references to 13 tests were incorrect. The original parser rejected the first attempt, which triggered both revisions. The frozen rule would stop after this first pass. Neither later pass is a recovery. Preserve the original 0/18 separately and exclude all development attempts from final scoring.

For 23 similar tasks, first generation alone projects to 0.86 GPU hours. Including both retries on every arm projects to 2.60 generation hours. Five batches with the pilot's four-load cycle add about 1.44 hours. Reserve a planning allowance of 15 minutes per batch for warm-up, operator idle and transfers, bringing this illustrative total to 5.29 GPU hours. CPU replay projects to about 0.24 elapsed host hours including five two-wave setups. Pilot timings include checkout inside replay and do not isolate it. Measure it separately in Phase 4. Larger tasks and more executed tests may cost substantially more. Free T4 access was observed twice. Future availability is unguaranteed.
