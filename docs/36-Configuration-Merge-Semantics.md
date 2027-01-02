# Configuration Merge Semantics

Fragments are loaded in deterministic alphabetical order. Mappings merge recursively where the loader defines mapping merge behavior; later scalar values replace earlier values. Lists should be treated as complete list values unless the documented loader/model specifically provides keyed expansion behavior.

This deterministic model is why numeric prefixes are recommended. Avoid two fragments that both “half-own” the same security object unless the merge result is obvious. Run `forge validate` after refactors and inspect the resulting routes/OpenAPI rather than assuming a merge did what you intended.

Unknown fields are rejected after merge. Editor schemas help at file-edit time, but only the runtime loader sees the complete merged configuration.

After merging, Forge checks each SQL and MongoDB resource’s `create_schema` and `update_schema`, operation and custom endpoint `input_schema`, and webhook `payload_schema` against the JSON Schema Draft 2020-12 metaschema. The existing size, depth and linear regular expression checks run first. Strict validation reports the configuration field and failing schema path. For example, `operations.0.input_schema` with a failure at `properties.count.type` identifies the first operation and the nested keyword. This structural check does not resolve external references or enforce optional format annotations.

An invalid schema prevents that project from starting. During a development reload, Forge keeps the previous valid routes for the affected project while applying independent valid changes. Correct the schema and save again to activate the new routes.

Within each JSON object a member name must occur once, including after decoding Unicode escapes. To override a value, use a later fragment according to the merge rules above. Numeric literals must be finite when decoded. NaN, Infinity and exponents that overflow a double are rejected even if a later fragment would replace the value.

For portable project trees, directory names and JSON fragment names must not collide under Unicode case folding. Project manifests must use `app.json` or `manifest.json`, the fragment directory must be named `config`, and fragment extensions must be lowercase `.json`. Mixed-case fragment stems remain supported when unique. Strict validation rejects conflicts; resilient startup quarantines all conflicting project directories and any project with ambiguous fragments, leaving independent apps available.

Configuration input is bounded to 2 MiB per file, 16 MiB per project (manifest plus all fragments), 256 fragments, and 64 nested JSON containers. File counts and aggregate bytes are checked before parsing or merging. A string-aware depth scan runs before the recursive JSON decoder; malformed JSON diagnostics report location without echoing raw values. Resilient startup isolates a rejected project.
