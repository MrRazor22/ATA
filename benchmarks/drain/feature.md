# Cluster several named log sources together

Implement this in the supplied Drain project after its earlier I/O separation. Keep `parse(logName)` and `parse_lines(lines)` working as before.

Add `LogParser.parse_sources(sources)`. It accepts an iterable of triples `(source_name, log_format, lines)`. Each name is unique within the call or raise `ValueError`. Each source has its own Drain log format containing `Content`. Both the source iterable and each line iterable may be one-shot. Parse formats independently and cluster accepted records jointly in source order, so a template can generalize as later sources are read. Apply the existing parser options.

Return `(records, templates)` in the same shape as `parse_lines`. Keep global, contiguous accepted `LineId` values. Add `Source` and `SourceLine` to each record, where `SourceLine` is the one-based physical line number within the source and includes skipped lines. A record keeps only the format fields of its own source, plus its common output fields and provenance. Templates have global occurrences and first appearance order. Keep `ParameterList` behavior. Empty input returns two empty lists. The call writes no files and preserves `logName` and `df_log`, including on error.

Keep a single clustering implementation. You may add runtime modules alongside `Drain.py`. Work only in the supplied project and avoid unrelated changes.
