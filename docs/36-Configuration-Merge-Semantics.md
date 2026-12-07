# Configuration Merge Semantics

Fragments are loaded in deterministic alphabetical order. Mappings merge recursively where the loader defines mapping merge behavior; later scalar values replace earlier values. Lists should be treated as complete list values unless the documented loader/model specifically provides keyed expansion behavior.

This deterministic model is why numeric prefixes are recommended. Avoid two fragments that both “half-own” the same security object unless the merge result is obvious. Run `forge validate` after refactors and inspect the resulting routes/OpenAPI rather than assuming a merge did what you intended.

Unknown fields are rejected after merge. Editor schemas help at file-edit time, but only the runtime loader sees the complete merged configuration.

Configuration input is bounded to 2 MiB per file, 16 MiB per project (manifest plus all fragments), 256 fragments, and 64 nested JSON containers. File counts and aggregate bytes are checked before parsing or merging. A string-aware depth scan runs before the recursive JSON decoder; malformed JSON diagnostics report location without echoing raw values. Resilient startup isolates a rejected project.
