# Evaluating AI Bug-Fix Suggestions on Controlled Python Functions

## Abstract

We evaluated RepoWise AI, a single-agent workflow that combines static analysis with language-model suggestions and isolated testing. Four configurations processed the same 50 defective Python functions and 20 clean controls. Qwen2.5-Coder 7B with Ruff evidence produced replacements that passed the supplied tests for 46 defects. It also flagged eight clean functions. The smaller Qwen configuration repaired one defect. Neither DeepSeek configuration produced an eligible replacement under the primary response rules. A separate static scan of five public repositories produced 39 warnings across 281 Python files. These findings highlight two practical constraints on automated repair. A model must return a usable edit, and a reviewer must decide whether a change is warranted.

## Results and discussion

### Diagnosis and repair

The [primary comparison](DEEPSEEK.md) comprised 280 responses to 70 distinct cases. Ruff identified 30 of the 50 defects. With access to Ruff evidence, Qwen 7B identified those 30 and another 15. It proposed 46 eligible replacements, all of which passed their assigned checks (140 individual checks). Four cases produced no eligible replacement and remained in the denominator.

Diagnosis and repair measured different outcomes. Of the 50 defects, 44 received both a credited diagnosis and a passing replacement. Two received a passing replacement without a credited diagnosis, one received only a credited diagnosis, and three received neither. The [paired comparison](PAIRED.md) showed 45 repairs unique to Qwen 7B, one shared with Qwen 1.5B and four missed by both.

The 7B configuration raised alarms on 8 of 20 clean controls (40%). The 1.5B configuration raised two alarms but returned unusable decisions for the other 18 controls. Its smaller alarm count therefore offers little evidence of greater reliability. These results support retaining human approval before applying changes.

### Response format

DeepSeek 1.3B reached the output limit on eight cases and returned invalid JSON on 62. DeepSeek 6.7B reached the limit on 34 and returned invalid JSON on 36. Neither configuration supplied a patch eligible for testing. These outcomes describe the workflow under its fixed response contract. They cannot establish whether an explanation embedded in a rejected answer was correct.

In a separate exploratory run with JSON constraints, DeepSeek 1.3B produced ten eligible replacements. Nine passed all checks, giving a repair rate of 9/50 (18%). Qwen 1.5B returned parseable JSON in all 70 cases but produced no eligible replacement. Enforcing JSON syntax alone did not ensure a usable edit.

### Public repository scans

A [separate static analysis](PAPER_REVIEW.md#full-repository-scans) covered 3,178 functions across five pre-fix snapshots. Of 39 warnings, 16 concerned unused imports and 17 concerned unused local variables. The remaining six involved mutable defaults (three), loop-variable binding (one), a repeated dictionary key (one) and a redefinition in test code (one). In boltons, two entries assigned different plural forms to the same dictionary key. The second value overwrote the first. This warning was unrelated to the historical singularization defect.

None of the warnings identified the five selected historical defects. The public scan evaluated static coverage only. We did not run model-generated repairs on those repositories or estimate warning precision.

### Limitations

The controlled functions span five authored defect families. Passing a finite test suite cannot guarantee correctness on other inputs. The 92% result applies only to the 50 controlled defects. Differences in model families, prompt wrappers, quantization and execution environments prevent attributing the observed differences to parameter count alone. The design does not isolate the effect of retrieval.
