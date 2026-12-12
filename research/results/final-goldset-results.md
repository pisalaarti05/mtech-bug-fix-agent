# Final Goldset evaluation results

The final evaluation on 12 December 2026 used the frozen 30-task public Goldset sample and Qwen2.5-Coder-7B-Instruct in 4-bit NF4 on a Tesla T4. Two tasks were excluded before generation under the frozen verification rule, leaving 28 tasks and 56 scored runs. Every scored run confirmed that the buggy revision failed its regression test and the reference fix passed.

## Test-verified success

| Measure | Without retrieval | With retrieval |
|---|---:|---:|
| Scored runs | 28 | 28 |
| Passed | 2 (7.14%) | 2 (7.14%) |
| Failed | 26 | 26 |
| Tests failed after the replacement | 11 | 11 |
| Tests could not collect or run after the replacement | 15 | 15 |
| Mean input tokens | 1,430.1 | 2,586.9 |
| Mean output tokens | 463.6 | 554.8 |
| Mean generation time (seconds) | 26.27 | 32.30 |
| Mean end-to-end run time (seconds) | 31.01 | 36.93 |
| Runs at the 3,072-token input limit | 5 | 13 |
| Runs at the 768-token output limit | 10 | 13 |

Both conditions passed the same tasks, `bastikr/boolean.py` (`327ccfcf29deb3e4`) and `brean/python-pathfinding` (`ef8289b71c6cbf6a`). Both failed on 26 tasks. The paired difference was 0 percentage points, with zero discordant pairs and an exact two-sided McNemar p-value of 1.00. The prespecified paired bootstrap returns [0, 0] percentage points because each observed pair difference is zero. This interval is degenerate under resampling and cannot establish equivalence.

All 56 generated replacements reached the post-application test stage as inferred from the recorded runner outcomes. In each condition, 14 runs reported a collection error and one reported an import error while loading pytest configuration after replacement. The saved diagnostics generally lack full tracebacks, so specific causes cannot be assigned to each of these failures. The failure counts by stage match between conditions, although two tasks switched stages. Test-only elapsed time was unavailable in the exported fields. The target file was deliberately excluded from retrieval, so target-file hits cannot measure retrieval quality in this setup. Retrieval returned three chunks on 23 tasks, two on three tasks, one on one task, and zero on one task.

Retrieval increased average input tokens by 80.9%, generation time by 23.0%, and end-to-end run time by 19.1%. The observed success rate remained 7.14% in this sample. The comparison is exploratory and uses a single model snapshot, one retrieval setup, and a small public benchmark subset. Each pass establishes success on the recorded regression test.

## Preflight exclusions

| Repository | Fingerprint | Verification outcome |
|---|---|---|
| `psf/requests` | `6e4e66296f7f4e3a` | Pytest exited with code 2 before the test could run. |
| `Textualize/rich` | `468917a9246d3cc7` | The test failed on the reference fix, so the verifier could not distinguish the two revisions. |

## Reproducibility

- Goldset revision `fe4f9bfbcb46637481242af2315c6b59951710b4`
- Model revision `c03e6d358207e414f1eca0bb1891e29f1db0e242`
- Colab project checkout `9af7f4eadeb58f43a7da70beb60229a01485d2a4`
- Frozen implementation reference `d54f9fbeac811c62957ad3d36a64933e58caaf5d`
- Sample SHA-256 `3f2c614fea8629260da85abd81b87ff8cca0c40b39dc0dcef916142331b5c93d`
- Run archive SHA-256 `311c794483f466a5558b1fc736a05dbf480143e2f20a0b8fcb5c62e9079e3cf7`
- Runtime Python 3.13.18, CUDA build 13.0, PyTorch 2.14.1+cu130, Transformers 5.27.1, Accelerate 1.16.0, bitsandbytes 0.51.0, Hugging Face Hub 2.7.0, and Goldset 0.1.0

[Saved final evaluation notebook](../../notebooks/colab_final_evaluation.ipynb) · [Per-task measurements](goldset-final-measurements.csv) · [Final report draft](../../docs/MTech_Final_Report.md)
