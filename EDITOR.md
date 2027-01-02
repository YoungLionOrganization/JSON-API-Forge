# JSON API Forge Editor v0.5.2

JSON API Forge Editor is a C++20/Qt 6 desktop workspace for authoring and operating Forge projects. It combines direct JSON editing, typed visual forms and an Unreal-inspired operation graph without introducing a second runtime language: the graph compiles to ordinary Forge configuration and the server still applies its normal schema, semantic and policy checks.

## Authoring modes

- **Code** provides line numbers, JSON highlighting, current-line focus and direct access to every supported local or remote document.
- **Visual** provides a searchable component library (SQL resources, RPC operations, static/HTTP/file data sources and realtime channels), a recursive document outline and a typed property inspector. Edit nested values, add or remove fields/items, duplicate components with unique names, reorder arrays and undo/redo up to 30 changes. The current document and its history share a 16 MiB budget measured in compact JSON. **Undo (limited)** appears when older changes are removed. The current document is always retained. Double-click an object or array value to edit its JSON with validation before saving.
- **Graph** provides a grid canvas with pan/zoom, marquee selection, draggable nodes, output-to-input Bézier wires, cycle/fan-in validation, automatic layout, fit-to-content and a live compiled-operation preview. Use Undo and Redo on the graph toolbar or the system shortcuts with the canvas focused. A drag or multi-selection deletion counts as one edit. The graph keeps up to 30 changes within a 16 MiB compact JSON budget. Reloading the graph or changing its JSON in Code resets this history.

The graph palette includes Request, Authorization, SQL Query, SQL Mutation, Branch, Transform, Forge Operation, Python SDK, Event and Response nodes. Native plugins can register additional node types through Plugin API v2. Branch/Transform/Event and custom plugin nodes remain explicit design nodes until a compiler exists for their semantics; compile preview reports them instead of silently dropping behavior. Graphs are stored as bounded, schema-versioned `graphs/*.forgegraph.json` documents and target one direct `config/*.json` fragment.

## Project templates

Use **File → New from template…** after opening a local workspace. Creation is staged in a temporary directory and atomically published only after every file succeeds. Each template includes a manifest, database/security/resource/operation/event fragments, an editable graph and its own runbook.

| Template | Focus |
|---|---|
| Secure Operations Hub | Hardened CRUD, permissions, cache, events and analytics |
| SaaS Control Plane | Tenant subscription and lifecycle operations |
| Event-Driven Commerce | Order workflow and idempotent processing foundation |
| Analytics Read Model | Bounded aggregate/read-model API |
| Forge Plugin Registry | Forge-backed Editor plugin catalog metadata |
| Python Enterprise Gateway | Multi-region Python SDK integration foundation |
| Media Operations | Media metadata and operational lifecycle |
| Audited Ledger Workflow | Controlled transitions and audit-oriented records |

## Local and remote workspaces

The navigation sidebar animates together with the document area. The application title displays **v0.5.2**.

**Spaces & calls** stays available while the server loads and when access fails. Its banner explains missing collaboration support, server-disabled features and access errors; **Retry** reloads project access and features. With a current server and an authorized account, select a space (or create one with **New area**) to enable messages and calls. The message composer stays pinned, and **Shared files** expands the file list when needed. If the banner reports an older server, update the running server from `main`; upgrading only the Editor cannot add server endpoints.

**File → Create project…** writes the initial manifest and database fragment in a temporary workspace directory. The project appears under its chosen name only after both writes succeed. Choose a new directory name without slashes or colons. Existing projects are preserved.

Choose **File → Open local workspace…** and select a Forge repository root, its `app/` directory or one project directory. Keep project, config, graph and hook directories directly in the workspace. The Editor rejects symbolic links and directory junctions at the project and document directory checks. Local documents must be regular UTF-8 files without a byte order mark and at most 16 MiB. Opening an unsupported file leaves the current buffer in place. Convert a separate copy if necessary. Server configuration files still have a 2 MiB limit.

When a JSON object contains duplicate names (including equivalent Unicode escapes), the Editor keeps the text in Code and reports the byte offset of the repeated name on conversion or save. Remove the ambiguity before switching modes or saving. When the operating system reports a change to the open local file, **Check disk revision** appears beside the document name. The buffer stays open. A notification can reflect metadata changes or be missed on some filesystems. Reloading or saving successfully starts a fresh watch.

Local saves use `QSaveFile` atomic replacement. Before committing a staged file, the Editor compares the current disk SHA-256 to the opened revision. A new graph requires an unused name. If the document changed or disappeared, cancel to keep editing or save a copy to a new path. The copy does not change your active revision. For a changed file, **Reload from disk…** asks you to discard unsaved edits. The Editor reads the file again after confirmation. If the file has disappeared or cannot be read, your edits and the original revision stay open. **Merge…** opens the base, your edits and the disk revision side by side. The draft combines disjoint ranges of changed lines. Each side contributes one range, so several scattered edits can require manual review. Resolve marked overlaps before choosing **Use draft in Code**. Cancel preserves the open buffer. Applying a draft leaves it unsaved and the next save checks the reviewed disk revision. Merge requires a verified base and up to 256 KiB and 4096 lines per revision. Save a copy to compare larger documents externally.

A sibling `.forge.lock` coordinates cooperating Editor instances. Other programs can still change the file between the final check and replacement. The Editor performs structural checks; `forge validate` remains the canonical merged-project and semantic validator.

For remote administration, enable the account control plane only on a private endpoint:

```dotenv
EDITOR_API_ENABLED=true
EDITOR_TOKEN=<one-time-founder-setup-secret-with-32+-characters>
EDITOR_SETUP_ENABLED=true
EDITOR_REQUIRE_HTTPS=true
EDITOR_ALLOWED_IPS=10.20.0.0/16
EDITOR_TRUSTED_PROXY_CIDRS=10.0.0.0/8
EDITOR_TRUSTED_HOSTS=forge-admin.example.com
EDITOR_ALLOWED_PROJECTS=Billing,InternalPortal
EDITOR_READ_ONLY=false
EDITOR_ALLOW_CREATE_PROJECTS=false
EDITOR_ALLOW_HOOKS=false
EDITOR_ALLOW_GRAPHS=true
EDITOR_DATABASE_BROWSER_ENABLED=true
EDITOR_COLLABORATION_ENABLED=true
EDITOR_CALLS_ENABLED=true
EDITOR_ATTACHMENT_DIR=/srv/json-api-forge/editor-attachments
EDITOR_CALL_ICE_SERVERS_JSON=[{"urls":["turns:turn.example.com:5349"],"username":"forge","credential":"replace-me"}]
```

Use the Editor's one-time founder setup page once, then set `EDITOR_SETUP_ENABLED=false`, remove `EDITOR_TOKEN` from the environment and restart. Workers join with single-use, expiring invitations and then sign in with their own account. Passwords and bearer sessions stay in memory; only non-secret server history/preferences are saved. Redirects, certificate failures and ambient desktop proxies are rejected. Plain HTTP requires a visible local-development opt-in and is restricted to loopback addresses. Keep the endpoint behind a VPN/private administration host and firewall. Python hook editing remains a separate, high-risk policy.

The Editor remembers up to ten validated endpoints and one username for the most recent endpoint. Removing that endpoint from history removes its username when you save settings. Existing saved addresses and the last username are validated on load. Invalid entries are dropped on the next settings save. There is no automatic credential storage or OS keychain access.

Enter the server and username before the password. Changing the endpoint, account or sign-in flow clears the password, invitation and setup token. Changing the endpoint also clears the account, display name and loopback HTTP opt-in. Only signing in again to the same endpoint and username keeps the open remote draft. Switching accounts follows the discard preference, even on the same server.

Open **Edit → Settings…** to tune bounded request/authentication/upload/download timeouts, safe GET retry/backoff, maximum JSON size, server history, discard/layout confirmations, right-drag panning and zoom sensitivity. Mutation requests are never retried automatically. The Editor retains the opened document and any in-flight save snapshot in memory. A matching save acknowledgement advances the base to the submitted bytes. Newer edits remain unsaved. If the returned SHA-256 differs, the previous base and working edits stay in place. Check the server before saving again. If a session expires, the current document, unsaved edits and revision stay open. Sign back in to the same server to resume browsing and validation. Saving remains disabled until the server returns a writable project policy. Review your changes and save explicitly.

On a remote conflict, **Merge…** uses the same line comparison and limits as a local merge. The Editor checks that the server content matches its SHA-256 before offering a resolution. **Use draft in Code** leaves the result unsaved. Your next explicit save targets the reviewed server revision. If another edit arrives first, resolve the new conflict. The former clipboard shortcut is now **Save a copy…**. Choose a new local filename to preserve the working version without replacing an existing file.

Remote saves finish their revision check or conflict review before another save can start, including after changing documents. Edits made while a save is pending remain unsaved until explicitly saved. Visual undo/redo history stays with the current document: switching modes preserves it, while opening or reloading a document resets it. Refreshing a local workspace preserves its selected project and unsaved document.

Open **Integrations → Team Workspace** for the server-backed operational console:

- edit the signed-in member profile;
- create lower-ranked roles from explicit permissions and document/database patterns;
- replace worker memberships, project scopes and active status in one server transaction. When the server provides a membership revision, a conflicting save refreshes the member list for review without resubmitting changes;
- use open or restricted project spaces, chat, scoped notes and policy-filtered file sharing. **Older** loads earlier messages on servers with cursor support. **Latest** returns to live chat. The view keeps up to 600 messages and pauses live updates when older history fills the window;
- browse only runtime-declared database resources and only the fields allowed by Forge policy;
- start audio/video rooms through one-time WebRTC tickets and inspect the append-only security audit.

Qt WebEngine embeds the call surface with an off-the-record profile when available. Builds without it open the same-origin one-time URL in the system browser. Production calls need a configured TURN service, and WebSocket-capable native ASGI hosting; conventional Passenger/cPanel HTTP hosting does not provide the call transport.

Remote graph support is deliberately metadata-only. The server checks document size, exact fields, node/edge identities, target path, unique input fan-in and acyclic execution. Compiled JSON must still pass normal Forge validation before deployment.

## Python SDK integration

Open **Integrations → Python SDK panel** to generate secret-safe snippets for:

- synchronous and asynchronous clients;
- bounded pagination and retry policy;
- multi-region rendezvous routing, failover and circuit breaking;
- YoungLion-native payloads;
- DDM conversion adapters.

The panel reads the API key from a named environment variable, invokes Python with fixed arguments rather than a shell, can verify the installed SDK and can run a bounded health check. Each check stops after ten seconds or if combined stdout and stderr exceed 4,096 bytes. The result shows the first 4,096 bytes as plain text and identifies timeout or overflow. Install the SDK from the `python-library` branch (or later from PyPI as `json-api-forge-client`); optional `younglion` and `ddm` extras remain lazy.

## Plugins and Forge catalog

If a native plugin prevents startup, launch `JSONAPIForgeEditor --no-plugins`. This session skips all native Editor plugins, including manual reloads. A failed or interrupted activation also puts the next launch into safe mode. The status bar names the last attempted plugin ID and phase. Close any other Editor instances before recovery because activation state is shared by the desktop profile.

In safe mode, open **Plugins → Manage plugins…**. All entries start unchecked. Save the empty selection to disable them all, or reselect only trusted plugins and confirm their access. Restart without the flag to load the saved selection. Cancel leaves recovery pending after an interrupted activation. A manual safe-mode launch alone does not change your selection. Recovery does not rewrite project files.

Local native plugins can contribute palette components, graph node types, actions and dock widgets. A manifest must use API v2, declare a lowercase SHA-256 digest and list its requested permissions. The Editor constrains libraries to approved plugin directories, rejects symlinks and identity/API mismatches, verifies the binary digest before loading, and requires explicit per-ID enablement.

**Plugins → Import plugin from ZIP…** stages one reviewed package in the per-user plugin directory. The importer rejects traversal/absolute/control-character paths, symlinks, duplicate/case-colliding paths, archive bombs, excessive entries/sizes, bad ZIP CRCs, invalid manifests, digest mismatches and incompatible native libraries. Import never enables or loads the plugin; review it separately in **Manage plugins…**.

**Plugins → Browse Forge plugin catalog…** reads release metadata from a normal JSON API Forge resource (`/api/<project>/v1/<resource>`). This makes Forge itself the catalog/control plane: the response is bounded and every record's ID, version, HTTPS package URL, digest and permissions are validated. The Editor does not silently download or execute catalog code; an operator reviews the record and copies the package URL before installing the verified native bundle. See `editor/plugins/README.md` for the contracts.

**Upgrade note.** Existing ID-only approvals require one fresh review in **Manage plugins…**. Approval covers the exact manifest bytes, including the declared library digest. Any manifest change requires review again, even a formatting change. A matching digest alone does not establish publisher identity. Keep the plugin directory and settings writable only by trusted users.

When enabling a new ID, **Manage plugins…** shows its unverified publisher claim, library, digest and advisory permissions. Verify the package independently. A native plugin can access your files, credentials and network even if it declares no permissions. Check the full-privilege acknowledgement and choose **Enable native code** only if you trust it. Cancel leaves the saved selection unchanged.

## Build locally

Prerequisites are CMake 3.24+, a C++20 compiler, Qt 6.4+ with Core/Gui/Widgets/Network/Test using public APIs and the bundled bounded ZIP decoder, preferably WebEngineWidgets for embedded calls, and Ninja.

```bash
cmake -S . -B build/editor -G Ninja \
  -DCMAKE_BUILD_TYPE=Release \
  -DBUILD_TESTING=ON \
  -DFORGE_EDITOR_WARNINGS_AS_ERRORS=ON
cmake --build build/editor --parallel
ctest --test-dir build/editor --output-on-failure
cmake --install build/editor --prefix build/stage
QT_QPA_PLATFORM=offscreen build/editor/editor/JSON-API-Forge-Editor \
  --graph-preview --screenshot build/editor-graph-preview.png
```

The original background logo remains the application/window/platform icon. The transparent, text-free Forge mark is used inside the Amber Gold + Graphite Gray interface. Linux installs include a desktop entry and hicolor icon.

For a complete Qt Creator kit and preset walkthrough, local portable ZIP steps,
and the same Qt Installer Framework setup command used by CI, see
[QT-CREATOR-BUILD-GUIDE.md](QT-CREATOR-BUILD-GUIDE.md).

## CI artifacts

The `Editor build` workflow builds and tests six native targets with warnings-as-errors:

- Linux x64 and ARM64 (`ubuntu-24.04`, `ubuntu-24.04-arm`)
- Windows x64 and ARM64 (`windows-2022`, `windows-11-arm`)
- macOS x64 and ARM64 (`macos-15-intel`, `macos-15`)

Every job stages a multi-file application and renders a packaged-app screenshot. Linux bundles the Qt runtime and produces ZIP + Qt Installer Framework setup RUN, Windows runs `windeployqt` and produces ZIP + Qt IFW setup EXE, and macOS runs `macdeployqt` and produces ZIP + Qt IFW setup DMG. The workflow downloads official IFW 4.8.1 tools for the matching platform, verifies their pinned SHA-256 values before execution, and makes every installer present/install the project `LICENSE`. Every archive/installer receives a SHA-256 sidecar. A final job verifies all twelve deliverables and publishes one all-platform bundle. Workflows never create a release or push generated binaries.

## Sending messages and joining calls

The placeholder names the selected space. Enter sends a nonempty message;
Shift+Enter adds a line. The input grows for wrapped text and preserves the
next draft while a previous send is pending. Failed sends keep the draft.
The separate hint shows send state and the character count near the limit.

Calls require the current main server advertising `call_client_revision: 2`.
An older page showing “Waiting for secure authorization…” comes from the
server, so updating just the desktop application is insufficient. Update main,
restart its running process/container/service and request a new call ticket.
A current page reports WebSocket, expired-ticket and script startup problems.
