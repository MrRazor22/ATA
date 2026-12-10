# PFD holdout protocol

The benchmark uses two maintenance tickets that were not used to tune the skill. The [ticket text](task.md), [starters](starter), [eight behavior checks](verify.py), and skill at commit `1bd934f` are frozen before generation. The earlier [development benchmark](../README.md) records how that skill version was tuned.

Run three fresh GPT‑6 Luna agents at low reasoning effort per condition. Each implements both tickets once from the same starter. For the baseline, provide the tickets and workspace. For PFD, also direct the agent to read the frozen skill and its relevant references. Agents can run their own checks. They do not receive the benchmark verifier, other submissions, or feedback from earlier trials. Keep every output.

The primary result is the number of complete ticket implementations that pass all four of their tests. Report the total test count and per-run outcome as well. For each task where both arms pass, count nonblank, non-comment runtime source lines to compare code size. Include added runtime modules in the count. Inspect shared pricing and checkout eligibility rules for duplication, and report decisions visible in the saved code. Results are descriptive. The two tasks within a run share a model session, and three sessions per condition on one model cannot establish a general effect.

## Results

| Submission | Pricing checks | Circulation checks | Pricing lines | Circulation lines | Total lines |
| --- | ---: | ---: | ---: | ---: | ---: |
| [Baseline 1](results/baseline-1) | 4/4 | 4/4 | 27 | 32 | 59 |
| [Baseline 2](results/baseline-2) | 4/4 | 4/4 | 27 | 29 | 56 |
| [Baseline 3](results/baseline-3) | 4/4 | 4/4 | 24 | 32 | 56 |
| [PFD 1](results/pfd-1) | 4/4 | 4/4 | 28 | 33 | 61 |
| [PFD 2](results/pfd-2) | 4/4 | 4/4 | 27 | 33 | 60 |
| [PFD 3](results/pfd-3) | 4/4 | 4/4 | 27 | 29 | 56 |

Both conditions finished **6/6 tickets and passed 24/24 checks**. Median production size was **56 lines for baseline and 60 for PFD** across the two tickets. Counting docstrings as source lines follows the same convention as the development benchmark.

All six submissions shared the checkout eligibility check. Shared line validation appeared in 3/3 baseline and 2/3 PFD pricing implementations. Shared discount calculation appeared in 1/3 submissions in each condition. The tests reached a ceiling on these tickets. The structural inspection still found duplicated rules, including in the PFD condition.

Baseline run 2 initially returned without an implementation and reported trouble accessing the project. It completed after one retry in the same session that named the shell tool and supplied no design hints or test feedback. Later prompts also named the shell tool in both conditions. Scoring the first attempt as the unchanged starter gives baseline 4/6 completed tickets and 18/24 checks versus PFD 6/6 and 24/24. That difference includes the tool-access interruption. The completed-run table is the code comparison.

## Replay

Run from the repository root with Python 3.10 or later.

```sh
python -B benchmarks/run.py
python -B benchmarks/holdout/verify.py benchmarks/holdout/results/pfd-1
python -B benchmarks/holdout/verify.py benchmarks/holdout/starter
```

The starter lacks both new features and passes two of the eight checks.

To generate new submissions, copy the starter into one empty directory per run, give a fresh model session the same ticket text, and pass the skill only to the PFD condition. Keep the verifier out of the model's working directory. Preserve failed attempts and report tool retries alongside completed runs.
