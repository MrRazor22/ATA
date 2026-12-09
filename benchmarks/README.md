# Does PFD help a smaller coding model?

I gave GPT‑6 Luna two small Python projects and compared the code it wrote with and without the Primitive‑First Design skill. The first version of the skill showed little difference. After revising it from the failures, one shipment rerun passed all 13 checks with **42 lines versus the baseline's 53**, about 21% less code. The tool loop still exposed a compatibility regression.

## Method

Each comparison used fresh GPT‑6 Luna agents at low reasoning effort, separate copies of the same starter, identical task text, and the same external checks. The PFD condition could read the skill and its references. The baseline was instructed to read only its task and starter. The agents did not see the external checks, each other's code, or later requests. The original PFD trials used the skill at `a0185bd`.

- [Shipments](shipments/phase1.md) starts with a FedEx-only dashboard. The first request adds DHL. The [second request](shipments/phase2.md) adds atomic batches and starts from the saved first-phase code.
- [Agent loop](agent-loop/request.md) adds streaming tool events to a turn loop while preserving the synchronous string path and existing model behavior.
- Check counts come from the independent `unittest` suites. Source lines include all nonblank, non-comment lines in the submitted module, including docstrings. Carrier-rule sites count the bodies that independently implement the FedEx merge and DHL snapshot rules. Fewer sites mean fewer places to update the same rule.

## Original paired runs

| Workload | Baseline | PFD |
| --- | --- | --- |
| Add DHL | 7/7 checks, 32 lines | 7/7 checks, 32 lines, identical code |
| Add batches | 12/12 checks, 53 lines, 2 rule sites | 12/12 checks, 52 lines, 2 rule sites |
| Stream tool output | 6/6 checks, 52 lines | 6/6 checks, 50 lines |

Both original streaming submissions failed an additional legacy check. After the caller consumes the first text from a completed string tool, the starter already has the message in context. Both submissions deferred that state change until the caller resumed the generator. A caller that takes one event and stops can lose the message.

## Skill revisions

The first shipment rerun (`pfd-revised`) added an explicit instruction to share a rule across entry points. It still duplicated both rules and scored 12/12 at 52 lines. The next rerun (`pfd-verified`) required tracing both paths and locating the shared implementation before finishing. It scored 12/12 at 44 lines with one rule site, **9 fewer lines than baseline**. It changed the live mapping during iteration, so a new visibility check failed when the iterator inspected a partly applied batch. Both original shipment submissions passed that check.

An intermediate streaming rerun (`pfd-revised`) asked the agent to check what callers can observe at each yield. It scored 4/6 at 48 lines and failed the legacy check because it stopped yielding string tool results entirely. Code size only counts as an improvement when the applicable behavior checks pass.

The final revision asks an agent to capture and rerun a public-entry-point example and inspect state at suspension as well as completion. It also tells the agent to keep staged atomic work out of the live state until success.

| Final rerun | Result | What the code did |
| --- | --- | --- |
| Shipment `pfd-isolated` | 12/12 original and 1/1 visibility, 42 lines, 1 rule site | Shared the write rule across both entry points and staged updates without changing live state. The shared operation is a private static method, which is weaker adherence to PFD's placement guidance. |
| Tool loop `pfd-characterized` | 6/6 original and 0/1 legacy, 49 lines | Restored string yields but still exposed tool text before storing the completed message. The agent reported that it skipped tests. |

The shipment gain came from sharing the carrier logic while separating staging from publication. The tool-loop result shows why the benchmark checks the caller at the first yield. Exhausting the iterator in a test hides the original regression.

## Reproduce

Run from the repository root with Python 3.10 or later.

```sh
python -B benchmarks/run.py
```

The runner replays the recorded submissions and displays expected failures as well as passes. Run an individual `verify.py` to inspect a result in detail or test another implementation.

```sh
python -B benchmarks/shipments/verify.py benchmarks/shipments/results/phase2/baseline 2
python -B benchmarks/shipments/verify.py benchmarks/shipments/results/phase2/pfd-verified 2 --visibility
python -B benchmarks/agent-loop/verify.py benchmarks/agent-loop/results/pfd --legacy
```

To repeat code generation, copy each starter into a fresh directory, give the model the corresponding request, and add the skill only in the PFD condition. For shipment phase 2, start both arms from the identical phase-1 results. Keep the checks outside the agent's working directory and report failed attempts alongside successes.

One run per original condition on two small workloads cannot estimate average effect or generalize across models. The revisions were tuned on these workloads, so the reruns measure whether they address known failures. A new workload and replicated generations would test whether the improvements transfer.
