# Primitive-First Design (PFD)

> Correct code is usually minimal.

PFD is a design philosophy for finding the few boundaries a system needs. Write the caller's workflow in plain English, then give each domain responsibility a contract that lets the real code follow that workflow. The aim is code that people and coding agents can understand and extend with less glue.

## The Idea

Every system has a few core boundaries — **primitives** — that define what the system fundamentally does. An agent framework needs context, an LLM interface, and a toolbox. A car needs an engine, body, chassis, cabin, and a control bus. That's it.

If you get these primitives right, everything else falls into place naturally. The code reads like plain English, scales without rewrites, and stays small. If you get them wrong, you spend the rest of the project writing wrappers, adapters, managers, and utilities to compensate.

PFD forces you to discover these primitives upfront — and hold the line.

## How It Works

Every component in a system falls into one of four roles:

- **Core Primitive** — The irreducible boundary. The interface contract. This is the thing itself.
- **Policy** — An injected opinion inside the primitive. Strategy, algorithm, threshold — anything that can vary.
- **Layer** — A decorator on the outside. Logging, caching, telemetry — anything that observes or extends without changing the core.
- **DTO** — Pure data. No behavior. Just carries state between boundaries.

A policy is a primitive on the inside. A layer is the same primitive on the outside. DTOs are the passive glue. That's the entire model.

## The Rules That Matter

- **Every boundary is an interface.** No backdoor concrete access. The contract is the only truth.
- **Interfaces stay small.** At four or five methods, check whether the contract combines different responsibilities.
- **Implementations read like English.** If a method body isn't plain sequential logic, something wasn't extracted.
- **Inspect private methods.** Look for a domain rule that belongs in a policy, a shared transform, or a different boundary.
- **Inspect larger files.** Around 150 lines, check whether there are multiple responsibilities before splitting a cohesive file.
- **All opinions are injected.** Even simple numbers that can change. Hardcoded decisions become invisible constraints.
- **DTOs have zero behavior.** If a data class needs methods, responsibilities are misplaced.
- **No meta-names.** `Manager`, `Service`, `Helper`, `Utils`, `Common` — all banned. Name things after what they actually are.
- **No untyped escape hatches.** `Any`, `object`, `dynamic` — if you need these, your domain types aren't modeled.
- **Folders mirror architecture.** Group related files under their domain boundary. A small boundary can fit in one well-named file.

## The End Result

When one boundary owns a rule, changes to that rule can stay in one place. Measure whether a refactor kept the existing behavior, removed duplicate implementation, and simplified the normal caller. Line count can help describe that change.

## Benchmark

### Real code and an unseen follow-up

We used the 376-line Drain parser from LogPAI's Logparser and checked it against 2,284 lines of upstream log data. Two GPT‑6 Luna runs per condition first separated in-memory parsing from CSV file I/O. Fresh sessions then added joint clustering across named sources with different log formats. Each follow-up started from that run's own saved architecture. [Pinned upstream code](https://github.com/logpai/logparser/tree/d9d4180784cde9afef990eeeb458591011933f9b/logparser/Drain)

| Run | Architecture changes | Follow-up changes | Final checks |
| --- | ---: | ---: | ---: |
| Baseline 1 | +83 / −53 | +45 / −3 | 6/6 |
| Baseline 2 | +92 / −55 | +71 / −16 | 6/6 |
| PFD 1 | +82 / −63 | +54 / −9 | 6/6 |
| PFD 2 | +73 / −20 | +32 / −0 | 6/6 |

The PFD runs had **47.5 lines of median follow-up churn versus 67.5 for baseline**, counting additions and deletions together. The result varied by run. PFD 1 rewrote more than Baseline 1. PFD 2 added the feature without deleting or replacing any existing lines by reusing its clustering and result paths. It still duplicated some input-decoding logic.

The table shows the submissions after corrections. On the first feature attempt, both baseline runs passed and one of two PFD runs passed. This is evidence from one real component and one feature, with two runs per condition. The protocol, patches, first attempts, and commands are available to replay. [Drain architecture benchmark](benchmarks/drain/README.md)

### Smaller holdout

We evaluated a frozen PFD skill on two new Python maintenance tickets with GPT‑6 Luna. The same model tackled the same starter code three times per condition. The requests and checks were fixed before generation.

| Metric across completed runs | Baseline | With PFD |
| --- | ---: | ---: |
| Tickets passing every check | 6/6 | 6/6 |
| Behavior checks passed | 24/24 | 24/24 |
| Median source lines across both tickets | 56 | 60 |

These tickets showed a tie on correctness and no code-size advantage for PFD. One baseline run needed a tool-access retry. The full report includes first-attempt scores, rule duplication counts, and every submission. [Holdout protocol and results](benchmarks/holdout/README.md)

The earlier development benchmark showed a specific improvement after tuning the skill. A shipment batch implementation passed all 13 checks in 42 lines versus 53 for baseline and kept each carrier rule in one place. That case informed the skill before the holdout. [Development benchmark](benchmarks/README.md)

Replay the smaller benchmarks with `python -B benchmarks/run.py`.

## For AI Agents

PFD ships as one agent skill. The entry point includes the working instructions and links to the design examples, audit checklist, and optional scanner. [Read the skill](skills/pfd/SKILL.md)

Install into your Antigravity environment by running:

```bash
python scripts/sync-pfd.py install
```

## Case Studies

- **[AgentCore](https://github.com/MrRazor22/AgentCore)** — Where PFD was discovered. An experimental agent framework built end-to-end with 3 core primitives.
- **[NanoLLM](https://github.com/MrRazor22/NanoLLM)** — PFD applied to high-performance model inference.

---

*PFD applies to everything — backend, UI, specifications, creative work. Anywhere there are boundaries, there are primitives, policies, layers, and data.*
