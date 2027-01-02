# Editor goal · preserve edits across local and remote failures

The first acceptance test is simple. Open a local project without a
server, edit a document, then change it on disk from another process.
Saving must preserve the external revision and give the author a way to
keep the unsaved buffer. Use the IDs in the [Editor roadmap](ROADMAP.md)
to record what passed and what still needs a platform run.

| Order | Roadmap IDs | Expected result |
| --- | --- | --- |
| 1 | 1.2–1.3, 2.1, 2.7 (#141), 2.9 (#143) | Verify ordinary saves, stale revisions, cancel, save-copy and confirmed reload. A link or replaced parent must never redirect a write outside the selected project. |
| 2 | 2.8, 3.7–3.8, 4.3 | Test an oversized file, malformed UTF-8 and duplicate JSON keys. On rejection compare both the original digest and working text. |
| 3 | 4.5, 4.7 (#146), 12.7 (#169) | Test session expiry with dirty text and a late network reply. Before adding crash recovery, define how the journal identifies a workspace, avoids credentials and handles a newer disk revision. |
| 4 | 27.1–27.6, 28.8 (#191) | Record each native build, the pinned server contract and clean install and upgrade results separately. Preserve the user's projects through upgrade and removal. |

## Next checks

For 4.3 and 2.9, use the native save-copy dialog on each platform. Change
the selected parent after opening the dialog. Verify that cancelling or
rejecting a destination leaves the file and draft untouched. Include
`reviewLocalMerge`, `reviewRemoteOverlap` and the two-session
`liveServerContract` test after changing revision handling.

For 22.2 and 22.7, repeat `nativePluginRecovery` and `nativePluginConsent`.
Test a plugin that registers a UI contribution before failing. Confirm
that shutdown removes callbacks before unloading code. Check a failed
unload and the restart instructions without touching a real user profile.

## Reproduce and record

With the [Qt build prerequisites](QT-CREATOR-BUILD-GUIDE.md) installed,
run `cmake --preset dev`, `cmake --build --preset dev` and
`ctest --preset dev`. Start with `localSaveChecksRevision`,
`localConflictReload`, `invalidLocalInputPreservesDocument` and
`expiredSessionPreservesEdits` in [the UI suite](editor/tests/tst_editor_ui.cpp).

Record the commit, OS, Qt version, fixture and observed file and buffer
state in [the architecture](ARCHITECTURE.md). Identify offscreen runs
explicitly. Repeat platform-specific file and installer checks on native
workers. Follow [the branch instructions](AGENTS.md) to refresh the
roadmap links and source manifest.
