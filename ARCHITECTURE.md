# JSON API Forge — Native Editor architecture

Audit revision: `69f753159cfa795146af89781fc26f641aa31081` (2026-12-14 Asia/Baku). [Editor build #34](https://github.com/YoungLionOrganization/JSON-API-Forge/actions/runs/43541792402) and [CodeQL #34](https://github.com/YoungLionOrganization/JSON-API-Forge/actions/runs/43541792684) succeeded at this revision. editor-v0.5.2 prerelease published 2026-11-14; no new release authorization.

## Shared preamble

Living engineering contract for `Editor`; [AGENTS.md](AGENTS.md) and [EDITOR.md](EDITOR.md) apply. Read only this preamble, chosen numbered leaf, parent and dependencies from [ROADMAP.md](ROADMAP.md). Editor is independent C++20/Qt 6 Widgets, CMake 3.24+, minimum Qt 6.4. It owns desktop UI, local authoring, native plugins, installers and client-side control-plane integration, never server runtime or Python SDK implementation.

### System boundary

- MainWindow composes CodeEditor/VisualDesigner/NodeGraphEditor/GraphModel and local DocumentCodec. Local saves are atomic; remote conditional saves use server SHA revisions and server-authoritative schema/policy. No second execution language.
- ApiClient owns bounded network/session work. ConnectionDialog/EditorSettings persist nonsecret choices. TeamWorkspace/ChatView project remote account, scoped roles, database read-only, spaces/messages/notes/files and calls; all authorization on main.
- PluginManager/SafeZipReader validate reviewed native packages, explicit enablement; API v2 in-process not sandboxed. PluginCatalogClient reads Forge metadata only. TemplateManager generates local projects. PythonSdkPanel generates secret-safe snippets and bounded interpreter checks.
- Amber Gold + Graphite Gray, native Widgets, optional WebEngine and browser fallback. Arch/CachyOS hands-on priority, actual Windows/macOS qualification separately. No forced network/SDK/server for local authoring.

```mermaid
flowchart TD
  UI[Native MainWindow] --> DOC[Code / Visual / Graph]
  DOC --> LOCAL[DocumentCodec / local workspace]
  DOC --> API[ApiClient / session / request generations]
  TEAM[TeamWorkspace / ChatView / calls] --> API
  API --> SERVER[main / Editor control plane / schemas]
  TEMPLATE[TemplateManager] --> LOCAL
  PLUGIN[PluginManager / SafeZipReader] --> UI
  CATALOG[Forge catalog metadata] --> PLUGIN
  SDK[PythonSdkPanel] --> INTERPRETER[Optional installed SDK]
```

### Evidence and execution policy

- P0 data integrity, trust, session and release; P1 UX/feature maturity; P2 optional future scope. All 51 Editor issues mapped individually; source review findings may be stale, reproduce first. No new issue/PR action.
- Dependencies: 1–4 before authoring operations; 3/7 before graph compiler 8/9; 10–12 before remote 13–18; 20–22 before catalog 23; 19 templates and 24 optional SDK use pinned contracts; 25/26 throughout; 27/28 before 29. 30/31 security and governance throughout.
- Record exact SHA, source/fixture, environment, expected/actual and remaining gaps. Qt offscreen/fixture, real server contract, real native UI, clean installer, physical WebRTC device and release evidence distinct.
- Preserve source-available SASH 1.1 and actual third-party terms, CLA, material AI assistance disclosure and human review. No source merge, version/tag, release, external upload or production mutation. Update MANIFEST.sha256 for every change.

References: [Editor guide](EDITOR.md), [build guide](QT-CREATOR-BUILD-GUIDE.md), [plugin SDK](editor/plugins/README.md), [release checklist](RELEASE_CHECKLIST.md), [security](SECURITY.md), [governance](GOVERNANCE.md), [AI policy](AI_USAGE_POLICY.md), [canonical server control plane](https://github.com/YoungLionOrganization/JSON-API-Forge/blob/main/docs/42-Editor-Control-Plane.md).


## 1.0 Native application shell and component boundaries

**Priority:** P0. **Ownership / inspect:** editor/src/MainWindow.cpp; editor/src/main.cpp; editor/CMakeLists.txt; EDITOR.md.

**Contract:** Native MainWindow composes one workspace/session and authoring surface; optional components are independent, server policy remains authoritative.

**Dependencies:** None; feeds all native UI groups.

### 1.1 Own desktop session in MainWindow

**Implementation / acceptance:** Compose workspace, documents, ApiClient, graph/visual/code, TeamWorkspace and plugin host; keep business validation/auth on server.

### 1.2 Separate local and remote workspace

**Implementation / acceptance:** Explicit workspace identity and connection mode; no implicit switching or writes to another root/server.

### 1.3 Preserve unsaved document on navigation

**Implementation / acceptance:** Dirty state tied to workspace/project/path/revision; mode switch and non-mutating refresh preserve edits; destructive actions require explicit confirmation.

### 1.4 Define application startup and shutdown

**Implementation / acceptance:** Restore safe nonsecret preferences, initialize core before optional plugin/WebEngine, cancel owned work, preserve recovery state and no orphan child.

### 1.5 Qualify optional Qt modules

**Implementation / acceptance:** Qt 6.4 floor, C++20, WebEngine optional except specific kit requirements; system browser fallback uses same authorized call ticket.

### 1.6 Preserve component ownership

**Implementation / acceptance:** Editor branch contains native editor, SDK panel and installer only; canonical server/SDK checked out separately for tests.

### 1.7 Document native build baseline

**Implementation / acceptance:** CMake 3.24+, C++20, Qt Core/Gui/Widgets/Network, optional WebEngine; actual source configuration, not every platform tested.

### 1.8 Record native build configuration

**Implementation / acceptance:** Keep documentary or historical fact separate from runtime qualification.

**Baseline evidence only:** editor/CMakeLists.txt declares C++20 and Qt 6.4 floor; WebEngine optional.

## 2.0 Local workspace filesystem and project creation

**Priority:** P0. **Ownership / inspect:** editor/src/MainWindow.cpp; editor/src/DocumentCodec.cpp; editor/src/TemplateManager.cpp; editor/tests/tst_editor_core.cpp.

**Contract:** Local authoring operates only on selected canonical workspace/project roots and safe declared document paths; preserve user bytes under conflict or failed creation.

**Dependencies:** 1; feeds 3–9, 19.

### 2.1 Resolve selected workspace root safely

**Implementation / acceptance:** Accept Forge root/app/project as documented; canonical root and project identity; no implicit traversal or scanning arbitrary paths.

### 2.2 Allow only declared document categories

**Implementation / acceptance:** app.json, direct config fragments, graphs and explicitly supported hook files; reject unsafe names, absolute/backslash/path escape and collision.

### 2.3 Stage local saves atomically

**Implementation / acceptance:** QSaveFile with explicit error, stable encoding and revision check; preserve existing bytes on failed save and never overwrite external edit silently.

### 2.4 Detect inaccessible or changed files

**Implementation / acceptance:** Differentiate deleted, moved, unreadable, externally changed and new; offer reload/review/Save As with user choice, no destructive auto repair.

### 2.5 Scope local project actions

**Implementation / acceptance:** Validate directory/slug and reject collisions including case/Unicode normalization; stage complete project before publication.

### 2.6 Qualify cross-platform paths

**Implementation / acceptance:** Windows reparse/junction/reserved names and long paths, macOS normalization, Linux symlinks and permissions; isolated temporary fixtures.

### 2.7 Prevent external local document changes from being overwritten

**Implementation / acceptance:** Add local optimistic revision checking, file-change notification and a conflict dialog with reload/save-copy/merge options.

**Reported issue:** [#141](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/141) — [Editor][P1] Prevent external local document changes from being overwritten. Issue priority [P1]; reproduce against current revision before implementation.

**Reported context / source:**

A local save compares the original revision with the file on disk before atomic replacement. On conflict, the user can cancel, save a separate copy or explicitly discard edits and reload an existing document. Reload uses the normal local path, size and encoding checks after confirmation. A failed read preserves the working buffer and original revision.

Source: https://github.com/YoungLionOrganization/JSON-API-Forge/blob/Editor/editor/src/MainWindow.cpp#L949-L1002

**Required verification:**

- Modify a file externally after opening it; verify save does not silently replace the external edit and unchanged revisions still save.
- Add focused Qt regression tests; verify Windows, Linux and macOS behavior where relevant.
- Preserve backward compatibility or document migration; pass Editor CI with an isolated PR.

**Earlier regression test:** Partial for 2.3, 2.7 and 4.3. Linux x86_64 Qt 6.8.3 offscreen, cb4ff484cac8d34b593f3a5483b8b3cb0a9de4bf plus DocumentCodec and MainWindow. localSaveChecksRevision reproduced an external edit being overwritten. After the change, `ctest --test-dir build --output-on-failure` passed both suites (34 core, 61 UI passed and liveServerContract passed separately against main 9154584). Temporary file tests covered changed, removed, restored and newly occupied paths, preserving dirty edits on conflict. The check is optimistic for non-cooperating writers. Native copy dialog, notifications, merge and other OS lanes remain open.

**Verification evidence:** At `13cd2cd3a7836f6f46ce9ae57cc5ecfc1ded523d` on Debian 13 x86_64, Qt 6.8.2 offscreen, `ctest --test-dir ../scratch/qtbuild --output-on-failure` passed both suites. In `editor/tests/tst_editor_ui.cpp`, localSaveChecksRevision, localFileChangeNotice, localConflictReload and reviewLocalMerge exercised MainWindow and DocumentCodec with temporary files. External replacement and removal raised a notice without changing the buffer. An unchanged revision saved. Cancel preserved edits and disk bytes. Applying the reviewed merge required another save. Notifications are advisory and non-cooperating writers can race replacement. Native file chooser interactions remain manual. [Editor CI](https://github.com/YoungLionOrganization/JSON-API-Forge/actions/runs/53259321067) and [CodeQL](https://github.com/YoungLionOrganization/JSON-API-Forge/actions/runs/53259321155) passed.

### 2.8 Bound local document loading before allocating buffers

**Implementation / acceptance:** Define local byte and parse budgets, inspect size and use bounded reads; retain previous editor content if opening fails.

**Reported issue:** [#142](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/142) — [Editor][P2] Bound local document loading before allocating buffers. Issue priority [P2]; reproduce against current revision before implementation.

**Reported context / source:**

Local document opening uses QFile::readAll without an explicit size gate; remote policy limits do not protect local opening.

Source: https://github.com/YoungLionOrganization/JSON-API-Forge/blob/Editor/editor/src/MainWindow.cpp#L849-L875

**Required verification:**

- Open oversized and concurrently growing files in a temporary workspace; verify bounded memory and responsive UI.
- Add focused Qt regression tests; verify Windows, Linux and macOS behavior where relevant.
- Preserve backward compatibility or document migration; pass Editor CI with an isolated PR.

Static-review finding: reproduce and validate before changing behavior. Priority is engineering impact, not CVSS.

**Verification evidence:** Partial for 2.8 and 3.8. Linux x86_64 Qt 6.8.3 offscreen, e2afbeacdd63a51c65ec77897d57872e21b84838 plus DocumentCodec.cpp and MainWindow.cpp. `forge_editor_ui_tests invalidLocalInputPreservesDocument` initially accepted invalid UTF-8. After the fix bad UTF-8, BOM and oversized inputs leave the previous text and revision unchanged. Valid UTF-8 retains the original digest. `forge_editor_tests localDocumentByteBoundary` accepted exactly 16 MiB and rejected one more byte. Concurrent growth, frame latency, Windows and macOS remain unverified.

### 2.9 Enforce local workspace filesystem confinement

**Implementation / acceptance:** Validate canonical workspace containment and define symlink/reparse-point handling at open and save; use platform-safe filesystem primitives.

**Reported issue:** [#143](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/143) — [Editor][P1] Enforce local workspace filesystem confinement. Issue priority [P1]; reproduce against current revision before implementation.

**Reported context / source:**

Local document listing and save need a verified filesystem identity boundary in addition to the lexical DocumentCodec path policy.

Source: https://github.com/YoungLionOrganization/JSON-API-Forge/blob/Editor/editor/src/MainWindow.cpp#L818-L1002

**Required verification:**

- Test linked files/directories in a temporary workspace on supported platforms; verify external targets are never modified.
- Add focused Qt regression tests; verify Windows, Linux and macOS behavior where relevant.
- Preserve backward compatibility or document migration; pass Editor CI with an isolated PR.

Static-review finding: reproduce and validate before changing behavior. Priority is engineering impact, not CVSS.

**Verification evidence:** Partial at 5f8e10197f2046069ae9972ce22c76180aa83e53 plus DocumentCodec and MainWindow. On Linux x86_64 Qt 6.8.3, linkedDocumentParent initially read through a linked config directory. The isolated fixture now rejects opening, replacing and creating through that directory, retaining original external bytes. `ctest --test-dir build --output-on-failure` passed 35 core and 61 UI checks. The skipped liveServerContract passed separately against main 9154584. Directory identity checks are path based. Concurrent ancestor swaps, Windows reparse points and macOS behavior are not qualified.

### 2.10 Make local project creation transactional

**Implementation / acceptance:** Stage initial files in a sibling temporary directory and publish only after validation; safely clean partial staging.

**Reported issue:** [#147](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/147) — [Editor][P2] Make local project creation transactional. Issue priority [P2]; reproduce against current revision before implementation.

**Reported context / source:**

Local project creation writes multiple files; a mid-operation failure needs an explicit rollback or resumable state.

Source: https://github.com/YoungLionOrganization/JSON-API-Forge/blob/Editor/editor/src/MainWindow.cpp#L1049-L1108

**Required verification:**

- Inject write failure after the first file and confirm no partially valid-looking project remains.
- Add focused Qt regression tests; verify Windows, Linux and macOS behavior where relevant.
- Preserve backward compatibility or document migration; pass Editor CI with an isolated PR.

**Verification evidence:** Partial for 2.10 on Debian 13 x86_64, GCC and Qt 6.8.2 offscreen. At 11eebe44872d34a1862c4547623d646098764e05 with the original direct-write logic extracted, `projectPublication` left a project after a directory blocked the second write. With DocumentCodec staging and MainWindow integration, the same test passed, including cleanup, retry and collision checks. Direct g++ builds of both Qt test binaries passed (36 core with exampleApps ac62e1d, 61 UI, plus `editor/tests/run_server_contract.py` against main b57a7a5). Windows, macOS and CI remain pending. Process termination can leave a hidden staging directory.

## 3.0 Document codec JSON and authoritative validation

**Priority:** P0. **Ownership / inspect:** editor/src/DocumentCodec.cpp; editor/src/CodeEditor.cpp; editor/src/MainWindow.cpp; editor/src/JsonHighlighter.cpp; editor/tests/tst_editor_core.cpp.

**Contract:** DocumentCodec preserves original encoding and revision, validates bounded JSON without ambiguity, and distinguishes structural checks from authoritative server schema.

**Dependencies:** 2; feeds 4–8, 13.

### 3.1 Keep document bytes and revision consistent

**Implementation / acceptance:** SHA-256 over original bytes, explicit UTF-8 and newline handling, no unnoticed normalization before revision comparison.

### 3.2 Bound parser resources

**Implementation / acceptance:** Before allocation check configured document bytes and bounded structural depth/node count; reject malformed/nonfinite unsupported JSON and report path.

### 3.3 Preserve JSON type fidelity

**Implementation / acceptance:** Object/array/scalar property types, null/boolean/number distinction; no duplicate member collapse or precision loss without explicit unsupported error.

### 3.4 Separate structural and semantic validation

**Implementation / acceptance:** Local checks useful offline but server forge validate owns merged config semantics; distinguish valid structure from validated deployable config.

### 3.5 Pin schema compatibility

**Implementation / acceptance:** Fetch or bundle reviewed server schemas with source/version/digest, no arbitrary remote schema retrieval; mismatch visible.

### 3.6 Retain source and error identity

**Implementation / acceptance:** Map parse location, JSON pointer and graph node diagnostics to exact document generation; late result cannot annotate another document.

### 3.7 Reject ambiguous duplicate JSON object members before editing

**Implementation / acceptance:** Implement a strict duplicate-member detection pass and report source location; do not silently normalize ambiguous input.

**Reported issue:** [#144](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/144) — [Editor][P2] Reject ambiguous duplicate JSON object members before editing. Issue priority [P2]; reproduce against current revision before implementation.

**Reported context / source:**

Qt JSON parsing converts object members into a map; duplicate keys may be silently collapsed when switching editing modes.

Source: https://github.com/YoungLionOrganization/JSON-API-Forge/blob/Editor/editor/src/DocumentCodec.cpp#L10-L31

**Required verification:**

- Open nested duplicate-member JSON and attempt mode switch/save; preserve original text and show precise diagnostics.
- Add focused Qt regression tests; verify Windows, Linux and macOS behavior where relevant.
- Preserve backward compatibility or document migration; pass Editor CI with an isolated PR.

Static-review finding: reproduce and validate before changing behavior. Priority is engineering impact, not CVSS.


**Verification evidence:** Linux x86_64, Qt 6.8.3 offscreen, ba3308e7a5d9f68921e9f9b05332c703fee85cb2 plus DocumentCodec.cpp and MainWindow.cpp changes. The new jsonObjectsOnly and duplicateMembersKeepOriginalCode checks failed on baseline. `ctest --test-dir build --output-on-failure` with exampleApps ac62e1d24cae50dc9c1068a5b6a2f79f8e39f653 passed both suites. Duplicate names now report the byte offset of the second occurrence and preserve code, dirty state, revision and stored file. The skipped liveServerContract passed separately via editor/tests/run_server_contract.py against main 9154584f8c562c5ab8326c17b382037a312fdc6b. Windows, macOS and CI still pending.

### 3.8 Validate UTF-8 before converting local documents to editor text

**Implementation / acceptance:** Detect invalid encoding before conversion; support explicit recovery/encoding selection or refuse editing while preserving source.

**Reported issue:** [#145](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/145) — [Editor][P2] Validate UTF-8 before converting local documents to editor text. Issue priority [P2]; reproduce against current revision before implementation.

**Reported context / source:**

QString::fromUtf8 can replace invalid byte sequences, so opening and saving malformed text can alter original bytes silently.

Source: https://github.com/YoungLionOrganization/JSON-API-Forge/blob/Editor/editor/src/MainWindow.cpp#L877-L899

**Required verification:**

- Open invalid UTF-8 and BOM-bearing fixtures; verify no silent byte replacement and valid UTF-8 round trips.
- Add focused Qt regression tests; verify Windows, Linux and macOS behavior where relevant.
- Preserve backward compatibility or document migration; pass Editor CI with an isolated PR.

Static-review finding: reproduce and validate before changing behavior. Priority is engineering impact, not CVSS.

### 3.9 Validate local projects against authoritative server schemas

**Implementation / acceptance:** Bundle versioned schemas or a safe server-compatible validator and show field-level diagnostics, including cross-fragment constraints.

**Reported issue:** [#148](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/148) — [Editor][P2] Validate local projects against authoritative server schemas. Issue priority [P2]; reproduce against current revision before implementation.

**Reported context / source:**

The local validation path is described as a JSON check; syntax alone cannot establish semantic server compatibility.

Source: https://github.com/YoungLionOrganization/JSON-API-Forge/blob/Editor/editor/src/MainWindow.cpp#L1003-L1048

**Required verification:**

- Open syntactically valid but semantically invalid project fragments; verify local errors match supported server validation cases.
- Add focused Qt regression tests; verify Windows, Linux and macOS behavior where relevant.
- Preserve backward compatibility or document migration; pass Editor CI with an isolated PR.

Static-review finding: reproduce and validate before changing behavior. Priority is engineering impact, not CVSS.

## 4.0 Document transactions revisions and recovery

**Priority:** P0. **Ownership / inspect:** editor/src/MainWindow.cpp; editor/src/DocumentCodec.cpp; editor/src/ApiClient.cpp; editor/tests/tst_editor_ui.cpp.

**Contract:** Local/remote document transactions preserve immutable base, working edits and explicit conflict/recovery; save acknowledgement tied to exact request snapshot.

**Dependencies:** 2, 3, 11–12; feeds 5–9, 13.

### 4.1 Model base working and remote revisions

**Implementation / acceptance:** Keep immutable base bytes/SHA, working buffer and latest observed remote revision; preserve dirty state when save completes for older snapshot.

**Verification evidence:** At `13cd2cd3a7836f6f46ce9ae57cc5ecfc1ded523d` on Debian 13 x86_64, Qt 6.8.2 offscreen, `ctest --test-dir ../scratch/qtbuild --output-on-failure` passed both suites. The UI tests remoteSavesRemainSerialized, mismatchedSaveDigestKeepsBase and remoteSaveRevisionCheckBlocksNewWrites exercised MainWindow with delayed or unrelated replies. The confirmed base matched the submitted bytes, a mismatched digest left the old base intact and later edits remained dirty. [Editor CI](https://github.com/YoungLionOrganization/JSON-API-Forge/actions/runs/53259321067) and [CodeQL](https://github.com/YoungLionOrganization/JSON-API-Forge/actions/runs/53259321155) passed.

### 4.2 Serialize save ownership

**Implementation / acceptance:** One save or conflict review at a time across document switches; match project/path/operation ID, ignore stale response.

### 4.3 Guard local and remote conflict handling

**Implementation / acceptance:** Compare revision before write; offer explicit reload, merge, Save As, cancel; never silently force overwrite.

### 4.4 Preserve mode-specific undo contract

**Implementation / acceptance:** Code/visual/graph share document identity and explicit transactions; switching modes cannot lose edits, opening/reloading resets appropriate history.

### 4.5 Define recovery journal policy

**Implementation / acceptance:** Owner-private bounded atomic journal with workspace/path/base SHA and dirty revision, no passwords/session tokens; opt-in recovery and safe cleanup.

### 4.6 Test failure after commit

**Implementation / acceptance:** Lost response, cancellation after remote effect, disk failure and restart; reconcile revision rather than assume write did not happen.

### 4.7 Add crash-recovery journal for unsaved documents

**Implementation / acceptance:** Implement bounded atomic autosave recovery snapshots keyed by workspace, document and base revision; use private storage and retention.

**Reported issue:** [#146](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/146) — [Editor][P1] Add crash-recovery journal for unsaved documents. Issue priority [P1]; reproduce against current revision before implementation.

**Reported context / source:**

Dirty document state is in the active editor; process crashes or power loss require an independent recovery mechanism.

Source: https://github.com/YoungLionOrganization/JSON-API-Forge/blob/Editor/editor/src/MainWindow.cpp#L936-L949

**Required verification:**

- Terminate a test process with unsaved code/graph/visual edits; restart and recover exact edits without overwriting source automatically.
- Add focused Qt regression tests; verify Windows, Linux and macOS behavior where relevant.
- Preserve backward compatibility or document migration; pass Editor CI with an isolated PR.

Static-review finding: reproduce and validate before changing behavior. Priority is engineering impact, not CVSS.

### 4.8 Provide explicit three-way merge for remote revision conflicts

**Implementation / acceptance:** Retain the base revision and provide a three-way comparison and explicit merge/save-copy actions; never auto-force a save.

**Reported issue:** [#149](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/149) — [Editor][P1] Provide explicit three-way merge for remote revision conflicts. Issue priority [P1]; reproduce against current revision before implementation.

**Reported context / source:**

Remote save carries an expected digest; a conflict workflow must preserve both local edits and server changes rather than encourage blind overwrite.

Source: https://github.com/YoungLionOrganization/JSON-API-Forge/blob/Editor/editor/src/MainWindow.cpp#L949-L983

**Required verification:**

- Edit the same document from two clients; verify conflict resolution preserves nonoverlapping edits and highlights overlaps.
- Add focused Qt regression tests; verify Windows, Linux and macOS behavior where relevant.
- Preserve backward compatibility or document migration; pass Editor CI with an isolated PR.

**Verification evidence:** At `13cd2cd3a7836f6f46ce9ae57cc5ecfc1ded523d` on Debian 13 x86_64, Qt 6.8.2 offscreen, `ctest --test-dir ../scratch/qtbuild --output-on-failure` passed both suites. The UI test reviewRemoteOverlap blocked an unresolved draft until manual editing. Running `python editor/tests/run_server_contract.py` with the UI test binary and main `3b85a2fa921d825c1168a9ebbd85be3c83d1e430` exercised two sessions against one ASGI project. The stale PUT got 409. MainWindow kept both independent line edits, exposed Save a copy and made no write until explicit save. A subsequent GET matched both edits. Merge uses one changed range per side with a 256 KiB and 4096-line limit. [Editor CI](https://github.com/YoungLionOrganization/JSON-API-Forge/actions/runs/53259321067) and [CodeQL](https://github.com/YoungLionOrganization/JSON-API-Forge/actions/runs/53259321155) passed.

### 4.9 Verify cross-mode undo and redo semantics

**Implementation / acceptance:** Implement or document unified logical edit transactions and mode-switch history behavior, keeping document identity boundaries.

**Reported issue:** [#150](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/150) — [Editor][P2] Verify cross-mode undo and redo semantics. Issue priority [P2]; reproduce against current revision before implementation.

**Reported context / source:**

Visual editing keeps its own snapshots; code, graph and visual history boundaries require a user-visible consistent contract.

Source: https://github.com/YoungLionOrganization/JSON-API-Forge/blob/Editor/editor/src/VisualDesigner.cpp#L421-L486

**Required verification:**

- Edit in code and visual modes, switch repeatedly and undo/redo; verify intended edits only and correct dirty state.
- Add focused Qt regression tests; verify Windows, Linux and macOS behavior where relevant.
- Preserve backward compatibility or document migration; pass Editor CI with an isolated PR.

Static-review finding: reproduce and validate before changing behavior. Priority is engineering impact, not CVSS.

## 5.0 Code editor and diagnostics

**Priority:** P1. **Ownership / inspect:** editor/src/CodeEditor.cpp; editor/src/JsonHighlighter.cpp; editor/src/MainWindow.cpp; editor/tests/tst_editor_ui.cpp.

**Contract:** Code editor presents editable source and precise diagnostics; highlighting/validation do not mutate the document or block large-file interaction.

**Dependencies:** 3, 4; integrates 6–8.

### 5.1 Preserve native code editing

**Implementation / acceptance:** Line numbers, current line, syntax coloring, scrolling and selection; no mutation on highlighting.

### 5.2 Map validation to source positions

**Implementation / acceptance:** Parse offsets/JSON paths to correct UTF-8 text range, stale diagnostics discarded; keyboard navigation to error.

### 5.3 Support bounded large-document experience

**Implementation / acceptance:** Debounce parsing/highlighting, visible range updates, no full validation on each keystroke; preserve cursor and undo.

### 5.4 Keep editing and validation distinct

**Implementation / acceptance:** Invalid working buffer remains editable, save/deploy gated by required contract; do not auto change user's text.

### 5.5 Provide search and navigation direction

**Implementation / acceptance:** Bounded find/replace, document outline and goto-line with actual undo transaction; no plugin dependency needed.

### 5.6 Qualify accessibility and editor shortcuts

**Implementation / acceptance:** Native shortcut conflicts, focus, text zoom, contrast and keyboard-only navigation on desktop.

### 5.7 Expose validation errors inline in the code editor

**Implementation / acceptance:** Add debounced syntax/schema diagnostics with line/column markers and accessible error list; do not block typing.

**Reported issue:** [#161](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/161) — [Editor][P2] Expose validation errors inline in the code editor. Issue priority [P2]; reproduce against current revision before implementation.

**Reported context / source:**

A modal parse error alone is insufficient for large declarative configurations; users need persistent diagnostic navigation.

Source: https://github.com/YoungLionOrganization/JSON-API-Forge/blob/Editor/editor/src/CodeEditor.cpp

**Required verification:**

- Enter invalid JSON, fix it and verify markers update accurately without losing cursor or undo history.
- Add focused Qt regression tests; verify Windows, Linux and macOS behavior where relevant.
- Preserve backward compatibility or document migration; pass Editor CI with an isolated PR.

Static-review finding: reproduce and validate before changing behavior. Priority is engineering impact, not CVSS.

## 6.0 Visual designer typed form and document tree

**Priority:** P1. **Ownership / inspect:** editor/src/VisualDesigner.cpp; editor/src/MainWindow.cpp; editor/tests/tst_editor_core.cpp; editor/tests/tst_editor_ui.cpp.

**Contract:** Visual designer uses typed recursive model, stable selection and reversible edits of same document; no separate incompatible runtime representation.

**Dependencies:** 3, 4; integrates 5.

### 6.1 Preserve searchable component palette

**Implementation / acceptance:** SQL resources/RPC/static/HTTP/file/realtime templates; use typed defaults consistent with canonical server schema.

### 6.2 Keep recursive outline identity

**Implementation / acceptance:** Stable JSON pointer/node identity through insert/delete/reorder; selected property remains selected when feasible.

### 6.3 Validate typed property editor

**Implementation / acceptance:** String/number/boolean/null/object/array, nested JSON validation and explicit rename/add/remove; no string coercion of values.

### 6.4 Qualify duplicate and array operations

**Implementation / acceptance:** Unique names where required, preserve references or explain conflicts, stable ordering and one undo transaction.

### 6.5 Maintain shared code/visual document

**Implementation / acceptance:** Roundtrip without dropping unknown supported fields, preserve unsaved state and avoid recursive signal loops.

### 6.6 Bound designer history and rendering

**Implementation / acceptance:** Existing 30-change historical count not sufficient for large byte payloads; byte cap and incremental item updates, preserve recent recoverable edits.

### 6.7 Verify drag/drop and keyboard alternatives

**Implementation / acceptance:** Valid destination, deterministic order, undo and accessible alternatives; no hidden document mutation.

### 6.8 Bound visual designer undo history by bytes

**Implementation / acceptance:** Use byte-budgeted history or structural deltas, with clear undo-limit indication and preserved selection state.

**Reported issue:** [#151](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/151) — [Editor][P2] Bound visual designer undo history by bytes. Issue priority [P2]; reproduce against current revision before implementation.

**Reported context / source:**

VisualDesigner keeps the current document and up to 30 prior edits with their selections. Each snapshot is charged its compact JSON size once. The oldest snapshots expire when the total exceeds 16 MiB, preserving the active document even if it alone exceeds the budget. Qt storage overhead and shared allocations vary.

Source: https://github.com/YoungLionOrganization/JSON-API-Forge/blob/Editor/editor/src/VisualDesigner.cpp#L446-L459

**Required verification:**

- Edit a large document repeatedly and verify bounded history memory and correct remaining undo/redo behavior.
- Add focused Qt regression tests; verify Windows, Linux and macOS behavior where relevant.
- Preserve backward compatibility or document migration; pass Editor CI with an isolated PR.

Static-review finding: reproduce and validate before changing behavior. Priority is engineering impact, not CVSS.

### 6.9 Virtualize or incrementally update the visual document tree

**Implementation / acceptance:** Profile large valid projects and use incremental updates/lazy expansion where justified; preserve expansion, selection and scroll.

**Reported issue:** [#152](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/152) — [Editor][P2] Virtualize or incrementally update the visual document tree. Issue priority [P2]; reproduce against current revision before implementation.

**Reported context / source:**

Visual changes call refreshCanvas after each commit; rebuilding large trees can degrade interactive editing.

Source: https://github.com/YoungLionOrganization/JSON-API-Forge/blob/Editor/editor/src/VisualDesigner.cpp#L487-L540

**Required verification:**

- Measure edits on a large project fixture and enforce a documented interaction-latency regression threshold.
- Add focused Qt regression tests; verify Windows, Linux and macOS behavior where relevant.
- Preserve backward compatibility or document migration; pass Editor CI with an isolated PR.

Static-review finding: reproduce and validate before changing behavior. Priority is engineering impact, not CVSS.

### 6.10 Support safe structural renaming in the visual designer

**Implementation / acceptance:** Provide schema-aware rename preview and reference updates within a document; warn about unresolved external references.

**Reported issue:** [#160](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/160) — [Editor][P2] Support safe structural renaming in the visual designer. Issue priority [P2]; reproduce against current revision before implementation.

**Reported context / source:**

Editing configuration keys and identifiers may leave cross-field references inconsistent if treated as isolated string changes.

Source: https://github.com/YoungLionOrganization/JSON-API-Forge/blob/Editor/editor/src/VisualDesigner.cpp#L578-L611

**Required verification:**

- Rename a database/resource identifier with dependent fields; verify all intended references update or user gets a conflict.
- Add focused Qt regression tests; verify Windows, Linux and macOS behavior where relevant.
- Preserve backward compatibility or document migration; pass Editor CI with an isolated PR.

Static-review finding: reproduce and validate before changing behavior. Priority is engineering impact, not CVSS.

## 7.0 Graph document schema and model invariants

**Priority:** P0. **Ownership / inspect:** editor/src/GraphModel.cpp; editor/src/GraphModel.hpp; editor/src/NodeGraphEditor.cpp; EDITOR.md; editor/tests/tst_editor_core.cpp.

**Contract:** GraphModel owns versioned bounded graph identity/edges and validity; design-only nodes remain explicit and canonical server schema is the reference.

**Dependencies:** 3, 4; feeds 8–9.

### 7.1 Preserve graph storage contract

**Implementation / acceptance:** Versioned graphs/*.forgegraph.json metadata, one direct config/*.json target; canonical server schema authoritative.

### 7.2 Validate node and edge identity

**Implementation / acceptance:** Unique stable node/edge IDs, known endpoints, finite bounded positions, supported field/size limits and no duplicate edge.

### 7.3 Reject cycles and invalid fan-in

**Implementation / acceptance:** Topological ordering deterministic; reject cycle, self edge, multiple writers to single input, invalid port direction/type.

### 7.4 Separate executable and design nodes

**Implementation / acceptance:** Request/Auth/SQL/Operation/Response compiled only for supported semantics; Branch/Transform/Event/custom remain explicit design-only until compiler exists.

### 7.5 Qualify graph import and recovery

**Implementation / acceptance:** Malformed/unsupported schema remains safely recoverable, no partial active graph mutation, migration explicit and reversible.

### 7.6 Maintain canonical graph schema parity

**Implementation / acceptance:** Review main schemas/editor-graph.schema.json at pinned revision; do not copy runtime tree or claim server validates local-only extension semantics.

### 7.7 Validate graph property schemas before compilation

**Implementation / acceptance:** Use per-node schemas and typed property validation, with source node/field diagnostics and server parity tests.

**Reported issue:** [#154](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/154) — [Editor][P2] Validate graph property schemas before compilation. Issue priority [P2]; reproduce against current revision before implementation.

**Reported context / source:**

Graph validation checks basic node structure; semantic property constraints must be diagnosed at the individual node before compilation.

Source: https://github.com/YoungLionOrganization/JSON-API-Forge/blob/Editor/editor/src/GraphModel.cpp#L79-L207

**Required verification:**

- Test missing, wrong-type and incompatible properties and verify errors identify the exact node and field.
- Add focused Qt regression tests; verify Windows, Linux and macOS behavior where relevant.
- Preserve backward compatibility or document migration; pass Editor CI with an isolated PR.

Static-review finding: reproduce and validate before changing behavior. Priority is engineering impact, not CVSS.

### 7.8 Add graph schema version migration and recovery

**Implementation / acceptance:** Introduce migration registry and preview, preserve original bytes and reject unknown future versions without mutation.

**Reported issue:** [#155](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/155) — [Editor][P2] Add graph schema version migration and recovery. Issue priority [P2]; reproduce against current revision before implementation.

**Reported context / source:**

GraphModel accepts schema_version 1 only; future versions need an explicit non-destructive upgrade and unsupported-version path.

Source: https://github.com/YoungLionOrganization/JSON-API-Forge/blob/Editor/editor/src/GraphModel.cpp#L79-L96

**Required verification:**

- Open old, current and unknown-future fixtures; verify safe migration and no data loss on refusal.
- Add focused Qt regression tests; verify Windows, Linux and macOS behavior where relevant.
- Preserve backward compatibility or document migration; pass Editor CI with an isolated PR.

Static-review finding: reproduce and validate before changing behavior. Priority is engineering impact, not CVSS.

### 7.9 Validate graph port compatibility in the connection UI

**Implementation / acceptance:** Expose node input/output contracts, highlight compatible targets and reject invalid multiplicity/type combinations before commit.

**Reported issue:** [#156](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/156) — [Editor][P2] Validate graph port compatibility in the connection UI. Issue priority [P2]; reproduce against current revision before implementation.

**Reported context / source:**

Graph edge creation needs immediate typed-port feedback rather than allowing a connection that only fails during compilation.

Source: https://github.com/YoungLionOrganization/JSON-API-Forge/blob/Editor/editor/src/NodeGraphEditor.cpp#L812-L823

**Required verification:**

- Attempt incompatible connections and valid typed connections; confirm no invalid graph mutation and useful diagnostics.
- Add focused Qt regression tests; verify Windows, Linux and macOS behavior where relevant.
- Preserve backward compatibility or document migration; pass Editor CI with an isolated PR.

Static-review finding: reproduce and validate before changing behavior. Priority is engineering impact, not CVSS.

### 7.10 Record graph design boundary

**Implementation / acceptance:** Keep documentary or historical fact separate from runtime qualification.

**Baseline evidence only:** EDITOR.md describes metadata-only graph and unsupported design-only nodes.

## 8.0 Graph compiler and operation preview

**Priority:** P0. **Ownership / inspect:** editor/src/GraphModel.cpp; editor/src/NodeGraphEditor.cpp; editor/src/MainWindow.cpp; editor/tests/tst_editor_core.cpp.

**Contract:** Compiler emits ordinary supported Forge configuration, deterministic preview and traceable diagnostics; no silent semantics drop or automatic deployment.

**Dependencies:** 3, 4, 7; server contract 27.

### 8.1 Compile deterministic config fragment

**Implementation / acceptance:** Graph node topology and typed properties produce ordinary Forge JSON, not new runtime language; identical graph produces equivalent output.

### 8.2 Reject unsupported graph semantics

**Implementation / acceptance:** No silent omission of design-only nodes, plugin node types or ambiguous execution; actionable diagnostic identifies node/port.

### 8.3 Validate authorization and effect intent

**Implementation / acceptance:** Explicit operation permission, read/write effect and input/result shapes; server remains authoritative for actual execution and SQL safety.

### 8.4 Separate preview and apply

**Implementation / acceptance:** Preview non-mutating, explicit target fragment and diff/revision check before write; preserve existing config on conflict.

### 8.5 Qualify compile server contract

**Implementation / acceptance:** Generate supported graphs, validate emitted fragment with pinned main forge validate, boot isolated server and exercise advertised operation.

### 8.6 Define compiler extension policy

**Implementation / acceptance:** Future plugin compiler API versioned and trusted, deterministic output and test fixtures; no execution of untrusted arbitrary expression.

### 8.7 Make graph compilation diagnostics traceable to source nodes

**Implementation / acceptance:** Generate a non-persisted source map from fragment JSON pointers to node/property identifiers and navigate to the offending node.

**Reported issue:** [#157](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/157) — [Editor][P2] Make graph compilation diagnostics traceable to source nodes. Issue priority [P2]; reproduce against current revision before implementation.

**Reported context / source:**

Compiled fragments are derived from graph nodes; validation errors in generated JSON should map back to their origin.

Source: https://github.com/YoungLionOrganization/JSON-API-Forge/blob/Editor/editor/src/GraphModel.cpp#L378-L542

**Required verification:**

- Compile a graph with a rejected generated operation; verify the error selects the originating node and field.
- Add focused Qt regression tests; verify Windows, Linux and macOS behavior where relevant.
- Preserve backward compatibility or document migration; pass Editor CI with an isolated PR.

Static-review finding: reproduce and validate before changing behavior. Priority is engineering impact, not CVSS.

## 9.0 Graph interaction undo and layout

**Priority:** P1. **Ownership / inspect:** editor/src/NodeGraphEditor.cpp; editor/src/GraphModel.cpp; editor/tests/tst_editor_ui.cpp.

**Contract:** Graph canvas manipulates only valid model transactions, with deterministic navigation/undo/clipboard/layout and bounded rendering.

**Dependencies:** 4, 7, 8; perf 26.

### 9.1 Preserve native canvas navigation

**Implementation / acceptance:** Grid, pan/zoom/right drag, fit content, bounded zoom, selection and readable ports at DPI scales.

### 9.2 Define editing transaction boundaries

**Implementation / acceptance:** Node drag/multi-select/edge connect/delete/property changes atomic; preview during gesture, commit once, reversible.

### 9.3 Qualify wire interaction

**Implementation / acceptance:** Output-to-input Bézier, invalid target feedback, cancel drag safely, no graph mutation on hover.

### 9.4 Preserve graph selection and viewport

**Implementation / acceptance:** Stable IDs, undo/redo restores affected state, refresh/compile preview no disruptive relayout.

### 9.5 Bound scene resources

**Implementation / acceptance:** Visible dirty node/edge updates, cached geometry and hit-test; avoid full scene rebuilds and unbounded clipboard/undo.

### 9.6 Qualify deterministic auto layout

**Implementation / acceptance:** Stable sort, layers and spacing; no overlap, manual position preservation when appropriate; disconnected/cyclic invalid graph behavior explicit.

### 9.7 Qualify clipboard as untrusted graph fragment

**Implementation / acceptance:** Bound bytes and node/edge count, remap IDs/edges on paste, reject unsafe references, preserve undo and no cross-workspace accidental writes.

### 9.8 Add graph editor undo and redo transactions

**Implementation / acceptance:** Introduce graph-specific undo commands for edits, moves, connections, deletes and auto-layout; preserve selection.

**Reported issue:** [#153](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/153) — [Editor][P2] Add graph editor undo and redo transactions. Issue priority [P2]; reproduce against current revision before implementation.

**Reported context / source:**

NodeGraphEditor snapshots each committed GraphModel with selected node and edge IDs. A canvas drag commits on release. Undo and redo rebuild the scene and restore selection. The current graph is always retained, with up to 30 changes in a 16 MiB compact JSON budget.

Source: https://github.com/YoungLionOrganization/JSON-API-Forge/blob/Editor/editor/src/NodeGraphEditor.cpp#L789-L954

**Required verification:**

- Perform and reverse each edit type, including multiselect delete, and verify byte-equivalent graph state.
- Add focused Qt regression tests; verify Windows, Linux and macOS behavior where relevant.
- Preserve backward compatibility or document migration; pass Editor CI with an isolated PR.

Static-review finding: reproduce and validate before changing behavior. Priority is engineering impact, not CVSS.

### 9.9 Make graph auto-layout deterministic and collision-aware

**Implementation / acceptance:** Use deterministic ordering and node-size-aware spacing; preserve explicit pinned nodes or provide a preview.

**Reported issue:** [#158](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/158) — [Editor][P2] Make graph auto-layout deterministic and collision-aware. Issue priority [P2]; reproduce against current revision before implementation.

**Reported context / source:**

Layout must remain stable and readable across equivalent graphs and large dependency chains.

Source: https://github.com/YoungLionOrganization/JSON-API-Forge/blob/Editor/editor/src/NodeGraphEditor.cpp#L922-L954

**Required verification:**

- Run layout twice on a graph with branches and long labels; assert stable positions and no overlapping node bounds.
- Add focused Qt regression tests; verify Windows, Linux and macOS behavior where relevant.
- Preserve backward compatibility or document migration; pass Editor CI with an isolated PR.

Static-review finding: reproduce and validate before changing behavior. Priority is engineering impact, not CVSS.

### 9.10 Add graph clipboard copy and paste with identity remapping

**Implementation / acceptance:** Define bounded versioned clipboard format, remap internal identifiers, validate edges and make paste atomic/undoable.

**Reported issue:** [#159](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/159) — [Editor][P2] Add graph clipboard copy and paste with identity remapping. Issue priority [P2]; reproduce against current revision before implementation.

**Reported context / source:**

Graph users need safe reuse of selected subgraphs without duplicating node IDs or retaining edges to unrelated nodes.

Source: https://github.com/YoungLionOrganization/JSON-API-Forge/blob/Editor/editor/src/NodeGraphEditor.cpp#L901-L921

**Required verification:**

- Copy a connected subgraph and paste twice; verify unique IDs, internal edges only and valid compilation.
- Add focused Qt regression tests; verify Windows, Linux and macOS behavior where relevant.
- Preserve backward compatibility or document migration; pass Editor CI with an isolated PR.

Static-review finding: reproduce and validate before changing behavior. Priority is engineering impact, not CVSS.

## 10.0 Remote connection profiles and TLS trust

**Priority:** P0. **Ownership / inspect:** editor/src/ConnectionDialog.cpp; editor/src/ApiClient.cpp; editor/src/EditorSettings.cpp; editor/tests/tst_editor_core.cpp.

**Contract:** Connection profile isolates endpoint identity and credentials; TLS/loopback/proxy policy explicit, no origin or session confusion.

**Dependencies:** 1; feeds 11–18, 23–24.

### 10.1 Validate endpoint canonical identity

**Implementation / acceptance:** HTTPS default, explicit loopback-only HTTP opt-in; reject URL credentials, fragment, unsafe paths and invalid ports.

### 10.2 Separate saved preferences from secrets

**Implementation / acceptance:** Persist only nonsecret endpoint/history/settings; passwords/session/setup/invitation/call tokens in memory or explicit approved secure store.

### 10.3 Reject insecure transport downgrade

**Implementation / acceptance:** No ignoreSslErrors, ambient proxy/redirect bypass or silent cross-origin credential forwarding; trusted private CA opt-in without disabling verification.

### 10.4 Handle cPanel cold start honestly

**Implementation / acceptance:** Bound separate request/auth/transfer timeouts and explicit retry; warm health on approved endpoint only; distinguish HTTP hosting limits.

### 10.5 Freeze origin and session generation

**Implementation / acceptance:** Changing endpoint clears credentials and invalidates requests; reconnect same origin preserves dirty docs, foreign origin never receives them.

### 10.6 Qualify connection diagnostics

**Implementation / acceptance:** Invalid host, TLS, timeout, server unavailable, policy-denied and incompatible version distinct; sanitize secrets and URL query.

### 10.7 Add typed connection profile and secret storage policy

**Implementation / acceptance:** Use OS keychain only with explicit opt-in, isolate by origin/account, and keep passwords and tokens out of QSettings/logs.

**Reported issue:** [#163](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/163) — [Editor][P1] Add typed connection profile and secret storage policy. Issue priority [P1]; reproduce against current revision before implementation.

**Reported context / source:**

Saved server profiles need a safe distinction between nonsecret settings and credentials; repeated login should not encourage plaintext persistence.

Source: https://github.com/YoungLionOrganization/JSON-API-Forge/blob/Editor/editor/src/ConnectionDialog.cpp#L119-L195

**Required verification:**

- Inspect settings after save, switch and delete profile; verify no plaintext credential remains and correct origin isolation.
- Add focused Qt regression tests; verify Windows, Linux and macOS behavior where relevant.
- Preserve backward compatibility or document migration; pass Editor CI with an isolated PR.

Static-review finding: reproduce and validate before changing behavior. Priority is engineering impact, not CVSS.

### 10.8 Allow explicit trusted enterprise CA configuration

**Implementation / acceptance:** Support user-selected CA trust scoped to connection profile with hostname verification and visible trust diagnostics.

**Reported issue:** [#164](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/164) — [Editor][P1] Allow explicit trusted enterprise CA configuration. Issue priority [P1]; reproduce against current revision before implementation.

**Reported context / source:**

TLS errors are rejected, which is correct; private deployments need a secure custom trust path instead of insecure HTTP fallback.

Source: https://github.com/YoungLionOrganization/JSON-API-Forge/blob/Editor/editor/src/ApiClient.cpp#L587-L600

**Required verification:**

- Connect to a private CA server, an unrelated untrusted server and wrong-host certificate; only intended trust succeeds.
- Add focused Qt regression tests; verify Windows, Linux and macOS behavior where relevant.
- Preserve backward compatibility or document migration; pass Editor CI with an isolated PR.

Static-review finding: reproduce and validate before changing behavior. Priority is engineering impact, not CVSS.

## 11.0 ApiClient transport scheduling and response contract

**Priority:** P0. **Ownership / inspect:** editor/src/ApiClient.cpp; editor/src/ApiClient.hpp; editor/src/EditorSettings.hpp; editor/tests/tst_editor_core.cpp.

**Contract:** ApiClient owns bounded generation-aware network requests and exactly one terminal result; typed response and safe GET retry only.

**Dependencies:** 10; feeds 12–18.

### 11.1 Encode route segments safely

**Implementation / acceptance:** Project/document path segments encoded individually; preserve config/graphs/hooks path boundaries, no encoded traversal or authority change.

### 11.2 Separate safe retry from mutation

**Implementation / acceptance:** Only documented safe GET retry, bounded backoff and Retry-After; never automatically resend document save/member mutation/upload.

### 11.3 Apply generation-aware request ownership

**Implementation / acceptance:** One terminal signal per operation, stable request ID/origin/project, cancel superseded replies and delete exactly once.

### 11.4 Bound network input and aggregate buffers

**Implementation / acceptance:** Per-request byte limits while streaming, concurrent global cap, bounded headers, timeouts and cancellation; no post-completion-only truncation.

### 11.5 Validate response before state changes

**Implementation / acceptance:** Typed shape per endpoint, status/content type/error/revision/capabilities, reject malformed responses without replacing current data.

### 11.6 Qualify timeout and retry preferences

**Implementation / acceptance:** Defaults 60s request,120s auth,300s transfers, 1 safe GET retry, 8 MiB response per EditorPreferences; clamp and test actual effective policy.

### 11.7 Propagate request correlation

**Implementation / acceptance:** Server request ID and operation label, redacted error summary, no secrets or raw payload in diagnostics.

### 11.8 Honor server throttling hints for safe GET retries

**Implementation / acceptance:** Parse bounded delta-seconds and HTTP-date hints, add jitter and preserve cancellation/generation checks.

**Reported issue:** [#165](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/165) — [Editor][P2] Honor server throttling hints for safe GET retries. Issue priority [P2]; reproduce against current revision before implementation.

**Reported context / source:**

GET retry delay uses local exponential backoff and does not use the server Retry-After header.

Source: https://github.com/YoungLionOrganization/JSON-API-Forge/blob/Editor/editor/src/ApiClient.cpp#L625-L639

**Required verification:**

- Return 429/503 with Retry-After and verify scheduling honors bounded delay and no mutation retry.
- Add focused Qt regression tests; verify Windows, Linux and macOS behavior where relevant.
- Preserve backward compatibility or document migration; pass Editor CI with an isolated PR.

Static-review finding: reproduce and validate before changing behavior. Priority is engineering impact, not CVSS.

### 11.9 Enforce total API request deadline across retries

**Implementation / acceptance:** Track monotonic operation deadline and total attempt budget, with explicit deadline error and remaining-time propagation.

**Reported issue:** [#166](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/166) — [Editor][P2] Enforce total API request deadline across retries. Issue priority [P2]; reproduce against current revision before implementation.

**Reported context / source:**

Each retry is scheduled independently; a sequence of slow attempts may exceed the UI's expected total operation duration.

Source: https://github.com/YoungLionOrganization/JSON-API-Forge/blob/Editor/editor/src/ApiClient.cpp#L570-L640

**Required verification:**

- Use slow retryable GETs and verify completion or failure within a single configured budget.
- Add focused Qt regression tests; verify Windows, Linux and macOS behavior where relevant.
- Preserve backward compatibility or document migration; pass Editor CI with an isolated PR.

Static-review finding: reproduce and validate before changing behavior. Priority is engineering impact, not CVSS.

### 11.10 Bound aggregate concurrent response buffers

**Implementation / acceptance:** Introduce total in-flight buffer budget, bounded concurrency and separate background/foreground scheduling.

**Reported issue:** [#167](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/167) — [Editor][P2] Bound aggregate concurrent response buffers. Issue priority [P2]; reproduce against current revision before implementation.

**Reported context / source:**

Each reply has its own byte limit, but multiple simultaneous replies can multiply memory use.

Source: https://github.com/YoungLionOrganization/JSON-API-Forge/blob/Editor/editor/src/ApiClient.cpp#L570-L617

**Required verification:**

- Issue many concurrent large responses and assert bounded memory, fair admission and cancellation-safe release.
- Add focused Qt regression tests; verify Windows, Linux and macOS behavior where relevant.
- Preserve backward compatibility or document migration; pass Editor CI with an isolated PR.

Static-review finding: reproduce and validate before changing behavior. Priority is engineering impact, not CVSS.

### 11.11 Validate response shape per API operation

**Implementation / acceptance:** Add typed or schema-based operation-specific validation before dispatch to UI; retain previous state on protocol failure.

**Reported issue:** [#168](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/168) — [Editor][P2] Validate response shape per API operation. Issue priority [P2]; reproduce against current revision before implementation.

**Reported context / source:**

A generic JSON success path cannot alone establish that an operation received its required fields and types.

Source: https://github.com/YoungLionOrganization/JSON-API-Forge/blob/Editor/editor/src/ApiClient.cpp#L570-L740

**Required verification:**

- Return valid JSON with incorrect fields for profile, documents and capabilities; verify safe errors and no state corruption.
- Add focused Qt regression tests; verify Windows, Linux and macOS behavior where relevant.
- Preserve backward compatibility or document migration; pass Editor CI with an isolated PR.

Static-review finding: reproduce and validate before changing behavior. Priority is engineering impact, not CVSS.

### 11.12 Add operation-level request correlation diagnostics

**Implementation / acceptance:** Expose redacted diagnostic details and copyable request correlation IDs; bound retention and sanitize content.

**Reported issue:** [#170](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/170) — [Editor][P2] Add operation-level request correlation diagnostics. Issue priority [P2]; reproduce against current revision before implementation.

**Reported context / source:**

User-facing network failures need actionable correlation with server request IDs without exposing credential-bearing headers.

Source: https://github.com/YoungLionOrganization/JSON-API-Forge/blob/Editor/editor/src/ApiClient.cpp#L482-L490

**Required verification:**

- Trigger timeout, HTTP error and malformed response; confirm support diagnostics include safe correlation and no secrets.
- Add focused Qt regression tests; verify Windows, Linux and macOS behavior where relevant.
- Preserve backward compatibility or document migration; pass Editor CI with an isolated PR.

Static-review finding: reproduce and validate before changing behavior. Priority is engineering impact, not CVSS.

### 11.13 Record transport preference defaults

**Implementation / acceptance:** Keep documentary or historical fact separate from runtime qualification.

**Baseline evidence only:** editor/src/EditorSettings.hpp declares 60000/120000/300000 ms timeouts, one GET retry and 8 MiB response.

## 12.0 Authentication sessions founder and recovery

**Priority:** P0. **Ownership / inspect:** editor/src/ConnectionDialog.cpp; editor/src/ApiClient.cpp; editor/src/MainWindow.cpp; editor/src/TeamWorkspace.cpp; EDITOR.md.

**Contract:** Founder/worker auth and session transitions preserve unsaved work, reject malformed/stale credentials and never replace server authorization.

**Dependencies:** 10, 11; feeds 13–18.

### 12.1 Keep Founder setup one time

**Implementation / acceptance:** Show explicit setup flow only when server permits, secret not saved, instruct disable setup/remove token after success; no backdoor.

### 12.2 Qualify worker login and invitation

**Implementation / acceptance:** Account username/password, exact server token format and expiry, invitation distinct from API key and one-use.

### 12.3 Adopt validated session only

**Implementation / acceptance:** Reject malformed auth response without overwriting existing valid session; no cross-origin reuse.

### 12.4 Handle 401 and expired credentials

**Implementation / acceptance:** Clear appropriate session, preserve unsaved work for same server, explicit login/retry not automatic mutation replay.

### 12.5 Qualify logout and disconnect

**Implementation / acceptance:** Clear memory secrets, cancel requests and collaboration state; dirty confirmation/recovery, no hidden background calls.

### 12.6 Keep UI permission hints nonauthoritative

**Implementation / acceptance:** Capabilities/ranks inform controls, server enforces all operations; denied operation safe even if stale UI enabled.

### 12.7 Make authentication expiry recovery preserve unsaved work

**Implementation / acceptance:** Define session-expired UX, preserve edit buffers and gate all remote operations until a valid new session is established.

**Reported issue:** [#169](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/169) — [Editor][P1] Make authentication expiry recovery preserve unsaved work. Issue priority [P1]; reproduce against current revision before implementation.

**Reported context / source:**

HTTP 401 clears the session, pending document requests and cached write policy. MainWindow keeps the active document and base revision while project navigation, document opening and validation are disabled. Signing back in to the same server resumes reads. Writes require a fresh project policy and explicit action.

Source: https://github.com/YoungLionOrganization/JSON-API-Forge/blob/Editor/editor/src/ApiClient.cpp#L650-L670

**Required verification:**

- Expire a session while editing and during read/write operations; verify edits survive and no unsafe mutation is replayed.
- Add focused Qt regression tests; verify Windows, Linux and macOS behavior where relevant.
- Preserve backward compatibility or document migration; pass Editor CI with an isolated PR.

**Verification evidence:** [Editor build 50317706752](https://github.com/YoungLionOrganization/JSON-API-Forge/actions/runs/50317706752) passed on 4c5b74413ad6b400d9228b871878174748ac8bef. The six native Linux, macOS and Windows jobs passed CTest in Release mode. Linux x64 and macOS Intel logs confirm both rows of editor/tests/tst_editor_ui.cpp::expiredSessionPreservesEdits. With a delayed local HTTP 401 the dirty text and base revision survive, navigation stops, login restores reads, and only fresh capabilities restore writes. The server sees one PUT for the interrupted write and zero for the read. This exercises the Qt fixture, not a deployed authentication provider.

## 13.0 Project browser navigation and remote validation

**Priority:** P1. **Ownership / inspect:** editor/src/MainWindow.cpp; editor/src/ApiClient.cpp; editor/src/VisualDesigner.cpp; editor/tests/tst_editor_ui.cpp.

**Contract:** Project/document navigation reflects scoped remote capabilities, stable selection and conditional saves without changing unrelated working buffers.

**Dependencies:** 2–4, 10–12.

### 13.1 Preserve project/document selection

**Implementation / acceptance:** Stable project/path identity, expansion, scroll and dirty state across refresh; missing selected doc visible, no silent switch.

### 13.2 Validate project and document listing

**Implementation / acceptance:** Bound response shapes and categories, server path and capability checks; ignore stale list from previous origin/project.

### 13.3 Qualify remote document save lifecycle

**Implementation / acceptance:** Fetch baseline SHA, edit and save conditional, receive new SHA, validate/reload outcome separately; never equate save with deployed valid runtime.

### 13.4 Handle server-disabled features

**Implementation / acceptance:** Explicit capability banner/retry, unavailable graph/hooks/create/database/collaboration buttons, preserve local authoring.

### 13.5 Provide scoped remote project creation

**Implementation / acceptance:** Explicit server capability and user action, collision and failure diagnostics; no arbitrary server directory operations.

### 13.6 Qualify workspace switching and cancel

**Implementation / acceptance:** Local↔remote/project switch with dirty guard, pending requests and stale results, navigation restored after reconnect.

### 13.7 Preserve editor navigation state when refreshing document lists

**Implementation / acceptance:** Restore selection and expansion by stable relative paths, and explicitly handle deleted items.

**Reported issue:** [#162](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/162) — [Editor][P2] Preserve editor navigation state when refreshing document lists. Issue priority [P2]; reproduce against current revision before implementation.

**Reported context / source:**

populateLocalDocuments clears and reconstructs the tree; selection and expanded groups can be lost on refresh.

Source: https://github.com/YoungLionOrganization/JSON-API-Forge/blob/Editor/editor/src/MainWindow.cpp#L818-L848

**Required verification:**

- Refresh after save and external file changes; verify selection, expansion and current document remain consistent.
- Add focused Qt regression tests; verify Windows, Linux and macOS behavior where relevant.
- Preserve backward compatibility or document migration; pass Editor CI with an isolated PR.

Static-review finding: reproduce and validate before changing behavior. Priority is engineering impact, not CVSS.

## 14.0 Team roles member administration and invitations

**Priority:** P0. **Ownership / inspect:** editor/src/TeamWorkspace.cpp; editor/src/ApiClient.cpp; EDITOR.md; editor/tests/run_server_contract.py.

**Contract:** Roles, rank, memberships and invitations are server-owned; Editor presents effective scope and explicit approved actions, not authority.

**Dependencies:** 10–12; feeds 15–18.

### 14.1 Display member profile and effective scope

**Implementation / acceptance:** Server-supplied profile/rank/capabilities and project membership; do not guess permissions.

### 14.2 Create delegated roles within bounds

**Implementation / acceptance:** Explicit permission allowlist, rank lower than manager, document allow/deny and DB alias/table globs; server validates.

### 14.3 Update memberships transactionally

**Implementation / acceptance:** Replace scoped memberships and active state in one request. Include the selected membership_revision as expected_revision when supplied. Omit it for legacy servers. Show conflicts and denials, refresh after success or HTTP 409 and never replay a conflicting write.

### 14.4 Protect invitation lifecycle

**Implementation / acceptance:** Explicit create/copy, role/project/expiry and one-use nature; no invitation in logs or persisted history.

### 14.5 Qualify Founder restrictions

**Implementation / acceptance:** Immutable Founder and rank/permission constraints, disabled accounts and expired sessions; UI never substitutes server enforcement.

### 14.6 Expose safe audit review

**Implementation / acceptance:** Scoped audit records, request/time/outcome, redacted text and bounded list; no immutable compliance claim.

### 14.7 Protect invitation tokens copied to clipboard

**Implementation / acceptance:** Provide explicit copy action with warning/expiry information, best-effort timed clearing only if clipboard content is unchanged, and no token in logs.

**Reported issue:** [#187](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/187) — [Editor][P2] Protect invitation tokens copied to clipboard. Issue priority [P2]; reproduce against current revision before implementation.

**Reported context / source:**

Invitation tokens are copied to system clipboard; this credential handoff needs explicit user control and a documented exposure window.

Source: https://github.com/YoungLionOrganization/JSON-API-Forge/blob/Editor/editor/src/TeamWorkspace.cpp#L1387-L1387

**Required verification:**

- Copy an invitation, replace clipboard with unrelated content, advance expiry and verify unrelated clipboard is preserved.
- Add focused Qt regression tests; verify Windows, Linux and macOS behavior where relevant.
- Preserve backward compatibility or document migration; pass Editor CI with an isolated PR.

Static-review finding: reproduce and validate before changing behavior. Priority is engineering impact, not CVSS.

## 15.0 Spaces chat notes and collaboration

**Priority:** P1. **Ownership / inspect:** editor/src/TeamWorkspace.cpp; editor/src/ChatView.cpp; editor/src/ApiClient.cpp; editor/tests/tst_editor_ui.cpp.

**Contract:** Spaces, chat and notes bind all visible state to current room/project generation and preserve draft/scroll through bounded refresh.

**Dependencies:** 10–14; 16 for files.

### 15.1 Qualify spaces availability

**Implementation / acceptance:** Always accessible Spaces & calls page with loading/disabled/older-server/denied and retry banners; project scope explicit.

### 15.2 Preserve room identity

**Implementation / acceptance:** Separate messages/notes/attachments/calls per room and project, generation-aware updates, no cross-room late response.

### 15.3 Keep composer pinned and responsive

**Implementation / acceptance:** Send explicit action, bounded text, draft retained on failure and no duplicate automatic send; preserve scroll anchor.

### 15.4 Qualify notes editing

**Implementation / acceptance:** Scoped note identity/revision, explicit save, conflict/denied handling and no silent overwrite.

### 15.5 Validate rich message display

**Implementation / acceptance:** Plain or safely supported formatting, no arbitrary HTML/JS execution, untrusted links explicit and safe.

### 15.6 Bound refresh and background work

**Implementation / acceptance:** Polling only where active/configured, coalesce requests and stop on disconnect; history pages fetched on demand.

### 15.7 Add complete collaboration message history navigation

**Implementation / acceptance:** Implement server-compatible history pagination, stable message identity and preserved scroll anchors; handle expired cursors and room switches.

**Reported issue:** [#186](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/186) — [Editor][P2] Add complete collaboration message history navigation. Issue priority [P2]; reproduce against current revision before implementation.

**Reported context / source:**

TeamWorkspace follows the room-scoped next_cursor only when has_more is true. Older pages prepend unique IDs. Overlapping fresh pages replace their shared suffix. The view pauses polling messages at a gap or when adding a page would exceed 600 rows, and Latest reloads the live page. Missing cursor metadata keeps legacy single-page behavior. HTTP 410 or 422 during pagination reloads the current room.

Source: https://github.com/YoungLionOrganization/JSON-API-Forge/blob/Editor/editor/src/TeamWorkspace.cpp#L734-L742

**Required verification:**

- Populate multiple pages, scroll back, receive new messages and switch rooms; verify no duplicates or cross-room content.
- Add focused Qt regression tests; verify Windows, Linux and macOS behavior where relevant.
- Preserve backward compatibility or document migration; pass Editor CI with an isolated PR.

Static-review finding: reproduce and validate before changing behavior. Priority is engineering impact, not CVSS.

## 16.0 Attachment transfers and local file safety

**Priority:** P0. **Ownership / inspect:** editor/src/ApiClient.cpp; editor/src/TeamWorkspace.cpp; editor/tests/tst_editor_core.cpp; editor/tests/run_server_contract.py.

**Contract:** Attachment transfer is explicit, bounded and atomic at destination; protect source and destination identity, report uncertain remote effect.

**Dependencies:** 2–4, 10–12, 14–15.

### 16.1 Select explicit local file

**Implementation / acceptance:** Regular file, bounded size and identity check; no symlink or arbitrary root traversal; user selects upload scope.

### 16.2 Bound transfer and progress

**Implementation / acceptance:** Stream or bounded snapshot, separate upload/download deadlines and cancel; GUI thread not blocked by large I/O.

### 16.3 Validate download destination

**Implementation / acceptance:** Safe filename, explicit chosen path and overwrite decision; private temp, atomic publish, cleanup on failure.

### 16.4 Verify integrity and outcome

**Implementation / acceptance:** Server content size/hash where available, distinguish interrupted transfer and committed-but-durability-uncertain result; no silent partial file.

### 16.5 Keep attachments scoped

**Implementation / acceptance:** Room/project permissions enforced server-side; no stale upload result after room switch; user owns local saved copy.

### 16.6 Qualify concurrent transfer shutdown

**Implementation / acceptance:** Cancel, late reply, process close, disk full and overwrite race; preserve prior file and no orphan managed temporary data.

## 17.0 Read-only database browser and audit

**Priority:** P0. **Ownership / inspect:** editor/src/TeamWorkspace.cpp; editor/src/ApiClient.cpp; editor/tests/run_server_contract.py.

**Contract:** Database browser and audit are read-only scoped projections, not arbitrary query/admin consoles; bounded typed page and large cell handling.

**Dependencies:** 10–14.

### 17.1 Expose only server-declared resources

**Implementation / acceptance:** Allowed alias/table/fields and project, no arbitrary SQL console or write action; deny response handled.

### 17.2 Validate table and column metadata

**Implementation / acceptance:** Typed rows/columns/null/large value, unsupported value explicit, stable identifiers and untrusted display escaped.

### 17.3 Bound page retrieval and rendering

**Implementation / acceptance:** Page size, row bytes and aggregate response cap; virtualized/lazy values, no full-table download by default.

### 17.4 Preserve ordering and pagination context

**Implementation / acceptance:** Stable server sort/PK cursor where supported, consistent selection and truncation/changed-data notice.

### 17.5 Qualify audit filters and access

**Implementation / acceptance:** Scoped bounded records, time/order and request ID, no secrets; server capability controls visibility.

### 17.6 Test read-only guarantee

**Implementation / acceptance:** Mock and real server fixture with denied table/field, invalid cursor and mutation impossible through browse UI.

### 17.7 Add database browser pagination and stable row identity

**Implementation / acceptance:** Expose supported pagination, ordering and truncation metadata; render large values on demand and retain authorization scope.

**Reported issue:** [#188](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/188) — [Editor][P2] Add database browser pagination and stable row identity. Issue priority [P2]; reproduce against current revision before implementation.

**Reported context / source:**

Database inspection needs bounded page traversal and stable row identification to avoid misreading truncated or changing results.

Source: https://github.com/YoungLionOrganization/JSON-API-Forge/blob/Editor/editor/src/TeamWorkspace.cpp#L1250-L1260

**Required verification:**

- Browse a multi-page fixture with repeated sort values and large cells; verify stable navigation and clear truncation indicators.
- Add focused Qt regression tests; verify Windows, Linux and macOS behavior where relevant.
- Preserve backward compatibility or document migration; pass Editor CI with an isolated PR.

Static-review finding: reproduce and validate before changing behavior. Priority is engineering impact, not CVSS.

## 18.0 Voice video calls and WebEngine lifecycle

**Priority:** P1. **Ownership / inspect:** editor/src/TeamWorkspace.cpp; editor/src/ApiClient.cpp; editor/CMakeLists.txt; EDITOR.md; editor/tests/run_server_contract.py.

**Contract:** Calls use server-authorized ticket, off-record WebEngine or explicit browser fallback; actual signaling/media/permission support qualified separately.

**Dependencies:** 10–12, 14–15.

### 18.1 Use scoped one-time call ticket

**Implementation / acceptance:** Server-authorized room and call ID, URL fragment, same-origin client; ticket not persisted/logged.

### 18.2 Qualify embedded call surface

**Implementation / acceptance:** Off-the-record Qt WebEngine profile, permission prompts and user mic/camera choices, no cross-origin navigation with ticket.

### 18.3 Qualify system browser fallback

**Implementation / acceptance:** No WebEngine kit uses same approved one-time URL, explicit external open and user-visible unavailable state.

### 18.4 Validate call lifecycle

**Implementation / acceptance:** Start/join/end, mute/camera, disconnect/expiry and room switch; pending request canceled safely, no lingering permission or hidden recording.

### 18.5 Distinguish signaling and media capabilities

**Implementation / acceptance:** Current server call revision 2 HTTP signaling; real WebRTC/ICE/TURN and hosting qualification separate; reconcile stale guide claims with main.

### 18.6 Verify physical devices and browser fixture

**Implementation / acceptance:** Two-party contract and denied permissions, camera/mic device behavior, actual NAT/TURN with approved environment; no performance claims from synthetic tests.

### 18.7 Record documented call surface

**Implementation / acceptance:** Keep documentary or historical fact separate from runtime qualification.

**Baseline evidence only:** EDITOR.md describes optional Qt WebEngine and system-browser fallback; actual WebRTC and hosting qualification remains pending.

## 19.0 Template catalog generation and server validation

**Priority:** P1. **Ownership / inspect:** editor/src/TemplateManager.cpp; editor/resources/templates/catalog.json; editor/tests/tst_editor_core.cpp; EDITOR.md.

**Contract:** Templates are versioned data, staged complete local projects and server-contract fixtures; no exampleApps tree merge or false boot guarantee.

**Dependencies:** 2–4, 7–8, 27.

### 19.1 Preserve eight bundled templates

**Implementation / acceptance:** Secure Operations Hub, SaaS Control Plane, Event-Driven Commerce, Analytics Read Model, Forge Plugin Registry, Python Enterprise Gateway, Media Operations, Audited Ledger Workflow.

### 19.2 Validate template parameters

**Implementation / acceptance:** Unique directory/slug/entity/table/path/operation permission names and valid fragments, no unsanitized substitutions or credentials.

### 19.3 Stage manifest fragments graph runbook

**Implementation / acceptance:** Complete disposable project, atomic rename on success, preserve preexisting paths and report failed cleanup.

### 19.4 Align graph and schema versions

**Implementation / acceptance:** Generated graph/config target must use supported server schema and compiler; template metadata does not imply runtime support.

### 19.5 Verify template boot and endpoint smoke

**Implementation / acceptance:** Pinned main in separate temporary directory, validate and boot each template, authorized representative calls and denial fixture.

### 19.6 Keep templates maintainable

**Implementation / acceptance:** Versioned catalog and deterministic generation, documentation and tests updated together; no exampleApps source tree merge.

### 19.7 Validate template catalog schema and version compatibility

**Implementation / acceptance:** Add versioned template schema and validate required fields, supported server compatibility and fragment structure before project creation.

**Reported issue:** [#183](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/183) — [Editor][P2] Validate template catalog schema and version compatibility. Issue priority [P2]; reproduce against current revision before implementation.

**Reported context / source:**

Template definitions can drift from server schema or Editor version, causing generated projects to fail later.

Source: https://github.com/YoungLionOrganization/JSON-API-Forge/blob/Editor/editor/src/TemplateManager.cpp#L71-L114

**Required verification:**

- Load malformed and version-mismatched catalog fixtures and verify templates fail safely with actionable diagnostics.
- Add focused Qt regression tests; verify Windows, Linux and macOS behavior where relevant.
- Preserve backward compatibility or document migration; pass Editor CI with an isolated PR.

Static-review finding: reproduce and validate before changing behavior. Priority is engineering impact, not CVSS.

### 19.8 Make template generation rollback and collision handling explicit

**Implementation / acceptance:** Stage complete generated workspace, reject collisions and atomically publish or safely roll back; report cleanup failures.

**Reported issue:** [#184](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/184) — [Editor][P2] Make template generation rollback and collision handling explicit. Issue priority [P2]; reproduce against current revision before implementation.

**Reported context / source:**

Project generation writes multiple artifacts; creation must preserve existing paths and avoid leaving partial output on failure.

Source: https://github.com/YoungLionOrganization/JSON-API-Forge/blob/Editor/editor/src/TemplateManager.cpp#L115-L330

**Required verification:**

- Inject filesystem failure during template generation and preexisting directory collision; verify existing files remain unchanged.
- Add focused Qt regression tests; verify Windows, Linux and macOS behavior where relevant.
- Preserve backward compatibility or document migration; pass Editor CI with an isolated PR.

Static-review finding: reproduce and validate before changing behavior. Priority is engineering impact, not CVSS.

### 19.9 Add reproducible template server contract fixtures

**Implementation / acceptance:** Generate every bundled template in CI, validate and boot it in a temporary server, then smoke-test advertised endpoints.

**Reported issue:** [#185](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/185) — [Editor][P2] Add reproducible template server contract fixtures. Issue priority [P2]; reproduce against current revision before implementation.

**Reported context / source:**

Bundled templates are user-visible starting points and must generate configurations that boot and expose expected routes on supported server versions.

Source: https://github.com/YoungLionOrganization/JSON-API-Forge/blob/Editor/editor/resources/templates/catalog.json

**Required verification:**

- Each template passes schema validation, startup and representative endpoint tests; failing templates block release.
- Add focused Qt regression tests; verify Windows, Linux and macOS behavior where relevant.
- Preserve backward compatibility or document migration; pass Editor CI with an isolated PR.

Static-review finding: reproduce and validate before changing behavior. Priority is engineering impact, not CVSS.

### 19.10 Record template catalog scope

**Implementation / acceptance:** Keep documentary or historical fact separate from runtime qualification.

**Baseline evidence only:** EDITOR.md lists eight bundled template families; actual boot smoke remains pending.

## 20.0 Native plugin SDK and host contract

**Priority:** P0. **Ownership / inspect:** editor/include/forgeeditor/IEditorPlugin.hpp; editor/src/PluginManager.cpp; editor/plugins/README.md.

**Contract:** Plugin API v2 exposes reviewed native host contributions; validate actual binary ABI and disclose in-process user authority.

**Dependencies:** 1, 3, 7; feeds 21–23.

### 20.1 Document existing API v2

**Implementation / acceptance:** PluginApiVersion=2 and IID dev.jsonapiforge.EditorPlugin/2.0; host palette/node/action/dock/status hooks, not sandbox.

### 20.2 Validate manifest and native identity

**Implementation / acceptance:** Reverse-domain ID, SemVer, apiVersion, library relative path, digest and permissions bounds; reject mismatched identity before initialize.

### 20.3 Separate advisory and enforceable permissions

**Implementation / acceptance:** Native in-process code runs with desktop authority; consent and actual risk explicit, no false capability sandbox.

### 20.4 Define host contribution ownership

**Implementation / acceptance:** Track registered actions/docks/palette/node types and object lifetime per plugin, cleanup during shutdown without dangling references.

### 20.5 Qualify ABI compatibility

**Implementation / acceptance:** OS/arch/Qt/compiler/build runtime and API version; preflight metadata before loading, clear diagnostics and versioned migration.

### 20.6 Maintain minimal SDK examples

**Implementation / acceptance:** Reviewed fixtures, initialize/shutdown and failure paths, no dependency on server internals or unstable UI internals.

### 20.7 Make native plugin ABI compatibility checks actionable

**Implementation / acceptance:** Define and validate supported platform/architecture/Qt ABI metadata before activation, with clear compatibility diagnostics.

**Reported issue:** [#178](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/178) — [Editor][P2] Make native plugin ABI compatibility checks actionable. Issue priority [P2]; reproduce against current revision before implementation.

**Reported context / source:**

Plugin API version alone cannot establish binary compatibility across Qt versions, toolchains, architectures and build configurations.

Source: https://github.com/YoungLionOrganization/JSON-API-Forge/blob/Editor/editor/include/forgeeditor/IEditorPlugin.hpp

**Required verification:**

- Try compatible and mismatched fixture metadata across supported builds; verify incompatible packages are not loaded.
- Add focused Qt regression tests; verify Windows, Linux and macOS behavior where relevant.
- Preserve backward compatibility or document migration; pass Editor CI with an isolated PR.

Static-review finding: reproduce and validate before changing behavior. Priority is engineering impact, not CVSS.

### 20.8 Clarify native plugin permissions and trust boundaries

**Implementation / acceptance:** Document enforceable versus advisory permissions, show publisher and requested capabilities in enable confirmation, and make high-risk consent explicit.

**Reported issue:** [#179](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/179) — [Editor][P1] Clarify native plugin permissions and trust boundaries. Issue priority [P1]; reproduce against current revision before implementation.

**Reported context / source:**

Native plugins execute in the process; manifest permissions must not imply sandbox enforcement if they are descriptive only.

Source: https://github.com/YoungLionOrganization/JSON-API-Forge/blob/Editor/editor/plugins/README.md

**Required verification:**

- Review enable UI for an unsigned native fixture; verify users see the actual trust model and can refuse activation.
- Add focused Qt regression tests; verify Windows, Linux and macOS behavior where relevant.
- Preserve backward compatibility or document migration; pass Editor CI with an isolated PR.

**Verification evidence:** At `13cd2cd3a7836f6f46ce9ae57cc5ecfc1ded523d` on Debian 13 x86_64, Qt 6.8.2 offscreen, `ctest --test-dir ../scratch/qtbuild --output-on-failure` passed both suites. In `editor/tests/tst_editor_ui.cpp`, nativePluginConsent used inert unsigned library bytes. MainWindow displayed the unverified publisher claim as plain text, the advisory permission name, ID and digest. Approval stayed disabled until acknowledgement. Cancel left the selection unchanged. This tests the consent UI, not publisher identity. [Editor CI](https://github.com/YoungLionOrganization/JSON-API-Forge/actions/runs/53259321067) and [CodeQL](https://github.com/YoungLionOrganization/JSON-API-Forge/actions/runs/53259321155) passed.

### 20.9 Record plugin API v2 header

**Implementation / acceptance:** Keep documentary or historical fact separate from runtime qualification.

**Baseline evidence only:** editor/include/forgeeditor/IEditorPlugin.hpp declares API v2 and IID /2.0.

## 21.0 Plugin installation archive integrity and portability

**Priority:** P0. **Ownership / inspect:** editor/src/PluginManager.cpp; editor/src/SafeZipReader.cpp; editor/tests/ZipFixtureWriter.hpp; editor/tests/tst_editor_core.cpp.

**Contract:** SafeZipReader and installer own bounded untrusted archive extraction and digest checks; explicit publisher trust and transactional upgrade are distinct.

**Dependencies:** 2, 20; feeds 22.

### 21.1 Preserve archive limits

**Implementation / acceptance:** At most 256 entries, 64 MiB archive/file, 128 MiB extracted per current docs; ratio and CRC checked, reject unsupported encryption/format.

### 21.2 Confine extraction to managed root

**Implementation / acceptance:** Canonical paths, portable case-unique names, regular file/dir only, no symlink/junction/traversal/absolute path.

### 21.3 Verify package and binary digest

**Implementation / acceptance:** SHA-256 of exact native library and validated manifest; independent publisher signature/trust separate from hash integrity.

### 21.4 Stage package before publication

**Implementation / acceptance:** Extract private staging directory and validate all records, atomic commit with rollback; no enablement on import.

### 21.5 Keep plugin upgrade explicit

**Implementation / acceptance:** Retain previous working version and recovery on failure/crash, no silent downgrade or replacement of unrelated user data.

### 21.6 Bound archive work and cancellation

**Implementation / acceptance:** Worker off GUI where suitable, owned stage/cleanup and progress; cancellation never activates partial package.

### 21.7 Qualify malformed and cross-platform fixtures

**Implementation / acceptance:** Zip parser fuzz/sanitizers, CRC, duplicate paths, compression limits, Windows reserved/case/Unicode issues, no unsafe filesystem side effects.

### 21.8 Verify independent plugin publisher authenticity

**Implementation / acceptance:** Introduce optional signed plugin manifest verification with pinned publisher keys and clear trust/revocation policy; require explicit consent for unsigned local packages.

**Reported issue:** [#174](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/174) — [Editor][P1] Verify independent plugin publisher authenticity. Issue priority [P1]; reproduce against current revision before implementation.

**Reported context / source:**

Package hash integrity alone does not establish that a publisher is authorized when catalog metadata is not independently trusted.

Source: https://github.com/YoungLionOrganization/JSON-API-Forge/blob/Editor/editor/src/PluginManager.cpp#L255-L493

**Required verification:**

- Accept a correctly signed package from a configured publisher and reject altered, unknown-key and revoked-key packages.
- Add focused Qt regression tests; verify Windows, Linux and macOS behavior where relevant.
- Preserve backward compatibility or document migration; pass Editor CI with an isolated PR.

Static-review finding: reproduce and validate before changing behavior. Priority is engineering impact, not CVSS.

### 21.9 Make plugin upgrades transactional with rollback

**Implementation / acceptance:** Stage and validate an upgrade before activation, retain last known working version and provide rollback without deleting user data.

**Reported issue:** [#175](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/175) — [Editor][P1] Make plugin upgrades transactional with rollback. Issue priority [P1]; reproduce against current revision before implementation.

**Reported context / source:**

Native plugin upgrades need an explicit recovery contract for failed extraction, incompatible versions and process interruption.

Source: https://github.com/YoungLionOrganization/JSON-API-Forge/blob/Editor/editor/src/PluginManager.cpp#L255-L493

**Required verification:**

- Interrupt an upgrade at extraction and activation stages; verify old plugin remains usable or rollback is offered.
- Add focused Qt regression tests; verify Windows, Linux and macOS behavior where relevant.
- Preserve backward compatibility or document migration; pass Editor CI with an isolated PR.

Static-review finding: reproduce and validate before changing behavior. Priority is engineering impact, not CVSS.

### 21.10 Fuzz ZIP parsing and decompression boundaries

**Implementation / acceptance:** Add libFuzzer or equivalent harness with sanitizer CI and a corpus of bounded malformed archive fixtures.

**Reported issue:** [#180](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/180) — [Editor][P1] Fuzz ZIP parsing and decompression boundaries. Issue priority [P1]; reproduce against current revision before implementation.

**Reported context / source:**

Custom ZIP parsing and embedded decompression handle untrusted binary input; malformed combinations need continuous memory-safety verification.

Source: https://github.com/YoungLionOrganization/JSON-API-Forge/blob/Editor/editor/src/SafeZipReader.cpp#L74-L233

**Required verification:**

- Run the harness under ASan/UBSan and verify regression corpus produces bounded rejection with no crashes.
- Add focused Qt regression tests; verify Windows, Linux and macOS behavior where relevant.
- Preserve backward compatibility or document migration; pass Editor CI with an isolated PR.

Static-review finding: reproduce and validate before changing behavior. Priority is engineering impact, not CVSS.

### 21.11 Test plugin installation portability of filenames

**Implementation / acceptance:** Define portable path policy and test case folding, reserved device names and Unicode normalization collisions before installation.

**Reported issue:** [#181](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/181) — [Editor][P2] Test plugin installation portability of filenames. Issue priority [P2]; reproduce against current revision before implementation.

**Reported context / source:**

Cross-platform extraction must account for filesystem-specific identity and filename normalization, not only ZIP metadata validity.

Source: https://github.com/YoungLionOrganization/JSON-API-Forge/blob/Editor/editor/src/SafeZipReader.cpp#L74-L204

**Required verification:**

- Import portable and conflicting-name fixtures on Windows/Linux/macOS and verify no unintended replacement.
- Add focused Qt regression tests; verify Windows, Linux and macOS behavior where relevant.
- Preserve backward compatibility or document migration; pass Editor CI with an isolated PR.

Static-review finding: reproduce and validate before changing behavior. Priority is engineering impact, not CVSS.

### 21.12 Bound plugin archive import UI latency

**Implementation / acceptance:** Move eligible work off the GUI thread with progress, cancellation and atomic cleanup while respecting QObject thread affinity.

**Reported issue:** [#182](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/182) — [Editor][P2] Bound plugin archive import UI latency. Issue priority [P2]; reproduce against current revision before implementation.

**Reported context / source:**

Archive validation, digest checks and extraction may be expensive at the allowed package limits; interactive responsiveness requires explicit testing.

Source: https://github.com/YoungLionOrganization/JSON-API-Forge/blob/Editor/editor/src/PluginManager.cpp#L255-L493

**Required verification:**

- Import a maximum-size valid fixture and cancel mid-operation; verify responsive UI and no partial installation.
- Add focused Qt regression tests; verify Windows, Linux and macOS behavior where relevant.
- Preserve backward compatibility or document migration; pass Editor CI with an isolated PR.

Static-review finding: reproduce and validate before changing behavior. Priority is engineering impact, not CVSS.

## 22.0 Plugin activation safe mode and unload lifecycle

**Priority:** P0. **Ownership / inspect:** editor/src/PluginManager.cpp; editor/src/MainWindow.cpp; editor/src/main.cpp; editor/tests/tst_editor_core.cpp.

**Contract:** Discovery/import do not execute code; activation, contribution lifetime, shutdown and recovery are explicitly owned and safe mode remains available.

**Dependencies:** 20, 21.

### 22.1 Require explicit per-ID enablement

**Implementation / acceptance:** Discovery/import not execution; show identity/version/publisher/digest/permissions before enable; no automatic enable of upgrade.

**Verification evidence:** At `13cd2cd3a7836f6f46ce9ae57cc5ecfc1ded523d` on Debian 13 x86_64, Qt 6.8.2 offscreen, `ctest --test-dir ../scratch/qtbuild --output-on-failure` passed both suites. The nativePluginConsent test exercised MainWindow and PluginManager. Saving an unchanged approved manifest did not prompt twice. Changing its version or removing the stored approval blocked loading until review. This assumes a trusted local settings and library directory. [Editor CI](https://github.com/YoungLionOrganization/JSON-API-Forge/actions/runs/53259321067) and [CodeQL](https://github.com/YoungLionOrganization/JSON-API-Forge/actions/runs/53259321155) passed.

### 22.2 Track initialization phases

**Implementation / acceptance:** Load, identity/ABI verification, initialize and register contributions; failure rollback and actionable status.

### 22.3 Protect startup recovery

**Implementation / acceptance:** Record last attempted plugin and phase without secrets, safe no-plugin startup, preserve project data and explicit re-enable.

**Verification evidence:** At `13cd2cd3a7836f6f46ce9ae57cc5ecfc1ded523d` on Debian 13 x86_64, Qt 6.8.2 offscreen, `ctest --test-dir ../scratch/qtbuild --output-on-failure` passed both suites. In nativePluginRecovery, `editor/tests/failing_plugin.cpp` entered initialize and returned failure. PluginManager preserved the ID and phase. The next MainWindow skipped loading on startup and reload, preserved the original file and left edits dirty. Saving an empty selection cleared recovery. This fixture uses controlled failure, not a process crash. [Editor CI](https://github.com/YoungLionOrganization/JSON-API-Forge/actions/runs/53259321067) and [CodeQL](https://github.com/YoungLionOrganization/JSON-API-Forge/actions/runs/53259321155) passed.

### 22.4 Define shutdown ordering

**Implementation / acceptance:** Deactivate UI contributions, destroy plugin-owned references before shutdown/unload; report failure/restart-required and no duplicate active instance.

### 22.5 Qualify native failure limitations

**Implementation / acceptance:** In-process crash/hang cannot be contained by try/catch; optional future separate host only for feasible contribution types.

### 22.6 Maintain disable/uninstall and cleanup

**Implementation / acceptance:** Remove only managed inactive package and explicit user selection; preserve rollback and unrelated files.

### 22.7 Handle native plugin unload failures explicitly

**Implementation / acceptance:** Track unload outcomes and plugin-owned UI objects, require restart if safe unload is impossible, and avoid marking failed unload as complete.

**Reported issue:** [#176](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/176) — [Editor][P2] Handle native plugin unload failures explicitly. Issue priority [P2]; reproduce against current revision before implementation.

**Reported context / source:**

unloadAll calls QPluginLoader::unload without checking its return value; plugin code may remain resident when reload is attempted.

Source: https://github.com/YoungLionOrganization/JSON-API-Forge/blob/Editor/editor/src/PluginManager.cpp#L534-L545

**Required verification:**

- Use test plugin with retained object reference; verify failed unload is surfaced and no duplicate active instance is created.
- Add focused Qt regression tests; verify Windows, Linux and macOS behavior where relevant.
- Preserve backward compatibility or document migration; pass Editor CI with an isolated PR.

Static-review finding: reproduce and validate before changing behavior. Priority is engineering impact, not CVSS.

### 22.8 Provide safe mode for native plugin startup failures

**Implementation / acceptance:** Record startup phase and last attempted plugin, offer a no-plugins safe-mode launch and explicit re-enable workflow.

**Reported issue:** [#177](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/177) — [Editor][P1] Provide safe mode for native plugin startup failures. Issue priority [P1]; reproduce against current revision before implementation.

**Reported context / source:**

Plugins initialize inside the editor process; a crashing or hanging native extension can prevent normal startup.

Source: https://github.com/YoungLionOrganization/JSON-API-Forge/blob/Editor/editor/src/PluginManager.cpp#L494-L532

**Required verification:**

- Launch with a failing fixture plugin; verify next startup can open the editor without loading it and preserve project data.
- Add focused Qt regression tests; verify Windows, Linux and macOS behavior where relevant.
- Preserve backward compatibility or document migration; pass Editor CI with an isolated PR.

**Verification evidence:** At `13cd2cd3a7836f6f46ce9ae57cc5ecfc1ded523d` on Debian 13 x86_64, Qt 6.8.2 offscreen, `ctest --test-dir ../scratch/qtbuild --output-on-failure` passed both suites. The nativePluginRecovery fixture exercised explicit safe mode and recovery after failed native initialization. A staged `cmake --install` excluded the test module. The installed binary accepted `--no-plugins --screenshot` and produced an offscreen PNG. A crash after completed initialization can require manual safe mode. Clean-machine installers remain separate. [Editor CI](https://github.com/YoungLionOrganization/JSON-API-Forge/actions/runs/53259321067) and [CodeQL](https://github.com/YoungLionOrganization/JSON-API-Forge/actions/runs/53259321155) passed.

## 23.0 Forge-backed plugin catalog client

**Priority:** P1. **Ownership / inspect:** editor/src/PluginCatalogClient.cpp; editor/src/PluginManager.cpp; editor/plugins/README.md.

**Contract:** Forge catalog is bounded reviewed metadata, not an automatic installer; stale response, origin and publisher trust managed separately.

**Dependencies:** 10, 11, 20–22.

### 23.1 Preserve catalog as metadata source

**Implementation / acceptance:** Normal Forge resource /api/<project>/v1/<resource>, bounded validated plugin metadata; no direct hidden installer or arbitrary code fetch.

### 23.2 Validate catalog origin and package URLs

**Implementation / acceptance:** HTTPS package URL, expected ID/version/digest/permission fields, no credentials/cross-origin token leak.

### 23.3 Bound response and page policy

**Implementation / acceptance:** Current cap 100 items, add server-compatible pagination only with total/page/time ceilings and duplicate handling.

### 23.4 Separate catalog from publisher trust

**Implementation / acceptance:** Metadata record and digest not proof of publisher authorization; signed manifests/pinned trust future contract with explicit consent.

### 23.5 Qualify refresh lifecycle

**Implementation / acceptance:** Cancel superseded origin requests, one terminal outcome on TLS/abort/finished, preserve previous trusted results and no stale UI.

### 23.6 Provide detailed compatibility display

**Implementation / acceptance:** Publisher/version/ABI/platform/license/permissions and package digest, explicit reviewed URL copy, no silent download/execute.

### 23.7 Make plugin catalog fetch generation-aware

**Implementation / acceptance:** Assign request generation and origin identity, cancel superseded requests and suppress stale result/error signals.

**Reported issue:** [#171](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/171) — [Editor][P2] Make plugin catalog fetch generation-aware. Issue priority [P2]; reproduce against current revision before implementation.

**Reported context / source:**

Catalog fetches dispatch results without a visible per-request identity in this path; switching catalog origin while requests overlap needs stale-response protection.

Source: https://github.com/YoungLionOrganization/JSON-API-Forge/blob/Editor/editor/src/PluginCatalogClient.cpp#L123-L193

**Required verification:**

- Delay catalog A, switch to catalog B and finish A last; verify only B can update the active UI.
- Add focused Qt regression tests; verify Windows, Linux and macOS behavior where relevant.
- Preserve backward compatibility or document migration; pass Editor CI with an isolated PR.

Static-review finding: reproduce and validate before changing behavior. Priority is engineering impact, not CVSS.

### 23.8 Guarantee one terminal outcome per catalog request

**Implementation / acceptance:** Centralize terminal signal delivery and cleanup so every request produces exactly one outcome, including TLS failure and cancellation.

**Reported issue:** [#172](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/172) — [Editor][P2] Guarantee one terminal outcome per catalog request. Issue priority [P2]; reproduce against current revision before implementation.

**Reported context / source:**

TLS error callback emits requestFailed and aborts; finished handler can subsequently emit another failure.

Source: https://github.com/YoungLionOrganization/JSON-API-Forge/blob/Editor/editor/src/PluginCatalogClient.cpp#L155-L192

**Required verification:**

- Simulate TLS rejection followed by finished; count signals and verify a single failure and reply deletion.
- Add focused Qt regression tests; verify Windows, Linux and macOS behavior where relevant.
- Preserve backward compatibility or document migration; pass Editor CI with an isolated PR.

Static-review finding: reproduce and validate before changing behavior. Priority is engineering impact, not CVSS.

### 23.9 Add catalog pagination and bounded refresh policy

**Implementation / acceptance:** Implement bounded server-compatible pagination with stable plugin/version deduplication, total cap and cancellation.

**Reported issue:** [#173](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/173) — [Editor][P2] Add catalog pagination and bounded refresh policy. Issue priority [P2]; reproduce against current revision before implementation.

**Reported context / source:**

Catalog validation rejects more than 100 items; larger registries require controlled pagination instead of increasing one unbounded response.

Source: https://github.com/YoungLionOrganization/JSON-API-Forge/blob/Editor/editor/src/PluginCatalogClient.cpp#L80-L118

**Required verification:**

- Load a multi-page catalog with repeated entries and malformed continuation; verify bounded correct results.
- Add focused Qt regression tests; verify Windows, Linux and macOS behavior where relevant.
- Preserve backward compatibility or document migration; pass Editor CI with an isolated PR.

Static-review finding: reproduce and validate before changing behavior. Priority is engineering impact, not CVSS.

## 24.0 Python SDK panel and generated examples

**Priority:** P1. **Ownership / inspect:** editor/src/PythonSdkPanel.cpp; editor/src/ApiClient.cpp; EDITOR.md; editor/tests/tst_editor_core.cpp.

**Contract:** Python SDK panel generates secret-safe versioned snippets and runs bounded optional interpreter checks, never owns SDK runtime.

**Dependencies:** 10, 11; pinned SDK contract 27.

### 24.1 Generate typed sync/async snippets

**Implementation / acceptance:** ForgeClient/AsyncForgeClient, bounded pagination/retry, endpoint and method shape matching pinned SDK.

### 24.2 Generate enterprise routing safely

**Implementation / acceptance:** Explicit endpoints, timeout and safe mutation replay constraints; no cluster failover promise without shared idempotency contract.

### 24.3 Generate optional YoungLion/DDM snippets

**Implementation / acceptance:** Lazy extras and supported conversion types, preserve null/array/scalar semantics; no mandatory SDK dependency in Editor.

### 24.4 Keep secrets outside generated code

**Implementation / acceptance:** Named env var for API key, no actual password/session/token copied, redact diagnostics.

### 24.5 Execute interpreter without shell

**Implementation / acceptance:** Explicit selected Python, fixed argv, bounded timeout/output and process cleanup; no arbitrary user code execution through check.

### 24.6 Qualify installed SDK checks

**Implementation / acceptance:** Check import/version/capabilities and bounded health request to approved endpoint; generate all modes and compile/execute safe fixture against pinned package.

### 24.7 Align local HTTP policy

**Implementation / acceptance:** Visible loopback-only opt-in passed consistently to generated constructor; HTTPS default, reject remote insecure endpoint.

### 24.8 Bound Python subprocess output during SDK checks

**Implementation / acceptance:** Consume stdout/stderr incrementally into bounded buffers and stop or truncate safely at a configured limit; retain timeout and error handling.

**Reported issue:** [#189](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/189) — [Editor][P2] Bound Python subprocess output during SDK checks. Issue priority [P2]; reproduce against current revision before implementation.

**Reported context / source:**

QProcess output is read and truncated only after process exit; verbose child output can accumulate before that point.

Source: https://github.com/YoungLionOrganization/JSON-API-Forge/blob/Editor/editor/src/PythonSdkPanel.cpp#L294-L340

**Required verification:**

- Run a fixture producing excessive output and a hanging fixture; verify bounded memory, usable diagnostics and cleanup.
- Add focused Qt regression tests; verify Windows, Linux and macOS behavior where relevant.
- Preserve backward compatibility or document migration; pass Editor CI with an isolated PR.

Static-review finding: reproduce and validate before changing behavior. Priority is engineering impact, not CVSS.

**Verification evidence:** Partial for 24.8. On Debian 13 x86_64, Qt 6.8.2 offscreen, the new `forge_editor_tests pythonSdkCheckLimits` failed at eb5c37839fa904b664c40129b07a1768f80846c0. A shell fixture writing a diagnostic plus 65,536 bytes to stderr then sleeping remained active after five seconds. Panel teardown crashed during child cleanup. In `editor/src/PythonSdkPanel.cpp` each check now retains up to 4,096 merged bytes, stops on overflow, renders plain text and associates the timeout with that child. The fixture passed for the exact limit, overflow, a hanging child, reuse and closing during execution. Windows, macOS, peak RSS and installed SDK checks remain pending.

### 24.9 Align generated Python snippets with endpoint security settings

**Implementation / acceptance:** Use one policy for endpoint validation and generation, require explicit opt-in for insecure HTTP, and test each generated mode against installed SDK.

**Reported issue:** [#190](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/190) — [Editor][P2] Align generated Python snippets with endpoint security settings. Issue priority [P2]; reproduce against current revision before implementation.

**Reported context / source:**

Snippet validation accepts insecure HTTP endpoints while generated constructors may still enforce HTTPS defaults; generated code must reflect explicit user intent.

Source: https://github.com/YoungLionOrganization/JSON-API-Forge/blob/Editor/editor/src/PythonSdkPanel.cpp#L134-L239

**Required verification:**

- Generate snippets for HTTPS and explicitly allowed local HTTP in all modes; verify they parse and execute against controlled fixtures.
- Add focused Qt regression tests; verify Windows, Linux and macOS behavior where relevant.
- Preserve backward compatibility or document migration; pass Editor CI with an isolated PR.

Static-review finding: reproduce and validate before changing behavior. Priority is engineering impact, not CVSS.

## 25.0 Design system accessibility and settings

**Priority:** P1. **Ownership / inspect:** editor/resources/styles/dark.qss; editor/src/UiSizing.hpp; editor/src/EditorSettings.cpp; editor/src/MainWindow.cpp; editor/tests/tst_editor_ui.cpp.

**Contract:** Amber Gold/Graphite design, native settings and accessible keyboard/visual behavior apply across all modes; unfinished choices not exposed as working.

**Dependencies:** 1, 5–9, 13–18.

### 25.1 Preserve Amber Gold and Graphite Gray

**Implementation / acceptance:** Semantic color roles and native Qt Widgets, original icon vs transparent in-app mark; avoid generic redesign.

### 25.2 Qualify responsive shell

**Implementation / acceptance:** Sidebar animation and document workspace, docks, inspectors, settings and long text, minimum size and high DPI; preserve navigation and focus.

### 25.3 Plan complete Light/Dark/System support

**Implementation / acceptance:** Current dark QSS baseline; proposed full light/system palettes only when complete and tested, no unfinished theme selector.

### 25.4 Plan localization pipeline

**Implementation / acceptance:** Stable tr() keys, catalogs and runtime selection/fallback, dynamic text and accessibility; do not translate machine identifiers. **Verification evidence:** Partial at 587a900 plus editor/src/DocumentCodec.cpp and MainWindow.cpp. On Linux Qt 6.8.2, projectPublication in tst_editor_core.cpp failed before and passed after routing project creation errors through Qt translation. Catalogs and runtime language selection remain open.

### 25.5 Qualify bounded settings

**Implementation / acceptance:** Timeouts/retry/max response, history, discard/layout, pan/zoom; clamp input and persist only nonsecret values.

### 25.6 Qualify keyboard and reduced motion

**Implementation / acceptance:** Shortcuts, focus, accessible labels, tab order, contrast and reduced animation; no mouse-only graph functions without alternative.

### 25.7 Maintain consistent error/loading states

**Implementation / acceptance:** Actionable status, unavailable capabilities and retry, no fake content or destructive hidden action.

## 26.0 Performance resource ownership and responsiveness

**Priority:** P1. **Ownership / inspect:** editor/src/MainWindow.cpp; editor/src/VisualDesigner.cpp; editor/src/NodeGraphEditor.cpp; editor/src/ApiClient.cpp; editor/src/SafeZipReader.cpp.

**Contract:** Resource lifetime follows document/session/plugin ownership; measure actual GUI responsiveness and unload only inactive optional resources.

**Dependencies:** All UI/network groups.

### 26.1 Establish workload and metrics

**Implementation / acceptance:** Large JSON/graph/tree, 100-item catalog and maximum approved archive, concurrent transfers, cold/warm startup; event-loop/frame time/RSS and latency.

### 26.2 Offload bounded eligible work

**Implementation / acceptance:** Parser/validation/ZIP/digest/file/SDK child I/O off GUI where ownership permits; queued results and cancel/generation guards.

### 26.3 Lazy load optional modules

**Implementation / acceptance:** Open team/calls/catalog/SDK views on demand, avoid WebEngine startup when not used, preserve dirty docs and required session state.

### 26.4 Unload inactive resources

**Implementation / acceptance:** Release cached scene/large buffers and hidden call views safely, no unload active plugin code or unsaved state; cap cache/history bytes.

### 26.5 Use adaptive selection only after profiling

**Implementation / acceptance:** Offloading/unloading/lazy/combined chosen by device/workload and explicit user preferences; deterministic safe fallback.

### 26.6 Bound request and task queues

**Implementation / acceptance:** Aggregate response buffers, worker concurrency, pending tasks and cancellation; prevent memory growth from slow endpoint.

### 26.7 Measure native performance separately

**Implementation / acceptance:** Arch/CachyOS primary hands-on, actual Windows/macOS kits and WebEngine resources; report evidence not theoretical gain.

### 26.8 Record native request worker declaration

**Implementation / acceptance:** Keep documentary or historical fact separate from runtime qualification.

**Baseline evidence only:** editor/src/ApiClient.hpp declares QThreadPool and shared ownership primitives; no actual GUI performance improvement is certified.

## 27.0 Cross-platform build tests and server contract

**Priority:** P0. **Ownership / inspect:** CMakeLists.txt; editor/CMakeLists.txt; editor/tests; .github/workflows/editor-build.yml; .github/workflows/editor-codeql.yml.

**Contract:** Native tests and separate pinned main/SDK contracts distinguish Qt offscreen, actual server, real desktop and install evidence; branch ownership remains strict.

**Dependencies:** All relevant groups; gates 28–29.

### 27.1 Qualify clean C++20 build

**Implementation / acceptance:** CMake out of tree, warnings-as-errors, Qt 6.4 minimum where configured, Qt Creator presets and target-specific dependencies.

### 27.2 Maintain core and UI tests

**Implementation / acceptance:** Document codec, graph, visual/undo, ApiClient, ZIP/plugin and TeamWorkspace; Qt offscreen fixtures plus real native UI where necessary.

### 27.3 Run pinned main server contract

**Implementation / acceptance:** Separate checkout at reviewed c1fa3cd6aaa6010fa49301638463dbfc789deac2, actual local disposable server and Qt test binary; no production credentials.

### 27.4 Qualify six native build targets

**Implementation / acceptance:** Linux/Windows/macOS x64/ARM64 configured matrix, report skipped or missing kits; no build equals clean installation claim.

### 27.5 Maintain sanitizers and CodeQL

**Implementation / acceptance:** ASan/UBSan for parser/ZIP where supported, warnings and CodeQL, immutable action SHAs and reviewed dependencies.

### 27.6 Verify ownership and manifest

**Implementation / acceptance:** No framework/json_api_forge/example-apps/root tests/docs source leak; scripts allowlist unchanged; hash manifest updated with docs and tests.

### 27.7 Record historical build evidence

**Implementation / acceptance:** Editor build #34 and CodeQL #34 successful on audit SHA; no current execution claimed.

**Baseline evidence only:** Editor build #34 and CodeQL #34 succeeded at audit SHA; no fresh run.

## 28.0 Installer portable packages and upgrade integrity

**Priority:** P0. **Ownership / inspect:** editor/packaging/qtifw; editor/packaging/linux; editor/packaging/windows; editor/packaging/validate-release.py; QT-CREATOR-BUILD-GUIDE.md.

**Contract:** Installer and portable package staging preserve user data across clean install, update and uninstall; binary structure and real installation differ.

**Dependencies:** 27; gates 29.

### 28.1 Qualify Linux portable runtime

**Implementation / acceptance:** Bundle correct Qt/plugins and launcher, actual distro/arch dependency check, no arbitrary LD_LIBRARY_PATH contamination; clean user-level install.

### 28.2 Qualify Linux QtIFW tools

**Implementation / acceptance:** binarycreator compatibility including historical ARM64 libtiff issue, explicit tool checks and portable fallback; verify actual setup.run.

**Verification evidence:** Partial for 28.2 and 28.4. At 93c1989d21d02a5f79fc0431073601cf8120a9ae the official_releases directory returned HTTP 404 (Editor build 49164520900). On Linux x86_64, for each Linux x64/ARM64 RUN and macOS x64 DMG in .github/workflows/editor-build.yml, `curl -fsSL --proto '=https' --proto-redir '=https' "https://download.qt.io/archive/qt-installer-framework/4.8.1/$package" -o "$package"` followed by `sha256sum "$package"` matched all three original matrix digests. Native installations and upgrades remain unverified.

**Verification evidence:** Partial for 28.2. At 33105bda55e9ffc4455906ed432840b2e8cb71d6, Linux ARM64 job 151254568083 failed during Qt IFW installation with exit 22. The specific HTTP status was unavailable. On Debian x86_64 the FAU mirror listed by Qt delivered the ARM64 RUN with the pinned matrix SHA-256 (curl -fsSL and sha256sum). The download helper tries FAU only on HTTP failure. Both platforms still verify the digest before use. Run `python -m unittest discover -s editor/tests -p test_packaging.py` for simulated primary success, fallback success, repeated HTTP failure and TLS rejection. Native qualification remains pending. Correction at ee10627, ARM64 job 152847186066 completed Qt installation before HTTP 404 during compatibility setup. In editor/packaging/qtifw/prepare-linux-tools.sh the former libtiff5 4.3.0-6ubuntu0.13 pin was absent from the Ubuntu ports index. The 4.3.0-6ubuntu0.15 filename and SHA-256 matched jammy-security main binary-arm64 Packages.xz. On Linux x86_64, dpkg-deb extraction and readelf confirmed AArch64 libtiff.so.5 and libwebp.so.6. Hosted execution remains pending.

### 28.3 Qualify Windows installer

**Implementation / acceptance:** Inno/QtIFW configured target, architecture and prerequisites, correct icon/shortcuts/uninstall, no unintended privilege escalation.

### 28.4 Qualify macOS DMG and runtime

**Implementation / acceptance:** Intel/Apple Silicon bundle, attach/detach cleanup and Resource busy regression, actual launch and signing/notarization status.

### 28.5 Preserve installer visual design

**Implementation / acceptance:** No huge wizard logo/banner, bounded dimensions, consistent Amber Gold/Graphite theme and actual window icon; accessibility on real displays.

### 28.6 Verify upgrades and uninstall

**Implementation / acceptance:** Previous release with project/preferences/plugins, update and rollback, preserve user data by default; explicit removal only with consent.

### 28.7 Validate artifact structure and provenance

**Implementation / acceptance:** All six ZIPs/setup assets, exact SHA/run/version/branch, checksum and call-client revision 2; not equivalent to clean-machine test.

### 28.8 Gate desktop releases on clean-machine installer and upgrade tests

**Implementation / acceptance:** Extend release CI with isolated VM/container or runner smoke tests for Windows, Linux and macOS installers, including upgrade data preservation and dependency detection.

**Reported issue:** [#191](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/191) — [Editor][P1] Gate desktop releases on clean-machine installer and upgrade tests. Issue priority [P1]; reproduce against current revision before implementation.

**Reported context / source:**

Artifact structure validation does not replace real clean-machine install, upgrade, rollback and uninstall tests across platforms.

Source: https://github.com/YoungLionOrganization/JSON-API-Forge/blob/Editor/editor/packaging/validate-release.py

**Required verification:**

- Install previous release, create user data, upgrade and uninstall; verify expected data preservation, executable launch and no missing Qt dependencies.
- Add focused Qt regression tests; verify Windows, Linux and macOS behavior where relevant.
- Preserve backward compatibility or document migration; pass Editor CI with an isolated PR.

Static-review finding: reproduce and validate before changing behavior. Priority is engineering impact, not CVSS.

### 28.9 Record artifact validation contract

**Implementation / acceptance:** Keep documentary or historical fact separate from runtime qualification.

**Baseline evidence only:** editor/packaging/validate-release.py checks six platforms, exact SHA/run/version/branch and call-client revision 2; not clean-machine installation.

## 29.0 Release integrity distribution and license

**Priority:** P0. **Ownership / inspect:** editor/packaging/check-publication.py; editor/packaging/stage-notices.py; RELEASE.md; RELEASE_ASSETS.md; RELEASE_CHECKLIST.md; LICENSE-METADATA.json.

**Contract:** Official Editor artifacts bind exact build SHA, checksums and component suite; source license and third-party duties remain unchanged, no publication implied.

**Dependencies:** 27, 28.

### 29.1 Record published component baseline

**Implementation / acceptance:** editor-v0.5.2 prerelease published 2026-11-14; no new release authorization, actual tag source distinguished from current branch.

**Baseline evidence only:** editor-v0.5.2 prerelease published 2026-11-14; current SASH 1.1 metadata. No new release authority.

### 29.2 Validate exact build and publication

**Implementation / acceptance:** Authorized publisher/branch SHA/CI/CodeQL/provenance/checksum and artifact allowlist; only owner can designate official release.

### 29.3 Inventory runtime and notices

**Implementation / acceptance:** Actual Qt/third-party/puff/installer payload, licenses and applicable source/relinking obligations; no legal certification by source availability.

### 29.4 Preserve license terms

**Implementation / acceptance:** LicenseRef-JAF-SASH-1.1 source-available not OSI; do not implement previously discussed relicensing without explicit owner decision.

### 29.5 Coordinate component manifest

**Implementation / acceptance:** Main release suite records Editor commit/asset digests and canonical server/SDK compatibility; no tree merge or automatic publication.

### 29.6 Optimize distribution safely

**Implementation / acceptance:** GitHub-first/R2 proposal #211 remains pending main; verify Worker digest, old URL and signed repo before deletion; no R2/registry/store change.

### 29.7 Document install and rollback

**Implementation / acceptance:** Clean system, dependencies, data preservation, checksum and known limits; no unsupported platform claim.

## 30.0 Security privacy and failure recovery

**Priority:** P0. **Ownership / inspect:** SECURITY.md; editor/src/ApiClient.cpp; editor/src/DocumentCodec.cpp; editor/src/PluginManager.cpp; editor/src/TeamWorkspace.cpp.

**Contract:** Threat model protects workspace, remote credentials, archives, subprocess and call surfaces; all authority scoped and user data local by default.

**Dependencies:** All groups, P0 throughout.

### 30.1 Maintain trust boundary inventory

**Implementation / acceptance:** Local project files, remote response, plugin archive/native code, interpreter output and WebEngine; threat/mitigation/test and residual risk.

### 30.2 Keep server authorization authoritative

**Implementation / acceptance:** Never client-side permission bypass, arbitrary server filesystem or SQL write; validate local inputs for safety but enforce server policy.

### 30.3 Protect credential and user data

**Implementation / acceptance:** Memory-only sessions/passwords, explicit clipboard controls, redacted logs/recovery, no hidden telemetry or cloud dependency.

### 30.4 Fault-inject local and remote operations

**Implementation / acceptance:** Disk-full, external edit, corrupt JSON, TLS failure, timeout, cancellation and process interruption; preserve working document and actual error.

### 30.5 Qualify safe startup and rollback

**Implementation / acceptance:** Recover journal and disable failing plugin without deleting projects, settings or unrelated paths.

### 30.6 Maintain vulnerability reporting policy

**Implementation / acceptance:** Use SECURITY.md private channels, synthetic fixtures only, no real credentials/production traffic; review dependencies and third-party notices.

## 31.0 Long-term product direction and governance

**Priority:** P2. **Ownership / inspect:** AGENTS.md; ARCHITECTURE.md; ROADMAP.md; EDITOR.md; GOVERNANCE.md; AI_USAGE_POLICY.md.

**Contract:** Future native authoring and plugin/management capabilities follow canonical server contracts, stable brief IDs and owner-governed release decisions.

**Dependencies:** All groups.

### 31.1 Maintain stable brief identities

**Implementation / acceptance:** Parent/leaf ranges and evidence, map every issue and preserve existing supported workflows; governance P0 throughout.

### 31.2 Plan richer visual authoring

**Implementation / acceptance:** Typed reusable components, schema-aware rename/refactor and code/graph roundtrip, no general-purpose opaque DSL.

### 31.3 Plan graph extensibility safely

**Implementation / acceptance:** Versioned compiler semantics for Branch/Transform/Event/custom only after server wire/permission contract; no silent unsupported behavior.

### 31.4 Plan optional isolated extension host

**Implementation / acceptance:** Feasibility for non-UI work via versioned IPC, explicit trusted in-process fallback and no false sandbox.

### 31.5 Plan richer team and project workflows

**Implementation / acceptance:** Message history, notes/files, conflict review, role visibility and offline local authoring; server-owned account policy.

### 31.6 Plan stable native release

**Implementation / acceptance:** Real clean install, cross-platform Qt/SDK/server compatibility, accessibility, resource metrics and owner-approved release; no version/date promise.

### 31.7 Respect centralized governance

**Implementation / acceptance:** CLA, human review and material GPT-6.2 assistance disclosure; no source tree merge, automatic publication or new license.
