# JSON-API-Forge · roadmap

## Proposed delivery order

Use the linked checks to identify gaps first. If the current implementation already passes, record the evidence and skip the change. These proposals carry no release commitment.

1. Lock prefix resolution and invalid-config diagnostics with multi-project fixtures. [Checks 1.1 and 1.2](ARCHITECTURE.md#L15-L27)
2. Close startup rollback gaps across SQL and Mongo services. [Checks 2.1 and 2.2](ARCHITECTURE.md#L29-L41)
3. Document retry guarantees per operation, including the limits for external effects. [Checks 3.1 and 3.2](ARCHITECTURE.md#L43-L55)

## Verification plan

Baseline `3ce2b29cc4`. Read the [architecture preamble](ARCHITECTURE.md#system-boundary) and [agent rules](AGENTS.md). These proposed checks track evidence separately from feature delivery. Existing release plans and policies retain their priority.

Start with 1.1. Use its baseline for downstream comparisons. Within each group establish the normal case before the edge case. Record revision, environment, path, input and observed result beside each completed leaf. Keep partial work open and add child IDs without renumbering. Recheck parents after every change.

- [ ] 1.0 Configuration and routing — [contract](ARCHITECTURE.md#L15-L19)
  - [ ] 1.1 Resolve two overlapping prefixes to the longest matching project. [Evidence criteria](ARCHITECTURE.md#L21-L23)
  - [ ] 1.2 Reject malformed configuration before any route becomes available. [Evidence criteria](ARCHITECTURE.md#L25-L27)

- [ ] 2.0 Runtime ownership — [contract](ARCHITECTURE.md#L29-L33)
  - [ ] 2.1 Start and close a synthetic project and account for every allocated service. [Evidence criteria](ARCHITECTURE.md#L35-L37)
  - [ ] 2.2 Fail the second service initialization and verify the first resource closes. [Evidence criteria](ARCHITECTURE.md#L39-L41)

- [ ] 3.0 Write consistency — [contract](ARCHITECTURE.md#L43-L47)
  - [ ] 3.1 Repeat a protected operation with one key and observe one committed effect. [Evidence criteria](ARCHITECTURE.md#L49-L51)
  - [ ] 3.2 Force rollback before commit and verify retry cannot see a false success. [Evidence criteria](ARCHITECTURE.md#L53-L55)
