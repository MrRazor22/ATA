---
name: pfd
description: >-
  Apply Primitive-First Design (PFD) when designing software boundaries, implementing features,
  refactoring, or reviewing architecture for excess code, coupling, and misplaced responsibilities.
---

# Primitive-First Design

## 1. Primitives

- A **primitive** is the smallest meaningful operational boundary that owns a complete domain responsibility. Its **contract** states what callers can ask it to do and what they get back. Its implementation owns how the work happens.
- Write the main caller's workflow in plain English. Name the few capabilities needed to run it end to end. Sketch the call sequence using only their contracts. If the caller must assemble, translate, or stage another primitive's data, revisit who owns that work. Split a boundary when it has independent responsibilities, and combine operations that belong to one lifecycle.
- Use the language's native interface, protocol, trait, or equivalent contract. Call through the contract. For each operation, identify today's caller. For each parameter and result, ask which promise every valid implementation must keep. Try one plausible variation. Remove restrictions specific to today's implementation and omit features that only the hypothetical caller needs. Question a contract that grows beyond four or five operations or accumulates convenience overloads.
- Exchange typed domain data and native values. Group fields that describe one concept into a passive record (DTO). Translate vendor inputs at the integration boundary. Name variants for what happened in the domain and share a variant when providers report the same fact. Keep business behavior, framework handles, callbacks, untyped bags, and policy dependencies out of core method signatures.
- For a worked example of choosing and testing a contract, read [design principles](references/design.md).

## 2. Sub-primitives and layers

- A **policy** is a primitive in its own right and a **sub-primitive** relative to its consumer. It owns a replaceable decision or strategy inside the consumer. Compose it through a small contract at construction and let the owner supply sensible defaults where possible. Keep external requirements explicit.
- Apply the same decomposition recursively. A policy can consume sub-primitives of its own. Keep simple sibling policies independent. Give a policy with its own collaborators, strategies, or layers a domain boundary of its own and compose it through its contract.
- A **layer** wraps a primitive and implements the same contract. Use layers for independent behavior around its inputs or outputs, such as caching, tracing, or an explicit retry strategy. The wrapped primitive must fulfill its core responsibility by itself. If the behavior is required to fulfill that responsibility, put it inside the primitive or inject a policy.

## 3. Structure, naming, and code quality

- Make folders and namespaces follow the boundary tree. Sketch the ownership tree and compare it with the layout. A named file can express a small boundary. Give related files a domain-named directory when grouping them makes ownership clearer. Keep the contract, primary implementation, and small associated records together when readable. Place supporting policies, layers, and substantial records beside the boundary they serve. Keep simple components flat.
- Use concrete domain nouns for types, files, and directories. Name implementation files after their primary implementation and contract-only files after the contract. Use the `Layer` suffix for decorators. Avoid generic buckets such as `Manager`, `Helper`, `Utils`, and `Common`.
- Keep contract methods and their implementations in direct correspondence. Write each method as a readable sequence of domain operations. Keep primitive implementations free of private methods. Inline trivial steps, extract a policy when a decision varies, and colocate pure transformations with the domain data or operation they serve. Keep implementation details encapsulated.
- Seek natural symmetry in peer contracts, names, and data flows. Align genuinely shared semantics and preserve meaningful differences. Keep orchestration direct and remove pass-through wrappers, adapter chains, and staging state that the owning primitive can absorb.
- Keep source files cohesive. Around 150 lines, inspect the responsibilities before splitting. Make failures explicit, keep effects visible, and put diagnostics where the operation has meaningful context.

## 4. Reduce code and verify behavior

- Reuse the project's existing code and standard library. For commodity capabilities, prefer an established, maintained third-party dependency when it fits the stack and removes more implementation and glue than it introduces. Keep vendor types behind the boundary.
- Remove duplication, dead paths, speculative abstractions, and boilerplate. Fix bugs at the boundary that owns the failing invariant. Before moving behavior, identify what callers can observe today, including dropped inputs and errors. Preserve that behavior unless the task requests a change. Keep adjacent features outside the change.
- Review the changed flow from its normal entry point. Run relevant checks, compare the before and after paths, and simplify any confirmed smell. Use line counts as a signal for refactors and explain any necessary growth.
- For a formal review or compression pass, use the [audit checklist](references/audit.md). If Python 3.10+ is available, run the optional [scanner](scripts/scan.py) from the skill directory with `python scripts/scan.py <project-path> [previous-line-count]`. Confirm findings in the source and complete the semantic review manually.
