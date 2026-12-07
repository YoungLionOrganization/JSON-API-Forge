# Configuration Merge Semantics

Fragments are loaded in deterministic alphabetical order. Mappings merge recursively where the loader defines mapping merge behavior; later scalar values replace earlier values. Lists should be treated as complete list values unless the documented loader/model specifically provides keyed expansion behavior.

This deterministic model is why numeric prefixes are recommended. Avoid two fragments that both “half-own” the same security object unless the merge result is obvious. Run `forge validate` after refactors and inspect the resulting routes/OpenAPI rather than assuming a merge did what you intended.

Unknown fields are rejected after merge. Editor schemas help at file-edit time, but only the runtime loader sees the complete merged configuration.

For portable project trees, directory names and JSON fragment names must not collide under Unicode case folding. Project manifests must use `app.json` or `manifest.json`, the fragment directory must be named `config`, and fragment extensions must be lowercase `.json`. Mixed-case fragment stems remain supported when unique. Strict validation rejects conflicts; resilient startup quarantines all conflicting project directories and any project with ambiguous fragments, leaving independent apps available.
