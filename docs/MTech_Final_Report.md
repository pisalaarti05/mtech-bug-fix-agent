# AI Agent for Open-Source Bug Fix Suggestions

**Final MTech project report draft**  
**Pisal Arti Arjun** · M.Tech (Artificial Intelligence and Data Science)  
**Guide** Dr. S. S. Date  
Department of Artificial Intelligence and Data Science, CSMSS Chh. Shahu College of Engineering, Chhatrapati Sambhajinagar  
Dr. Babasaheb Ambedkar Technological University, Lonere

## Abstract

Language models can propose patches for Python repositories, but adding more source code to a prompt may make a repair attempt more expensive without improving its outcome. This work evaluated repository-code retrieval for specification-driven repair using a fixed public Goldset sample and one open-weight model on a Google Colab Tesla T4. Each task supplied a behavioral specification and its buggy target. The retrieval condition also received up to three chunks ranked with BM25. The same quantized Qwen2.5-Coder-7B-Instruct snapshot generated one replacement per condition. Two of the 30 selected tasks failed preflight verification, leaving 28 matched pairs. The same two tasks passed in both conditions, yielding 7.14% per condition and a paired difference of zero percentage points. Retrieval increased mean input tokens from 1,430 to 2,587 and mean elapsed time from 31.01 to 36.93 seconds per run. In this configuration, lexical retrieval increased resource use without an observed improvement in test-verified repair success.

**Keywords** Automated program repair, repository retrieval, BM25, Goldset, Qwen2.5-Coder, regression testing.

## 1. Introduction

Open-source maintenance often requires an understanding of how a local code change interacts with surrounding repository code. A language model can suggest a replacement using a description of the expected behavior and the code that currently implements it. Repository retrieval adds context, such as related implementations or helper modules. The additional text can also compete for the model’s limited input budget.

The research question was whether adding retrieved repository code changes the proportion of test-verified repairs for a fixed model and sample. A matched comparison isolated the presence of automatically retrieved code while keeping the generation and scoring policies fixed. The project contributes a reproducible Python repair prototype, a prespecified paired evaluation, and measured repair and resource outcomes from a single-GPU setting.

## 2. Literature review

Jiang et al. compared code language models across multiple automated program repair benchmarks and examined the effect of fine-tuning. Their study identifies benchmark exposure through pretraining as a threat to fair repair evaluation [1]. The present work fixes the model snapshot and samples tasks whose fix commits postdate the model release. Earlier related repository code could still have appeared in training.

Jimenez et al. introduced SWE-bench, where a system receives a real GitHub issue and must modify a Python repository so that evaluation tests pass [2]. This study uses Goldset’s specification and known buggy target [3]. The resulting comparison concerns generating a replacement for a supplied location. It does not measure the ability to locate the fault independently from an issue description.

Agentless decomposes issue resolution into localization, repair, and validation [4]. Its use of distinct stages informs the separation between context selection, generation, and scoring here. This project supplies fault location through the benchmark and evaluates one generation with no feedback or patch reranking.

RepoCoder applies iterative retrieval and generation to repository-level code completion [5]. CodeRAG-Bench examines retrieval on a broader range of code-generation tasks, including repository-level problems, and identifies relevant-context retrieval and context use as important challenges [6]. Completion and repair require different evidence of success. The present experiment scores a repair only after the designated regression tests pass and records the resource cost of supplying the context.

BM25 ranks documents through lexical matches, term frequency and document-length normalization [7]. Applied to code chunks, it offers an inexpensive way to search for identifiers and terms shared by a specification and neighboring source files. This study evaluates that choice with a fixed Qwen2.5-Coder snapshot [8]. It does not seek to establish that repository retrieval or test-based validation is novel.

## 3. System and methodology

### 3.1 Architecture

The final evaluation path starts with the frozen manifest and the benchmark verifier. For each verified task it opens a disposable checkout at the buggy revision, prepares the prompt, invokes the pinned model, applies the replacement, and runs the designated regression test. The result is recorded as JSON. The retrieval branch inserts a lexical search of the buggy checkout before prompt construction. Reference-fix code and test content are withheld from both prompts. The checked-in CLI provides a separate issue-driven interface. The reported measurements come from the Goldset notebook.

| Component | Implementation |
| --- | --- |
| Benchmark and comparator | Goldset record, disposable Git checkout, held-out regression test |
| Repository retrieval | Python BM25 implementation, 80-line chunks, 12-line overlap |
| Generator | Qwen2.5-Coder-7B-Instruct, Transformers, PyTorch, bitsandbytes |
| Environment and evidence | Colab Tesla T4, Jupyter notebook and task-condition JSON records |

### 3.2 Benchmark and sampling

The protocol used the public Goldset revision `fe4f9bfbcb46637481242af2315c6b59951710b4`. Candidate fixes were dated after 19 September 2024. Five tasks previously used during feasibility or development were excluded. The remaining pool had 310 records from 142 repositories. A deterministic SHA-256 ranking selected one record per repository and then ranked the repositories to choose 30 tasks. The manifest was fixed before final generation. Goldset supplies behavior specifications and buggy code, with tasks at function or file granularity [3].

Preflight required the designated test to fail on the buggy snapshot and pass on the reference fix. Two tasks did not meet this rule. The requests task could not run in the verifier, which reported pytest exit code 2. The rich task failed on the reference fix. The two exclusions were recorded without replacement, leaving 28 tasks. None of the development runs contributes to the final denominator.

### 3.3 Experimental conditions

- **Without retrieval.** The model receives the specification and exact buggy target code.
- **With retrieval.** The model receives the same base prompt plus at most three BM25-ranked code chunks from the buggy checkout. The query combines the specification and target code. At most one chunk is taken per file. The target file, benchmark test file, and paths excluded by the source filter are omitted.

The same Qwen2.5-Coder-7B-Instruct snapshot, `c03e6d358207e414f1eca0bb1891e29f1db0e242`, ran under both conditions. The model used 4-bit NF4 quantization with double quantization and float16 computation. Greedy decoding retained up to 3,072 input tokens and generated at most 768 new tokens. Both prompts asked for a complete replacement while preserving the target interface unless the specification required a change. There was one generation attempt per condition. Runs proceeded in manifest order, with the baseline before retrieval for each task.

### 3.4 Test procedure and measures

Each condition rechecked the buggy and fixed snapshots, applied the candidate replacement in a disposable checkout, and scored it against the same designated regression test or tests. A successful run required both successful application and passing tests. A generated replacement that prevented test execution after successful reference checks counted as a repair failure. Problems establishing the environment or oracle were classified as exclusions before paired scoring.

For each condition the primary pass rate was the count of passing repairs divided by the number of scorable pairs. The primary effect was the retrieval pass rate minus the baseline pass rate, in percentage points. The analysis also recorded discordant pairs, exact two-sided McNemar results and a 10,000-resample paired bootstrap interval as specified. Secondary measures used observed token counts, generation time, full per-run elapsed time and the failure stage recorded by the runner.

### 3.5 Reproducibility record

| Item | Value |
| --- | --- |
| Final run date and GPU | 12 December 2026, Tesla T4 |
| Runtime | Python 3.13.18, CUDA build 13.0, PyTorch 2.14.1+cu130 |
| Model packages | Transformers 5.27.1, Accelerate 1.16.0, bitsandbytes 0.51.0, Hugging Face Hub 2.7.0 |
| Test tooling | Goldset 0.1.0 at the pinned revision |
| Frozen implementation | `d54f9fbeac811c62957ad3d36a64933e58caaf5d` |
| Colab project checkout | `9af7f4eadeb58f43a7da70beb60229a01485d2a4` |
| Sample SHA-256 | `3f2c614fea8629260da85abd81b87ff8cca0c40b39dc0dcef916142331b5c93d` |

The benchmark, model adapter and retrieval source blobs matched between the Colab checkout and the protocol’s implementation reference. The saved notebook contains the execution output. The run evidence includes one measurement per attempted task and condition, a resource report, and the recorded outcomes of the preflight checks.

## 4. Results

| Outcome | Without retrieval | With retrieval |
| --- | ---: | ---: |
| Test-verified pass | 2/28 (7.14%) | 2/28 (7.14%) |
| Executed regression test failed | 11 | 11 |
| Test could not collect or run after replacement | 15 | 15 |
| Mean input tokens | 1,430.1 | 2,586.9 |
| Mean output tokens | 463.6 | 554.8 |
| Mean generation time | 26.27 s | 32.30 s |
| Mean full run time | 31.01 s | 36.93 s |
| Recorded input count at token limit | 5/28 | 13/28 |
| Recorded output count at token limit | 10/28 | 13/28 |

The two passing tasks in both conditions were from `bastikr/boolean.py` and `brean/python-pathfinding`. The remaining 26 tasks failed in both conditions. No task passed in only one condition. The observed paired difference was 0 percentage points and the exact McNemar p-value was 1.00. Every sampled difference was zero, so the prespecified bootstrap returned an interval of [0, 0]. Resampling the observed ties yields no variation, and the interval does not establish equivalence.

The buggy revision failed as expected and the reference fix passed in all 56 scored runs. Every replacement reached the post-application test stage. Each condition produced 14 collection errors and one import error while loading pytest configuration. The `cachetools` and `python-engineio` tasks switched failure stages between conditions but failed overall in both. The records were sufficient to identify the stage, with limited tracebacks for attributing causes.

## 5. Discussion and limitations

The tested retrieval configuration increased average input by 80.9%, model generation time by 23.0%, and full per-task runtime by 19.1%. The results show no observed accuracy benefit to offset that cost for these tasks. The increase in runs at the input limit suggests inspecting prompt truncation and allocating a budget to retrieved text in a future experiment. The counts alone cannot determine which prompt text was lost or whether truncation caused a particular failure.

The collection and import failures indicate that many replacements were rejected before the regression assertions could run. Preserving imports, class interfaces and module structure is a meaningful part of repair quality. The raw diagnostics do not identify a single root cause for the collection failures. A new evaluation could record complete tracebacks, check syntax and interfaces before running tests, and compare fixed token partitions or dependency-aware retrieval. These changes would require a new protocol and should be evaluated on a fresh sample.

The study covers a small public subset, one model revision, one lexical retriever and one generation per condition. The supplied fault location narrows the study’s applicability to targeted repair. The date filter limits direct exposure to the recorded fixes but cannot rule out exposure to related code. The target file was deliberately excluded from the retrieved candidates, so a target-file hit rate would be uninformative. A designated regression test can demonstrate the specified behavior without certifying broad program correctness. End-to-end time includes checkout and testing, and the archive does not isolate test-only time. The fixed condition order may also affect observed time comparisons.

## 6. Conclusion

The final evaluation completed 56 controlled repair attempts across 28 verified Goldset tasks. The two configurations passed the same 2 tasks and failed the same 26. In this setting, BM25 retrieval increased token and runtime costs without changing test-verified success. The observed failures suggest that future work should measure preservation of code structure and the effective prompt presented to the model alongside improvements in retrieval relevance.

## References

1. N. Jiang, K. Liu, T. Lutellier, and L. Tan. “Impact of Code Language Models on Automated Program Repair.” ICSE, 2023. <https://arxiv.org/abs/2302.05020>
2. C. E. Jimenez et al. “SWE-bench: Can Language Models Resolve Real-World GitHub Issues?” ICLR, 2024. <https://arxiv.org/abs/2310.06770>
3. A. Salvo. “Goldset.” Public dataset and verifier at revision `fe4f9bf`. <https://github.com/andysalvo/goldset/tree/fe4f9bfbcb46637481242af2315c6b59951710b4>
4. C. S. Xia, Y. Deng, S. Dunn, and L. Zhang. “Agentless: Demystifying LLM-based Software Engineering Agents.” arXiv:2407.01489, 2024. <https://arxiv.org/abs/2407.01489>
5. F. Zhang et al. “RepoCoder: Repository-Level Code Completion Through Iterative Retrieval and Generation.” EMNLP, 2023. <https://aclanthology.org/2023.emnlp-main.151/>
6. Z. Z. Wang et al. “CodeRAG-Bench: Can Retrieval Augment Code Generation?” arXiv:2406.14497, revised 2025. <https://arxiv.org/abs/2406.14497>
7. S. Robertson and H. Zaragoza. “The Probabilistic Relevance Framework: BM25 and Beyond.” Foundations and Trends in Information Retrieval, 2009. <https://doi.org/10.1561/1500000019>
8. B. Hui et al. “Qwen2.5-Coder Technical Report.” arXiv:2409.12186, 2024. <https://arxiv.org/abs/2409.12186>
