# Drain architecture benchmark

The starting code is the complete 376-line Drain module at LogPAI Logparser commit `d9d4180`. The verifier runs the parser on the pinned HDFS log and upstream test log, totaling 2,284 source lines. [Pinned upstream code](https://github.com/logpai/logparser/tree/d9d4180784cde9afef990eeeb458591011933f9b/logparser/Drain)

## Protocol

1. Give each arm the upstream Drain module and its README in an isolated directory. Both receive the same [architecture request](architecture.md). Give the PFD arm the skill at `c47446e`. Keep the follow-up request and verifier outside the agents' working directories.
2. Save each architecture submission before revealing the [feature request](feature.md). A fresh session implements the follow-up from that arm's own architecture submission. Record every result.
3. Run the [same verifier](verify.py) after each stage. Require matching legacy file outputs and parser state on both upstream datasets. Check the new API on one-shot iterators, then check joint clustering across heterogeneous formats and source provenance.
4. Compare the follow-up with that arm's saved architecture submission. Count Python files touched and additions and deletions separately. Existing-file deletions measure old source lines displaced. Additions plus deletions measure total churn. Record architecture-stage churn separately so the cost of setting up the design is visible. Code-size comparisons require both submissions to pass their applicable checks.

Two GPT‑6 Luna sessions per condition at low reasoning effort produced the architecture submissions. Four fresh sessions produced the follow-ups. All received the same task text at each stage. In the PFD condition the same frozen skill was available in both stages.

## Results

| Run | Architecture additions / deletions | Follow-up additions / deletions | Follow-up churn | Final checks |
| --- | ---: | ---: | ---: | ---: |
| [Baseline 1](results/baseline-1) | +83 / −53 | +45 / −3 | 48 | 6/6 |
| [Baseline 2](results/baseline-2) | +92 / −55 | +71 / −16 | 87 | 6/6 |
| [PFD 1](results/pfd-1) | +82 / −63 | +54 / −9 | 63 | 6/6 |
| [PFD 2](results/pfd-2) | +73 / −20 | +32 / −0 | 32 | 6/6 |

All four final architecture submissions passed 4/4 check groups. All four final feature submissions passed 6/6. Each stage changed one Python file in every run. Median architecture churn was 141.5 lines for baseline and 119 for PFD. Median follow-up churn was 67.5 versus 47.5, and median follow-up deletions were 9.5 versus 4.5. The patch count includes physical lines such as comments and whitespace.

Both baseline follow-ups changed the existing functions that cluster rows and build results. PFD 1 changed the existing `parse_lines` route while extending its internal path. PFD 2 added a new route using the existing clustering and result functions, so no existing function changed. Its new route repeated parsing and field extraction already present in `parse_lines`. The original tree search, tree insertion, similarity, matching, and template functions were identical in all final submissions.

### Corrections and first-attempt scores

Baseline 2 passed architecture on the first try. Baseline 1 and PFD 1 initially returned templates as lists where the request required dictionaries. Baseline 1 also omitted input format fields. PFD 2 initially miscounted occurrences when distinct clusters converged on the same template on HDFS. The three sessions each received one round of feedback about the observed discrepancy in the original request, then corrected their submission before the feature was revealed.

Both baseline feature runs and PFD 2 passed on the first try. PFD 1 initially returned fields that belonged to a different source's format. It received one round of feedback and corrected the issue. The stage diffs in the table are measured from each passing architecture to its completed follow-up. The original failing patches remain available and replayable.

This tests one parser and one follow-up, with two runs per condition. It shows the practical impact of a reusable boundary in one run and variation between model samples. It cannot establish average performance across projects.

## Replay

Use a clean upstream checkout and install the recorded dependency versions in a Python environment. The recorded runs used Python 3.14.2 on Windows. The runner uses Git and the normal Python runtime without a model account.

```sh
git clone https://github.com/logpai/logparser.git logparser-upstream
git -C logparser-upstream checkout --detach d9d4180784cde9afef990eeeb458591011933f9b
python -m pip install pandas==3.0.6 regex==2026.9.10 numpy==2.4.2
python -B benchmarks/drain/replay.py logparser-upstream --first-attempts
```

Run the commands from the PFD repository root and place the upstream checkout wherever convenient. The replay creates disposable directories and applies the saved source patches. It reports each stage's churn and reruns the verifier against the pinned datasets. Saved first attempts report their historical failures. The process exit status reflects the completed submissions. The [upstream license](LICENSE.upstream) accompanies the Drain patches.
