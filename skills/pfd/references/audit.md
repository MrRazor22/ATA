# PFD audit and refinement

## Review workflow

1. For a refactor, capture the baseline behavior and compare line counts over the same source scope. Review changed files and their normal callers.
2. Optionally run the scanner from the skill root with `python scripts/scan.py <project-path> [previous-line-count]`. It needs Python 3.10+ and uses the standard library. It scans C#, Python, Rust, TypeScript/TSX, Go, Java, Kotlin, C/C++ headers and C++ source (`.h`, `.hpp`, `.cpp`), Swift, and Dart files by extension. Pattern coverage varies by language. A hit can be a false positive and a clean scan can miss violations.
3. Review the checklist against the source. For confirmed findings, give the file, line when available, rule number, and the boundary or responsibility at fault. Review manually when the scanner or a suitable runtime is unavailable.
4. For implementation or refinement tasks, fix the owning responsibility, then rerun the relevant checks. Repeat while a confirmed in-scope issue remains actionable. In a review-only task, report findings without editing.
5. Report the checked behavior and test results, the before/after size when measured, and any remaining trade-offs or verification gaps.

## Checklist

## CONTRACT PURITY
1. Every component with behavior has an explicit interface contract — zero un-interfaced workers, zero intermediate classes.
2. Question interfaces beyond four or five operations. Check for mixed responsibilities and convenience methods.
3. Every method signature takes and returns pure passive DTOs or native primitives only — zero framework, runtime, hardware, or third-party types crossing the boundary.
4. Zero `Any`, `object`, `dynamic`, untyped containers, or generic property bags (`dict[str, Any]`) in any contract or DTO.
5. Zero convenience overloads, parallel variants (`Do()`/`DoBatch()`), or bloat helpers (`IsAvailable()`, `ShouldProcess()`, `GetBatch()`) in contracts — one sovereign signature per operation.
6. Zero callbacks, delegates, or hooks in core primitive contracts — permitted only at higher application layers (UI, event dispatchers, plugin loaders).
7. Zero exposed properties in interfaces — action methods are the rule. Only exception: a simple synchronous getter that genuinely avoids two methods.
8. Interface is pure decoupling — zero coupling, zero framework opinions, zero implementation machinery leaked into the contract.
9. Every injected collaborator defined by an explicit interface contract — zero concrete backdoor classes anywhere.
10. Sub-primitives and policies are constructor-injected dependencies, NEVER passed as method parameters across contract boundaries.

## IMPLEMENTATION DISCIPLINE
11. Inspect files around 150 lines for multiple responsibilities. Keep cohesive code together.
12. Exact 1:1 correspondence between interface contract and concrete implementation — each public method maps directly to one contract method.
13. Inspect private methods for misplaced behavior. Inline trivial steps used once, colocate shared pure transforms, and move varying decisions to their owning policy. Check that single-item and batch paths use one implementation of any shared domain rule.
14. Methods read as direct domain operations. Where telemetry is useful, log once at the point of meaningful context and execution. Reserve additional logs for exceptional paths.
15. Inject variable decisions as policies and put changeable thresholds on the strategy that owns them.
16. Supply sensible defaults for policies and tuning values. Make required runtime resources explicit.
17. Only the owning primitive imports and instantiates its internal default policies (self-wiring) — callers outside the boundary NEVER import or pass internal defaults.
18. Compose policies at construction. If runtime strategy selection is a domain requirement, give it an explicit owner.
19. Zero `ref`, `out`, or language quirks as lazy patchwork to avoid modeling the actual smell.
20. Keep rare extension methods and caller conveniences beside the contract or record they extend. Avoid centralized collections of unrelated utilities.

## POLICY & LAYER ARCHITECTURE
21. A core primitive is functionally sound alone — if an external layer is required for its primary responsibility, the primitive is incomplete.
22. Policies within `policies/` are strictly independent flat siblings — one policy NEVER consumes another beside it.
23. If a policy consumes another policy, the core primitive design is wrong or the policy has become its own primitive and must be promoted to its own directory.
24. Apply the same contract, data, directness, and file cohesion rules recursively to policies.
25. Zero nested containers (collections of collections, nested dicts/maps, lists of tuples, deep generic wrapper chains) across contracts or DTOs — model as explicit typed domain DTOs.
26. Zero substrate or runtime type leakage (framework handles, tensors, cursors, HTTP contexts, vendor SDK types) across any primitive boundary — encapsulate behind pure DTO boundaries.
27. Zero silent fallbacks, hidden degraded modes, or swallowed errors — fail fast. Fallback resilience is an explicit outer composable layer ($\lambda: P \to P$), never sneaky backdoor logic.
28. Factory patterns and switch-case dispatch must be explicitly justified — they almost always signal un-extracted primitive boundaries or lazy polymorphic modeling.

## DTO DISCIPLINE
29. Pure data classes have zero business behavior — if behavior is needed, responsibilities are misplaced or a sub-primitive is missing.
30. DTOs are concrete types by default — interface contracts only for polymorphic data streams (domain event/union hierarchies) or cross-cutting data capabilities.
31. Keep pure local formatting and conversion on the record or beside it.
32. DTO file names represent all items by shared concept or common suffix — zero meta cop-outs (`dto`, `dtos`, `models`, `types`, `contract`, `schema`).

## NAMING & FOLDER STRUCTURE
33. 1:1 folder/namespace topology — disk layout directly mirrors the architectural boundary tree, zero orphan files.
34. Compare the directory tree with the domain boundaries. A small boundary can occupy one file. Group related files where their common owner becomes clear.
35. Directory names holistically represent everything inside as collective capability — never duplicate an inner class name.
36. Zero meta-naming anywhere: `Manager`, `Service`, `Helper`, `Utils`, `Common`, `DTO`, `Contract`, `Components` are banned in all namespaces, directories, and files.
37. All names use strict domain nouns — zero procedural verbs, zero gerunds.
38. Files named after the primary concrete class; interface-only files take the contract's name — zero meta-labels (`contract`, `interface`, `impl`, `base`).
39. Domain-named folders OVER `policies/`/`layers/` when a clear domain noun exists — meta folder names are fallback only, never default.

## DESIGN INTEGRITY
40. Interface design is broad enough for foreseeable future scaling — not narrowly restricted to just the current situation. Future requirements must fit naturally without changing the contract.
41. Highest-level orchestration reads like pseudo-code or plain English — zero intermediate glue, mediators, transient state holders, or coordinator shims between sovereign primitives.
42. Seek symmetry across peer primitives — artificial asymmetry signals unexamined assumptions or overfitted boundaries.
43. Symmetrical domain naming across all peer contracts — zero procedural verbs or action cop-outs (`tooling`, `tool_executor`).
44. Distinct sovereign entities stay as explicit parameters — zero artificial wrapper DTOs or middleman parameter bags. Fragmented attributes of the same entity collapse into a single cohesive DTO with defaults.
45. Zero `partial class`, subclassing, or artificial file splitting to circumvent the ~150-line limit — cohesive units stay together; exceeding signals un-extracted policies or god-object logic.
46. When a policy grows complex enough to warrant its own sub-policies or strategies, it has become a primitive — promote it to its own sibling directory. Never leave it buried in the consumer's folder.

## CODE ECONOMY (THE END RESULT)
47. Compare source lines over the same scope. Explain growth needed for behavior, correctness, compatibility, or clarity. Check whether a standard or established dependency would reduce total implementation and integration code.
48. Fix bugs where the violated invariant belongs. Keep validation and error handling at the boundary that owns them.
49. Zero speculative code, zero unsolicited additions, zero defensive boilerplate — do exactly what is needed, nothing more.
50. Verify retained behavior through its existing entry points. For streaming or batch operations, check when state becomes visible as well as the final outcome. Name any behavior you could not verify.
