# PFD holdout protocol

The benchmark uses two maintenance tickets that were not used to tune the skill. The [ticket text](task.md), [starters](starter), [eight behavior checks](verify.py), and skill at commit `1bd934f` are frozen before generation. The earlier [development benchmark](../README.md) records how that skill version was tuned.

Run three fresh GPT‑6 Luna agents at low reasoning effort per condition. Each implements both tickets once from the same starter. For the baseline, provide the tickets and workspace. For PFD, also direct the agent to read the frozen skill and its relevant references. Agents can run their own checks. They do not receive the benchmark verifier, other submissions, or feedback from earlier trials. Keep every output.

The primary result is the number of complete ticket implementations that pass all four of their tests. Report the total test count and per-run outcome as well. For each task where both arms pass, count nonblank, non-comment runtime source lines to compare code size. Include added runtime modules in the count. Inspect shared pricing and checkout eligibility rules for duplication, and report decisions visible in the saved code. Results are descriptive. The two tasks within a run share a model session, and three sessions per condition on one model cannot establish a general effect.
