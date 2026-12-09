# PFD design principles

- [Finding a primitive](#finding-a-primitive)
- [Policies and layers](#policies-and-layers)
- [Data, naming, and placement](#data-naming-and-placement)
- [Symmetry and orchestration](#symmetry-and-orchestration)
- [Code economy](#code-economy)

## Finding a primitive

PFD treats code economy as a consequence of well-chosen boundaries. A primitive is irreducible relative to what its callers need. Its implementation can still be composed of smaller primitives. A car's control, engine, body, chassis, and cabin can each have a complete responsibility from the car's perspective, while an engine can delegate fuel delivery and timing.

Start from the actions callers need and the data that moves between them. Converting the class inventory to interfaces preserves the old design. A good contract remains usable as implementations vary because it expresses domain invariants that each implementation can honor. Prefer action methods when the operation may need interception or asynchronous work. A synchronous property can represent an inherently synchronous value.

In AgentCore, `Context`, `LLM`, and `Toolbox` are core capabilities. Memory and retrieval can contribute to context without creating separate coordination duties for the agent. A streaming context write can accept an entire message or a sequence of typed deltas through the same operation. Clearing persisted history belongs to session storage, and token usage can travel in a message event, avoiding unrelated mutations on the context contract.

### Work through one contract decision

Suppose the UI displays text as it arrives, tools currently return a complete result, and context stores messages. Start with the caller's intended workflow: ask the model, feed its events to context, run requested tools, and feed their events back to context.

| Candidate design | Question to test it | Decision |
| --- | --- | --- |
| Return only displayable content from a context write | Who owns the decision about what a user sees? | Return the typed message events context actually handles. Let the UI select displayable content. |
| Give tools a separate result path | Can an immediate result and progress from a long-running tool follow the same route? | A tool can emit one complete event today or several events as work progresses. Both flow into context. |
| Assemble deltas in the agent loop | Which component must turn partial input into usable context? | Let context own ingestion. The loop can pass events directly and a message record can remain passive. |
| Add a method for a possible future context source | Does any current caller need a new operation? | Try feeding that source through the existing input contract. Add an operation only when a real new responsibility appears. |

The deliberate choice was to keep the agent loop as readable as its plain-English description. The symmetry between tools and model output emerged while testing that choice against actual events. Use the same questions in other domains and let the answers determine the shape.

## Policies and layers

| Design question | Placement |
| --- | --- |
| What operation does the caller depend on? | The primitive contract |
| Which replaceable decision is needed to perform that operation? | An injected policy |
| Which independent behavior can surround the operation? | A layer implementing the same contract |
| What values cross a boundary? | Typed domain records or native values |

Context compaction is a policy when a full window would otherwise prevent context from accepting more data. Sliding-window and summarization implementations can satisfy its contract. Snapshots can be a layer when context can keep working without them. A layer can observe, intercept, or transform input and output while preserving the contract. If several layers need the same internal decision, locate that decision in the primitive or an injected collaborator.

Wire policies at construction. Let the owning primitive instantiate its internal defaults and accept alternatives through the policy contract. Put changeable thresholds and limits on the strategy that owns them. Supply defaults for configuration when there is a useful standard behavior. Keep required runtime resources explicit. Represent a domain requirement for dynamic strategy selection in a policy of its own.

Sub-primitive describes a relationship. A policy may need its own policy in turn. Once that creates an independent boundary with its own composition, place it in a sibling directory and inject it into its consumer. Simple policies under one owner stay independent.

## Data, naming, and placement

Keep records passive and concrete by default. Pure local formatting and conversion can live on the record or next to it. Use a typed union or shared data-only interface when a polymorphic stream needs a common event type, or when several records expose the same domain capability such as a binary payload. Model structured collections with named records. Keep distinct domain entities explicit and group fields that describe the same entity.

The directory tree should reveal the boundaries and their ownership. At the project root, keep the entry point or composition root visible. At a primitive root, keep the public boundary and its primary implementation easy to find. For a small policy, one file can hold its contract, implementation, and one or two small records. With several strategies, keep the contract and tightly coupled records together and place implementations alongside them. Group larger sets of records in a file named for their shared domain concept. Prefer domain names for policy and layer groups, with `policies/` or `layers/` as fallbacks.

```text
agent/
  AgentLoop
  context/
    SlidingContext       # Context contract and default implementation
    MessageEvent         # Shared event shape and variants
    Compaction           # Small policy contract and implementation
    SnapshotLayer
  llm/
    StreamingModel
  toolbox/
    RegisteredTools
```

If compaction grows into an independent boundary with its own strategies or layers, move it into a `compaction/` directory beside `context/`. The caller still depends on the `Context` contract. Prefer full names from the domain and use the language's naming and visibility conventions for files, namespaces, and exports.

## Symmetry and orchestration

Seek symmetry to discover shared semantics. AgentCore's LLM and tools both produce events that feed context. Supporting streaming for tools exposed progress and notifications as the same kind of flow the caller already consumes. Context can assemble incoming deltas itself, leaving the top-level loop to connect the LLM and toolbox to context directly. Preserve genuine differences where peer operations have different semantics.

Inspect every private method before extracting it. A trivial step can stay inline. A pure conversion can live beside its data. A replaceable algorithm can become an injected policy. A step owned by a different boundary belongs there. Keep rare caller conveniences beside the contract they extend and preserve the visibility of implementation internals. Use explicit failure paths and put meaningful telemetry at the point where the component has resolved the state and is performing the action. One useful event per method is usually enough outside exceptional paths. Keep passive data and pure transformations silent.

The model can also apply to UI composition. A form owns the interaction, the submitted fields form a record, validation rules are policies, and a modal or page host can wrap the form independently. The same analogy can help organize a specification around its core claim, decision rules, and examples.

## Code economy

PFD favors fewer responsibilities, paths, and types to hold in mind. Counts help locate crowded files and contracts. The author's rough scale for a modest system was about 1,000–1,500 lines for its runnable core and around 5,000 end to end. These figures describe two different scopes. Use them as illustrations only. Evaluate real code against its domain, supported behavior, and integration needs. Preserve meaningful names, separate cohesive responsibilities, and retain the code needed for validation, error handling, and compatibility.

Prefer standard solutions for commodity work. Compare an existing project utility, the standard library, and a well-maintained package by their fit and total ownership cost. Count configuration, compatibility, conversions, and adapter code alongside the implementation removed. Keep the domain contract independent of the selected package so callers can stay stable.
