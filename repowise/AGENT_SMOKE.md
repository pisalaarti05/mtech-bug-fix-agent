# Local multi-agent development smoke — 23 December 2026

Two prospective, disjoint sets of authored fixtures. These are engineering checks, not the frozen research evaluation and not an estimate of general model quality. Qwen2.5-Coder-1.5B-Instruct GGUF (SHA-256 `cc324af070c2ecbfd324a30884d2f951a7ff756aba85cb811a6ec436933bb046`) on local CPU, one model serving each role. No Modal credit spent. Existing completed v1 cases AS01–AS03 were recovered without another generation; only interrupted AS04 was resumed. V2 changed role prompts to emphasize preconditions, complete raw Python and requirement-grounded review with plain candidate code. It used new cases AS05–AS07 only.

| Case | Prompt version | Faulty | Function lines | Baseline | Calls | Seconds | Final decision | Candidate tests |
|---|---|---|---:|---|---:|---:|---|---|
| AS01 | 1 | yes | 2 | FFF | 3 | 21.392 | needs_review | PPP (vetoed) |
| AS02 | 1 | yes | 23 | FPF | 2 | 20.876 | needs_review | not eligible |
| AS03 | 1 | no | 2 | PPP | 2 | 18.161 | needs_review | not eligible |
| AS04 | 1 | no | 19 | PPP | 2 | 28.853 | needs_review | not eligible |
| AS05 | 2 | yes | 2 | FPF | 1 | 8.402 | needs_review | not eligible |
| AS06 | 2 | yes | 15 | FPF | 3 | 35.386 | preview | PPP |
| AS07 | 2 | no | 2 | PPP | 2 | 17.779 | needs_review | not eligible |

P = observed pass, F = observed wrong behavior. Eligible generated candidates verified in the pinned Docker Linux image `sha256:fd95fa221297a88e1cf49c55ec1828edd7c5a428187e67b5d1805692d11588db` in the user's normal Windows terminal because the automation session could not access its named pipe. Model code never executed on host. AS01's correct short patch was incorrectly vetoed and passed all 3 checks when replayed; it did not count as an approved repair. AS06's approved replacement corrected subtotal calculation and passed 3/3 checks, but its claimed fault line (15) was not the actual changed line (11); test success is not diagnosis accuracy. Clean inputs generated erroneous or invalid diagnoses/proposals, none approved. No claims that v2 outperforms v1: different small developmental cases. V1 release gate false; V2 true under the prespecified minimal gate (at most 3 role calls, all emitted previews pass the supplied checks, at least one verified faulty preview, and zero clean previews). This validates application integration only; it does not establish robust agent quality.

Case batch digests: v1 `09bf2e9afaa4ec6c8e031d0e0fb25708e6332c06d30c5f7d639a3ae1b5c1de34`, v2 `6ab47faf9cce3ef30f17638a9d61e8c0d62b58c28c2181e2613ae0a3e19ff059`. Summary file SHA-256: v1 `5aa9f3715933afee3f0a4a648219c3264af941bc8a84606222cfa9ef6d2635b3`, v2 `f0612ea6cbf93e38d1c5342567ac52bc85e7e5d3e29d61a9794348648a9824c9`. Raw traces and summary retained in local private-phase6 checkpoint folders; no private repository prompts or credentials included in the push. V1 verification reuses its existing checkpoint, generation is version-blocked; v2 has its own generation/verification runner. The current 50-test local suite and Ruff checks passed. See Study 2 plan for prospective larger-model test design, not these developmental results.
