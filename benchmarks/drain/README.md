# Drain architecture benchmark

The starting code is the Drain parser from [LogPAI Logparser at d9d4180](https://github.com/logpai/logparser/tree/d9d4180784cde9afef990eeeb458591011933f9b/logparser/Drain). The original module clusters real log messages and emits two CSVs. The experiment uses that complete parser and the pinned upstream HDFS and test-log datasets. It does not change upstream.

## Protocol

1. Give each arm the upstream Drain module and its README in an isolated directory. Both receive the same [architecture request](architecture.md). Give the PFD arm the skill at `c47446e`. Keep the follow-up request and verifier outside the agents' working directories.
2. Save each architecture submission before revealing the [feature request](feature.md). A fresh session implements the follow-up from that arm's own architecture submission. Record every result.
3. Run the [same verifier](verify.py) after each stage. Require matching legacy file outputs and parser state on both upstream datasets. Check the new API on one-shot iterators, then check joint clustering across heterogeneous formats and source provenance.
4. Compare the follow-up with that arm's saved architecture submission. Count Python files touched and additions and deletions separately. Existing-file deletions measure old source lines displaced. Additions plus deletions measure total churn. Record architecture-stage churn separately so the cost of setting up the design is visible. Code-size comparisons require both submissions to pass their applicable checks.

Report the model, session counts, runtime versions, and any deviations. The measured task is a single upstream component and one follow-up feature.
