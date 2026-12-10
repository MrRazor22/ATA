# Separate Drain's clustering from file I/O

Implement this in the supplied copy of LogPAI Drain. The existing `LogParser.parse(logName)` reads a log file, clusters messages, and writes structured and templates CSVs. Keep that API, its return value, output filenames, column order, row order, values, and the post-parse `logName` and `df_log` attributes. Keep clustering rules, parameter extraction, event IDs, and configuration behavior.

Add `LogParser.parse_lines(lines)` for an iterable of strings, including a one-shot generator. It returns `(records, templates)` as two lists of dictionaries using the same columns and ordering as the CSVs. `LineId` is an integer counting accepted lines from one within that call, `Occurrences` is an integer, and `ParameterList` contains a list when enabled. Keep empty results as empty lists. Skip unmatched lines the same way the file path does. Each call starts a fresh cluster tree. It must neither write files nor change `logName` or `df_log`.

Both entry points must use the same clustering implementation. Keep the existing dependencies. You may add runtime modules alongside `Drain.py`. Work only in the supplied project and avoid unrelated changes.
