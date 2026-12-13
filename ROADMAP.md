# JSON API Forge — Editor delivery roadmap

Baseline `69f753159cfa795146af89781fc26f641aa31081`; 51 open Editor issues mapped. [Architecture](ARCHITECTURE.md) · [Agents](AGENTS.md) · [Editor guide](EDITOR.md). No release commitment.

## Execution rules

- Read [the shared architecture preamble](ARCHITECTURE.md#L1-L38) once and the smallest leaf, parent, dependencies and source/tests. Parent ranges cover parent text only.
- Stable IDs; add children without renumbering. `[x]` only explicit narrow documented/historical evidence. `[ ]` pending/unverified/planned, not necessarily missing code. Parent complete only if all children checked. Reopen contradicted evidence.
- Run `python editor/tests/sync_roadmap_refs.py`, `python editor/tests/sync_roadmap_refs.py --check`, `python scripts/check_manifest.py --write`, `python scripts/check_manifest.py`; commit coupled docs atomically. Keep scripts allowlist and Editor branch isolation.
- Reproduce issues against actual current source; record SHA, fixture/environment/command and observed result. Native build and real installer or WebRTC evidence distinct; no automatic issue closure or release.

## Delivery gates

| Gate | Groups | Exit criteria |
| --- | --- | --- |
| Authoring integrity | 1–4, 7–8 | Scoped filesystem, exact revisions, recoverable documents and valid graph compilation |
| Remote trust and data | 10–18, 30 | Secure endpoint/session, bounded requests, scoped collaboration/read-only data and safe transfers |
| UX, templates and extensions | 5–6, 9, 19–26 | Typed editor, templates verified against server, trusted plugin activation, responsive and accessible UI |
| Build and delivery | 27–29 | Six targets, exact-source contract, real clean install/upgrade and artifact provenance |
| Future product | 31 | Owner-approved direction only; governance applies everywhere |

Dependencies: 2/3→4; 3/7→8/9; 10/11→12→13–18; 20/21→22/23; 19→27 server fixtures; 27→28→29; 25/26/30/31 throughout.

## Verification plan

### 1. Native application shell and component boundaries (P0)

- [ ] 1.0 Native application shell and component boundaries — [Architecture L39–L45](ARCHITECTURE.md#L39-L45)
  - [ ] 1.1 Own desktop session in MainWindow — [Architecture L47–L49](ARCHITECTURE.md#L47-L49)
  - [ ] 1.2 Separate local and remote workspace — [Architecture L51–L53](ARCHITECTURE.md#L51-L53)
  - [ ] 1.3 Preserve unsaved document on navigation — [Architecture L55–L57](ARCHITECTURE.md#L55-L57)
  - [ ] 1.4 Define application startup and shutdown — [Architecture L59–L61](ARCHITECTURE.md#L59-L61)
  - [ ] 1.5 Qualify optional Qt modules — [Architecture L63–L65](ARCHITECTURE.md#L63-L65)
  - [ ] 1.6 Preserve component ownership — [Architecture L67–L69](ARCHITECTURE.md#L67-L69)
  - [ ] 1.7 Document native build baseline — [Architecture L71–L73](ARCHITECTURE.md#L71-L73)
  - [x] 1.8 Record native build configuration — baseline evidence only — [Architecture L75–L79](ARCHITECTURE.md#L75-L79)

### 2. Local workspace filesystem and project creation (P0)

- [ ] 2.0 Local workspace filesystem and project creation — [Architecture L81–L87](ARCHITECTURE.md#L81-L87)
  - [ ] 2.1 Resolve selected workspace root safely — [Architecture L89–L91](ARCHITECTURE.md#L89-L91)
  - [ ] 2.2 Allow only declared document categories — [Architecture L93–L95](ARCHITECTURE.md#L93-L95)
  - [ ] 2.3 Stage local saves atomically — [Architecture L97–L99](ARCHITECTURE.md#L97-L99)
  - [ ] 2.4 Detect inaccessible or changed files — [Architecture L101–L103](ARCHITECTURE.md#L101-L103)
  - [ ] 2.5 Scope local project actions — [Architecture L105–L107](ARCHITECTURE.md#L105-L107)
  - [ ] 2.6 Qualify cross-platform paths — [Architecture L109–L111](ARCHITECTURE.md#L109-L111)
  - [ ] 2.7 Prevent external local document changes from being overwritten — [#141](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/141) — [Architecture L113–L131](ARCHITECTURE.md#L113-L131)
  - [ ] 2.8 Bound local document loading before allocating buffers — [#142](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/142) — [Architecture L133–L153](ARCHITECTURE.md#L133-L153)
  - [ ] 2.9 Enforce local workspace filesystem confinement — [#143](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/143) — [Architecture L155–L173](ARCHITECTURE.md#L155-L173)
  - [ ] 2.10 Make local project creation transactional — [#147](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/147) — [Architecture L175–L193](ARCHITECTURE.md#L175-L193)

### 3. Document codec JSON and authoritative validation (P0)

- [ ] 3.0 Document codec JSON and authoritative validation — [Architecture L195–L201](ARCHITECTURE.md#L195-L201)
  - [ ] 3.1 Keep document bytes and revision consistent — [Architecture L203–L205](ARCHITECTURE.md#L203-L205)
  - [ ] 3.2 Bound parser resources — [Architecture L207–L209](ARCHITECTURE.md#L207-L209)
  - [ ] 3.3 Preserve JSON type fidelity — [Architecture L211–L213](ARCHITECTURE.md#L211-L213)
  - [ ] 3.4 Separate structural and semantic validation — [Architecture L215–L217](ARCHITECTURE.md#L215-L217)
  - [ ] 3.5 Pin schema compatibility — [Architecture L219–L221](ARCHITECTURE.md#L219-L221)
  - [ ] 3.6 Retain source and error identity — [Architecture L223–L225](ARCHITECTURE.md#L223-L225)
  - [ ] 3.7 Reject ambiguous duplicate JSON object members before editing — [#144](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/144) — [Architecture L227–L248](ARCHITECTURE.md#L227-L248)
  - [ ] 3.8 Validate UTF-8 before converting local documents to editor text — [#145](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/145) — [Architecture L250–L268](ARCHITECTURE.md#L250-L268)
  - [ ] 3.9 Validate local projects against authoritative server schemas — [#148](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/148) — [Architecture L270–L288](ARCHITECTURE.md#L270-L288)

### 4. Document transactions revisions and recovery (P0)

- [ ] 4.0 Document transactions revisions and recovery — [Architecture L290–L296](ARCHITECTURE.md#L290-L296)
  - [ ] 4.1 Model base working and remote revisions — [Architecture L298–L300](ARCHITECTURE.md#L298-L300)
  - [ ] 4.2 Serialize save ownership — [Architecture L302–L304](ARCHITECTURE.md#L302-L304)
  - [ ] 4.3 Guard local and remote conflict handling — [Architecture L306–L308](ARCHITECTURE.md#L306-L308)
  - [ ] 4.4 Preserve mode-specific undo contract — [Architecture L310–L312](ARCHITECTURE.md#L310-L312)
  - [ ] 4.5 Define recovery journal policy — [Architecture L314–L316](ARCHITECTURE.md#L314-L316)
  - [ ] 4.6 Test failure after commit — [Architecture L318–L320](ARCHITECTURE.md#L318-L320)
  - [ ] 4.7 Add crash-recovery journal for unsaved documents — [#146](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/146) — [Architecture L322–L340](ARCHITECTURE.md#L322-L340)
  - [ ] 4.8 Provide explicit three-way merge for remote revision conflicts — [#149](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/149) — [Architecture L342–L360](ARCHITECTURE.md#L342-L360)
  - [ ] 4.9 Verify cross-mode undo and redo semantics — [#150](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/150) — [Architecture L362–L380](ARCHITECTURE.md#L362-L380)

### 5. Code editor and diagnostics (P1)

- [ ] 5.0 Code editor and diagnostics — [Architecture L382–L388](ARCHITECTURE.md#L382-L388)
  - [ ] 5.1 Preserve native code editing — [Architecture L390–L392](ARCHITECTURE.md#L390-L392)
  - [ ] 5.2 Map validation to source positions — [Architecture L394–L396](ARCHITECTURE.md#L394-L396)
  - [ ] 5.3 Support bounded large-document experience — [Architecture L398–L400](ARCHITECTURE.md#L398-L400)
  - [ ] 5.4 Keep editing and validation distinct — [Architecture L402–L404](ARCHITECTURE.md#L402-L404)
  - [ ] 5.5 Provide search and navigation direction — [Architecture L406–L408](ARCHITECTURE.md#L406-L408)
  - [ ] 5.6 Qualify accessibility and editor shortcuts — [Architecture L410–L412](ARCHITECTURE.md#L410-L412)
  - [ ] 5.7 Expose validation errors inline in the code editor — [#161](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/161) — [Architecture L414–L432](ARCHITECTURE.md#L414-L432)

### 6. Visual designer typed form and document tree (P1)

- [ ] 6.0 Visual designer typed form and document tree — [Architecture L434–L440](ARCHITECTURE.md#L434-L440)
  - [ ] 6.1 Preserve searchable component palette — [Architecture L442–L444](ARCHITECTURE.md#L442-L444)
  - [ ] 6.2 Keep recursive outline identity — [Architecture L446–L448](ARCHITECTURE.md#L446-L448)
  - [ ] 6.3 Validate typed property editor — [Architecture L450–L452](ARCHITECTURE.md#L450-L452)
  - [ ] 6.4 Qualify duplicate and array operations — [Architecture L454–L456](ARCHITECTURE.md#L454-L456)
  - [ ] 6.5 Maintain shared code/visual document — [Architecture L458–L460](ARCHITECTURE.md#L458-L460)
  - [ ] 6.6 Bound designer history and rendering — [Architecture L462–L464](ARCHITECTURE.md#L462-L464)
  - [ ] 6.7 Verify drag/drop and keyboard alternatives — [Architecture L466–L468](ARCHITECTURE.md#L466-L468)
  - [ ] 6.8 Bound visual designer undo history by bytes — [#151](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/151) — [Architecture L470–L488](ARCHITECTURE.md#L470-L488)
  - [ ] 6.9 Virtualize or incrementally update the visual document tree — [#152](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/152) — [Architecture L490–L508](ARCHITECTURE.md#L490-L508)
  - [ ] 6.10 Support safe structural renaming in the visual designer — [#160](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/160) — [Architecture L510–L528](ARCHITECTURE.md#L510-L528)

### 7. Graph document schema and model invariants (P0)

- [ ] 7.0 Graph document schema and model invariants — [Architecture L530–L536](ARCHITECTURE.md#L530-L536)
  - [ ] 7.1 Preserve graph storage contract — [Architecture L538–L540](ARCHITECTURE.md#L538-L540)
  - [ ] 7.2 Validate node and edge identity — [Architecture L542–L544](ARCHITECTURE.md#L542-L544)
  - [ ] 7.3 Reject cycles and invalid fan-in — [Architecture L546–L548](ARCHITECTURE.md#L546-L548)
  - [ ] 7.4 Separate executable and design nodes — [Architecture L550–L552](ARCHITECTURE.md#L550-L552)
  - [ ] 7.5 Qualify graph import and recovery — [Architecture L554–L556](ARCHITECTURE.md#L554-L556)
  - [ ] 7.6 Maintain canonical graph schema parity — [Architecture L558–L560](ARCHITECTURE.md#L558-L560)
  - [ ] 7.7 Validate graph property schemas before compilation — [#154](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/154) — [Architecture L562–L580](ARCHITECTURE.md#L562-L580)
  - [ ] 7.8 Add graph schema version migration and recovery — [#155](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/155) — [Architecture L582–L600](ARCHITECTURE.md#L582-L600)
  - [ ] 7.9 Validate graph port compatibility in the connection UI — [#156](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/156) — [Architecture L602–L620](ARCHITECTURE.md#L602-L620)
  - [x] 7.10 Record graph design boundary — baseline evidence only — [Architecture L622–L626](ARCHITECTURE.md#L622-L626)

### 8. Graph compiler and operation preview (P0)

- [ ] 8.0 Graph compiler and operation preview — [Architecture L628–L634](ARCHITECTURE.md#L628-L634)
  - [ ] 8.1 Compile deterministic config fragment — [Architecture L636–L638](ARCHITECTURE.md#L636-L638)
  - [ ] 8.2 Reject unsupported graph semantics — [Architecture L640–L642](ARCHITECTURE.md#L640-L642)
  - [ ] 8.3 Validate authorization and effect intent — [Architecture L644–L646](ARCHITECTURE.md#L644-L646)
  - [ ] 8.4 Separate preview and apply — [Architecture L648–L650](ARCHITECTURE.md#L648-L650)
  - [ ] 8.5 Qualify compile server contract — [Architecture L652–L654](ARCHITECTURE.md#L652-L654)
  - [ ] 8.6 Define compiler extension policy — [Architecture L656–L658](ARCHITECTURE.md#L656-L658)
  - [ ] 8.7 Make graph compilation diagnostics traceable to source nodes — [#157](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/157) — [Architecture L660–L678](ARCHITECTURE.md#L660-L678)

### 9. Graph interaction undo and layout (P1)

- [ ] 9.0 Graph interaction undo and layout — [Architecture L680–L686](ARCHITECTURE.md#L680-L686)
  - [ ] 9.1 Preserve native canvas navigation — [Architecture L688–L690](ARCHITECTURE.md#L688-L690)
  - [ ] 9.2 Define editing transaction boundaries — [Architecture L692–L694](ARCHITECTURE.md#L692-L694)
  - [ ] 9.3 Qualify wire interaction — [Architecture L696–L698](ARCHITECTURE.md#L696-L698)
  - [ ] 9.4 Preserve graph selection and viewport — [Architecture L700–L702](ARCHITECTURE.md#L700-L702)
  - [ ] 9.5 Bound scene resources — [Architecture L704–L706](ARCHITECTURE.md#L704-L706)
  - [ ] 9.6 Qualify deterministic auto layout — [Architecture L708–L710](ARCHITECTURE.md#L708-L710)
  - [ ] 9.7 Qualify clipboard as untrusted graph fragment — [Architecture L712–L714](ARCHITECTURE.md#L712-L714)
  - [ ] 9.8 Add graph editor undo and redo transactions — [#153](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/153) — [Architecture L716–L734](ARCHITECTURE.md#L716-L734)
  - [ ] 9.9 Make graph auto-layout deterministic and collision-aware — [#158](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/158) — [Architecture L736–L754](ARCHITECTURE.md#L736-L754)
  - [ ] 9.10 Add graph clipboard copy and paste with identity remapping — [#159](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/159) — [Architecture L756–L774](ARCHITECTURE.md#L756-L774)

### 10. Remote connection profiles and TLS trust (P0)

- [ ] 10.0 Remote connection profiles and TLS trust — [Architecture L776–L782](ARCHITECTURE.md#L776-L782)
  - [ ] 10.1 Validate endpoint canonical identity — [Architecture L784–L786](ARCHITECTURE.md#L784-L786)
  - [ ] 10.2 Separate saved preferences from secrets — [Architecture L788–L790](ARCHITECTURE.md#L788-L790)
  - [ ] 10.3 Reject insecure transport downgrade — [Architecture L792–L794](ARCHITECTURE.md#L792-L794)
  - [ ] 10.4 Handle cPanel cold start honestly — [Architecture L796–L798](ARCHITECTURE.md#L796-L798)
  - [ ] 10.5 Freeze origin and session generation — [Architecture L800–L802](ARCHITECTURE.md#L800-L802)
  - [ ] 10.6 Qualify connection diagnostics — [Architecture L804–L806](ARCHITECTURE.md#L804-L806)
  - [ ] 10.7 Add typed connection profile and secret storage policy — [#163](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/163) — [Architecture L808–L826](ARCHITECTURE.md#L808-L826)
  - [ ] 10.8 Allow explicit trusted enterprise CA configuration — [#164](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/164) — [Architecture L828–L846](ARCHITECTURE.md#L828-L846)

### 11. ApiClient transport scheduling and response contract (P0)

- [ ] 11.0 ApiClient transport scheduling and response contract — [Architecture L848–L854](ARCHITECTURE.md#L848-L854)
  - [ ] 11.1 Encode route segments safely — [Architecture L856–L858](ARCHITECTURE.md#L856-L858)
  - [ ] 11.2 Separate safe retry from mutation — [Architecture L860–L862](ARCHITECTURE.md#L860-L862)
  - [ ] 11.3 Apply generation-aware request ownership — [Architecture L864–L866](ARCHITECTURE.md#L864-L866)
  - [ ] 11.4 Bound network input and aggregate buffers — [Architecture L868–L870](ARCHITECTURE.md#L868-L870)
  - [ ] 11.5 Validate response before state changes — [Architecture L872–L874](ARCHITECTURE.md#L872-L874)
  - [ ] 11.6 Qualify timeout and retry preferences — [Architecture L876–L878](ARCHITECTURE.md#L876-L878)
  - [ ] 11.7 Propagate request correlation — [Architecture L880–L882](ARCHITECTURE.md#L880-L882)
  - [ ] 11.8 Honor server throttling hints for safe GET retries — [#165](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/165) — [Architecture L884–L902](ARCHITECTURE.md#L884-L902)
  - [ ] 11.9 Enforce total API request deadline across retries — [#166](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/166) — [Architecture L904–L922](ARCHITECTURE.md#L904-L922)
  - [ ] 11.10 Bound aggregate concurrent response buffers — [#167](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/167) — [Architecture L924–L942](ARCHITECTURE.md#L924-L942)
  - [ ] 11.11 Validate response shape per API operation — [#168](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/168) — [Architecture L944–L962](ARCHITECTURE.md#L944-L962)
  - [ ] 11.12 Add operation-level request correlation diagnostics — [#170](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/170) — [Architecture L964–L982](ARCHITECTURE.md#L964-L982)
  - [x] 11.13 Record transport preference defaults — baseline evidence only — [Architecture L984–L988](ARCHITECTURE.md#L984-L988)

### 12. Authentication sessions founder and recovery (P0)

- [ ] 12.0 Authentication sessions founder and recovery — [Architecture L990–L996](ARCHITECTURE.md#L990-L996)
  - [ ] 12.1 Keep Founder setup one time — [Architecture L998–L1000](ARCHITECTURE.md#L998-L1000)
  - [ ] 12.2 Qualify worker login and invitation — [Architecture L1002–L1004](ARCHITECTURE.md#L1002-L1004)
  - [ ] 12.3 Adopt validated session only — [Architecture L1006–L1008](ARCHITECTURE.md#L1006-L1008)
  - [ ] 12.4 Handle 401 and expired credentials — [Architecture L1010–L1012](ARCHITECTURE.md#L1010-L1012)
  - [ ] 12.5 Qualify logout and disconnect — [Architecture L1014–L1016](ARCHITECTURE.md#L1014-L1016)
  - [ ] 12.6 Keep UI permission hints nonauthoritative — [Architecture L1018–L1020](ARCHITECTURE.md#L1018-L1020)
  - [ ] 12.7 Make authentication expiry recovery preserve unsaved work — [#169](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/169) — [Architecture L1022–L1040](ARCHITECTURE.md#L1022-L1040)

### 13. Project browser navigation and remote validation (P1)

- [ ] 13.0 Project browser navigation and remote validation — [Architecture L1042–L1048](ARCHITECTURE.md#L1042-L1048)
  - [ ] 13.1 Preserve project/document selection — [Architecture L1050–L1052](ARCHITECTURE.md#L1050-L1052)
  - [ ] 13.2 Validate project and document listing — [Architecture L1054–L1056](ARCHITECTURE.md#L1054-L1056)
  - [ ] 13.3 Qualify remote document save lifecycle — [Architecture L1058–L1060](ARCHITECTURE.md#L1058-L1060)
  - [ ] 13.4 Handle server-disabled features — [Architecture L1062–L1064](ARCHITECTURE.md#L1062-L1064)
  - [ ] 13.5 Provide scoped remote project creation — [Architecture L1066–L1068](ARCHITECTURE.md#L1066-L1068)
  - [ ] 13.6 Qualify workspace switching and cancel — [Architecture L1070–L1072](ARCHITECTURE.md#L1070-L1072)
  - [ ] 13.7 Preserve editor navigation state when refreshing document lists — [#162](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/162) — [Architecture L1074–L1092](ARCHITECTURE.md#L1074-L1092)

### 14. Team roles member administration and invitations (P0)

- [ ] 14.0 Team roles member administration and invitations — [Architecture L1094–L1100](ARCHITECTURE.md#L1094-L1100)
  - [ ] 14.1 Display member profile and effective scope — [Architecture L1102–L1104](ARCHITECTURE.md#L1102-L1104)
  - [ ] 14.2 Create delegated roles within bounds — [Architecture L1106–L1108](ARCHITECTURE.md#L1106-L1108)
  - [ ] 14.3 Update memberships transactionally — [Architecture L1110–L1112](ARCHITECTURE.md#L1110-L1112)
  - [ ] 14.4 Protect invitation lifecycle — [Architecture L1114–L1116](ARCHITECTURE.md#L1114-L1116)
  - [ ] 14.5 Qualify Founder restrictions — [Architecture L1118–L1120](ARCHITECTURE.md#L1118-L1120)
  - [ ] 14.6 Expose safe audit review — [Architecture L1122–L1124](ARCHITECTURE.md#L1122-L1124)
  - [ ] 14.7 Protect invitation tokens copied to clipboard — [#187](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/187) — [Architecture L1126–L1144](ARCHITECTURE.md#L1126-L1144)

### 15. Spaces chat notes and collaboration (P1)

- [ ] 15.0 Spaces chat notes and collaboration — [Architecture L1146–L1152](ARCHITECTURE.md#L1146-L1152)
  - [ ] 15.1 Qualify spaces availability — [Architecture L1154–L1156](ARCHITECTURE.md#L1154-L1156)
  - [ ] 15.2 Preserve room identity — [Architecture L1158–L1160](ARCHITECTURE.md#L1158-L1160)
  - [ ] 15.3 Keep composer pinned and responsive — [Architecture L1162–L1164](ARCHITECTURE.md#L1162-L1164)
  - [ ] 15.4 Qualify notes editing — [Architecture L1166–L1168](ARCHITECTURE.md#L1166-L1168)
  - [ ] 15.5 Validate rich message display — [Architecture L1170–L1172](ARCHITECTURE.md#L1170-L1172)
  - [ ] 15.6 Bound refresh and background work — [Architecture L1174–L1176](ARCHITECTURE.md#L1174-L1176)
  - [ ] 15.7 Add complete collaboration message history navigation — [#186](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/186) — [Architecture L1178–L1196](ARCHITECTURE.md#L1178-L1196)

### 16. Attachment transfers and local file safety (P0)

- [ ] 16.0 Attachment transfers and local file safety — [Architecture L1198–L1204](ARCHITECTURE.md#L1198-L1204)
  - [ ] 16.1 Select explicit local file — [Architecture L1206–L1208](ARCHITECTURE.md#L1206-L1208)
  - [ ] 16.2 Bound transfer and progress — [Architecture L1210–L1212](ARCHITECTURE.md#L1210-L1212)
  - [ ] 16.3 Validate download destination — [Architecture L1214–L1216](ARCHITECTURE.md#L1214-L1216)
  - [ ] 16.4 Verify integrity and outcome — [Architecture L1218–L1220](ARCHITECTURE.md#L1218-L1220)
  - [ ] 16.5 Keep attachments scoped — [Architecture L1222–L1224](ARCHITECTURE.md#L1222-L1224)
  - [ ] 16.6 Qualify concurrent transfer shutdown — [Architecture L1226–L1228](ARCHITECTURE.md#L1226-L1228)

### 17. Read-only database browser and audit (P0)

- [ ] 17.0 Read-only database browser and audit — [Architecture L1230–L1236](ARCHITECTURE.md#L1230-L1236)
  - [ ] 17.1 Expose only server-declared resources — [Architecture L1238–L1240](ARCHITECTURE.md#L1238-L1240)
  - [ ] 17.2 Validate table and column metadata — [Architecture L1242–L1244](ARCHITECTURE.md#L1242-L1244)
  - [ ] 17.3 Bound page retrieval and rendering — [Architecture L1246–L1248](ARCHITECTURE.md#L1246-L1248)
  - [ ] 17.4 Preserve ordering and pagination context — [Architecture L1250–L1252](ARCHITECTURE.md#L1250-L1252)
  - [ ] 17.5 Qualify audit filters and access — [Architecture L1254–L1256](ARCHITECTURE.md#L1254-L1256)
  - [ ] 17.6 Test read-only guarantee — [Architecture L1258–L1260](ARCHITECTURE.md#L1258-L1260)
  - [ ] 17.7 Add database browser pagination and stable row identity — [#188](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/188) — [Architecture L1262–L1280](ARCHITECTURE.md#L1262-L1280)

### 18. Voice video calls and WebEngine lifecycle (P1)

- [ ] 18.0 Voice video calls and WebEngine lifecycle — [Architecture L1282–L1288](ARCHITECTURE.md#L1282-L1288)
  - [ ] 18.1 Use scoped one-time call ticket — [Architecture L1290–L1292](ARCHITECTURE.md#L1290-L1292)
  - [ ] 18.2 Qualify embedded call surface — [Architecture L1294–L1296](ARCHITECTURE.md#L1294-L1296)
  - [ ] 18.3 Qualify system browser fallback — [Architecture L1298–L1300](ARCHITECTURE.md#L1298-L1300)
  - [ ] 18.4 Validate call lifecycle — [Architecture L1302–L1304](ARCHITECTURE.md#L1302-L1304)
  - [ ] 18.5 Distinguish signaling and media capabilities — [Architecture L1306–L1308](ARCHITECTURE.md#L1306-L1308)
  - [ ] 18.6 Verify physical devices and browser fixture — [Architecture L1310–L1312](ARCHITECTURE.md#L1310-L1312)
  - [x] 18.7 Record documented call surface — baseline evidence only — [Architecture L1314–L1318](ARCHITECTURE.md#L1314-L1318)

### 19. Template catalog generation and server validation (P1)

- [ ] 19.0 Template catalog generation and server validation — [Architecture L1320–L1326](ARCHITECTURE.md#L1320-L1326)
  - [ ] 19.1 Preserve eight bundled templates — [Architecture L1328–L1330](ARCHITECTURE.md#L1328-L1330)
  - [ ] 19.2 Validate template parameters — [Architecture L1332–L1334](ARCHITECTURE.md#L1332-L1334)
  - [ ] 19.3 Stage manifest fragments graph runbook — [Architecture L1336–L1338](ARCHITECTURE.md#L1336-L1338)
  - [ ] 19.4 Align graph and schema versions — [Architecture L1340–L1342](ARCHITECTURE.md#L1340-L1342)
  - [ ] 19.5 Verify template boot and endpoint smoke — [Architecture L1344–L1346](ARCHITECTURE.md#L1344-L1346)
  - [ ] 19.6 Keep templates maintainable — [Architecture L1348–L1350](ARCHITECTURE.md#L1348-L1350)
  - [ ] 19.7 Validate template catalog schema and version compatibility — [#183](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/183) — [Architecture L1352–L1370](ARCHITECTURE.md#L1352-L1370)
  - [ ] 19.8 Make template generation rollback and collision handling explicit — [#184](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/184) — [Architecture L1372–L1390](ARCHITECTURE.md#L1372-L1390)
  - [ ] 19.9 Add reproducible template server contract fixtures — [#185](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/185) — [Architecture L1392–L1410](ARCHITECTURE.md#L1392-L1410)
  - [x] 19.10 Record template catalog scope — baseline evidence only — [Architecture L1412–L1416](ARCHITECTURE.md#L1412-L1416)

### 20. Native plugin SDK and host contract (P0)

- [ ] 20.0 Native plugin SDK and host contract — [Architecture L1418–L1424](ARCHITECTURE.md#L1418-L1424)
  - [ ] 20.1 Document existing API v2 — [Architecture L1426–L1428](ARCHITECTURE.md#L1426-L1428)
  - [ ] 20.2 Validate manifest and native identity — [Architecture L1430–L1432](ARCHITECTURE.md#L1430-L1432)
  - [ ] 20.3 Separate advisory and enforceable permissions — [Architecture L1434–L1436](ARCHITECTURE.md#L1434-L1436)
  - [ ] 20.4 Define host contribution ownership — [Architecture L1438–L1440](ARCHITECTURE.md#L1438-L1440)
  - [ ] 20.5 Qualify ABI compatibility — [Architecture L1442–L1444](ARCHITECTURE.md#L1442-L1444)
  - [ ] 20.6 Maintain minimal SDK examples — [Architecture L1446–L1448](ARCHITECTURE.md#L1446-L1448)
  - [ ] 20.7 Make native plugin ABI compatibility checks actionable — [#178](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/178) — [Architecture L1450–L1468](ARCHITECTURE.md#L1450-L1468)
  - [ ] 20.8 Clarify native plugin permissions and trust boundaries — [#179](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/179) — [Architecture L1470–L1488](ARCHITECTURE.md#L1470-L1488)
  - [x] 20.9 Record plugin API v2 header — baseline evidence only — [Architecture L1490–L1494](ARCHITECTURE.md#L1490-L1494)

### 21. Plugin installation archive integrity and portability (P0)

- [ ] 21.0 Plugin installation archive integrity and portability — [Architecture L1496–L1502](ARCHITECTURE.md#L1496-L1502)
  - [ ] 21.1 Preserve archive limits — [Architecture L1504–L1506](ARCHITECTURE.md#L1504-L1506)
  - [ ] 21.2 Confine extraction to managed root — [Architecture L1508–L1510](ARCHITECTURE.md#L1508-L1510)
  - [ ] 21.3 Verify package and binary digest — [Architecture L1512–L1514](ARCHITECTURE.md#L1512-L1514)
  - [ ] 21.4 Stage package before publication — [Architecture L1516–L1518](ARCHITECTURE.md#L1516-L1518)
  - [ ] 21.5 Keep plugin upgrade explicit — [Architecture L1520–L1522](ARCHITECTURE.md#L1520-L1522)
  - [ ] 21.6 Bound archive work and cancellation — [Architecture L1524–L1526](ARCHITECTURE.md#L1524-L1526)
  - [ ] 21.7 Qualify malformed and cross-platform fixtures — [Architecture L1528–L1530](ARCHITECTURE.md#L1528-L1530)
  - [ ] 21.8 Verify independent plugin publisher authenticity — [#174](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/174) — [Architecture L1532–L1550](ARCHITECTURE.md#L1532-L1550)
  - [ ] 21.9 Make plugin upgrades transactional with rollback — [#175](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/175) — [Architecture L1552–L1570](ARCHITECTURE.md#L1552-L1570)
  - [ ] 21.10 Fuzz ZIP parsing and decompression boundaries — [#180](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/180) — [Architecture L1572–L1590](ARCHITECTURE.md#L1572-L1590)
  - [ ] 21.11 Test plugin installation portability of filenames — [#181](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/181) — [Architecture L1592–L1610](ARCHITECTURE.md#L1592-L1610)
  - [ ] 21.12 Bound plugin archive import UI latency — [#182](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/182) — [Architecture L1612–L1630](ARCHITECTURE.md#L1612-L1630)

### 22. Plugin activation safe mode and unload lifecycle (P0)

- [ ] 22.0 Plugin activation safe mode and unload lifecycle — [Architecture L1632–L1638](ARCHITECTURE.md#L1632-L1638)
  - [ ] 22.1 Require explicit per-ID enablement — [Architecture L1640–L1642](ARCHITECTURE.md#L1640-L1642)
  - [ ] 22.2 Track initialization phases — [Architecture L1644–L1646](ARCHITECTURE.md#L1644-L1646)
  - [ ] 22.3 Protect startup recovery — [Architecture L1648–L1650](ARCHITECTURE.md#L1648-L1650)
  - [ ] 22.4 Define shutdown ordering — [Architecture L1652–L1654](ARCHITECTURE.md#L1652-L1654)
  - [ ] 22.5 Qualify native failure limitations — [Architecture L1656–L1658](ARCHITECTURE.md#L1656-L1658)
  - [ ] 22.6 Maintain disable/uninstall and cleanup — [Architecture L1660–L1662](ARCHITECTURE.md#L1660-L1662)
  - [ ] 22.7 Handle native plugin unload failures explicitly — [#176](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/176) — [Architecture L1664–L1682](ARCHITECTURE.md#L1664-L1682)
  - [ ] 22.8 Provide safe mode for native plugin startup failures — [#177](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/177) — [Architecture L1684–L1702](ARCHITECTURE.md#L1684-L1702)

### 23. Forge-backed plugin catalog client (P1)

- [ ] 23.0 Forge-backed plugin catalog client — [Architecture L1704–L1710](ARCHITECTURE.md#L1704-L1710)
  - [ ] 23.1 Preserve catalog as metadata source — [Architecture L1712–L1714](ARCHITECTURE.md#L1712-L1714)
  - [ ] 23.2 Validate catalog origin and package URLs — [Architecture L1716–L1718](ARCHITECTURE.md#L1716-L1718)
  - [ ] 23.3 Bound response and page policy — [Architecture L1720–L1722](ARCHITECTURE.md#L1720-L1722)
  - [ ] 23.4 Separate catalog from publisher trust — [Architecture L1724–L1726](ARCHITECTURE.md#L1724-L1726)
  - [ ] 23.5 Qualify refresh lifecycle — [Architecture L1728–L1730](ARCHITECTURE.md#L1728-L1730)
  - [ ] 23.6 Provide detailed compatibility display — [Architecture L1732–L1734](ARCHITECTURE.md#L1732-L1734)
  - [ ] 23.7 Make plugin catalog fetch generation-aware — [#171](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/171) — [Architecture L1736–L1754](ARCHITECTURE.md#L1736-L1754)
  - [ ] 23.8 Guarantee one terminal outcome per catalog request — [#172](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/172) — [Architecture L1756–L1774](ARCHITECTURE.md#L1756-L1774)
  - [ ] 23.9 Add catalog pagination and bounded refresh policy — [#173](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/173) — [Architecture L1776–L1794](ARCHITECTURE.md#L1776-L1794)

### 24. Python SDK panel and generated examples (P1)

- [ ] 24.0 Python SDK panel and generated examples — [Architecture L1796–L1802](ARCHITECTURE.md#L1796-L1802)
  - [ ] 24.1 Generate typed sync/async snippets — [Architecture L1804–L1806](ARCHITECTURE.md#L1804-L1806)
  - [ ] 24.2 Generate enterprise routing safely — [Architecture L1808–L1810](ARCHITECTURE.md#L1808-L1810)
  - [ ] 24.3 Generate optional YoungLion/DDM snippets — [Architecture L1812–L1814](ARCHITECTURE.md#L1812-L1814)
  - [ ] 24.4 Keep secrets outside generated code — [Architecture L1816–L1818](ARCHITECTURE.md#L1816-L1818)
  - [ ] 24.5 Execute interpreter without shell — [Architecture L1820–L1822](ARCHITECTURE.md#L1820-L1822)
  - [ ] 24.6 Qualify installed SDK checks — [Architecture L1824–L1826](ARCHITECTURE.md#L1824-L1826)
  - [ ] 24.7 Align local HTTP policy — [Architecture L1828–L1830](ARCHITECTURE.md#L1828-L1830)
  - [ ] 24.8 Bound Python subprocess output during SDK checks — [#189](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/189) — [Architecture L1832–L1850](ARCHITECTURE.md#L1832-L1850)
  - [ ] 24.9 Align generated Python snippets with endpoint security settings — [#190](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/190) — [Architecture L1852–L1870](ARCHITECTURE.md#L1852-L1870)

### 25. Design system accessibility and settings (P1)

- [ ] 25.0 Design system accessibility and settings — [Architecture L1872–L1878](ARCHITECTURE.md#L1872-L1878)
  - [ ] 25.1 Preserve Amber Gold and Graphite Gray — [Architecture L1880–L1882](ARCHITECTURE.md#L1880-L1882)
  - [ ] 25.2 Qualify responsive shell — [Architecture L1884–L1886](ARCHITECTURE.md#L1884-L1886)
  - [ ] 25.3 Plan complete Light/Dark/System support — [Architecture L1888–L1890](ARCHITECTURE.md#L1888-L1890)
  - [ ] 25.4 Plan localization pipeline — [Architecture L1892–L1894](ARCHITECTURE.md#L1892-L1894)
  - [ ] 25.5 Qualify bounded settings — [Architecture L1896–L1898](ARCHITECTURE.md#L1896-L1898)
  - [ ] 25.6 Qualify keyboard and reduced motion — [Architecture L1900–L1902](ARCHITECTURE.md#L1900-L1902)
  - [ ] 25.7 Maintain consistent error/loading states — [Architecture L1904–L1906](ARCHITECTURE.md#L1904-L1906)

### 26. Performance resource ownership and responsiveness (P1)

- [ ] 26.0 Performance resource ownership and responsiveness — [Architecture L1908–L1914](ARCHITECTURE.md#L1908-L1914)
  - [ ] 26.1 Establish workload and metrics — [Architecture L1916–L1918](ARCHITECTURE.md#L1916-L1918)
  - [ ] 26.2 Offload bounded eligible work — [Architecture L1920–L1922](ARCHITECTURE.md#L1920-L1922)
  - [ ] 26.3 Lazy load optional modules — [Architecture L1924–L1926](ARCHITECTURE.md#L1924-L1926)
  - [ ] 26.4 Unload inactive resources — [Architecture L1928–L1930](ARCHITECTURE.md#L1928-L1930)
  - [ ] 26.5 Use adaptive selection only after profiling — [Architecture L1932–L1934](ARCHITECTURE.md#L1932-L1934)
  - [ ] 26.6 Bound request and task queues — [Architecture L1936–L1938](ARCHITECTURE.md#L1936-L1938)
  - [ ] 26.7 Measure native performance separately — [Architecture L1940–L1942](ARCHITECTURE.md#L1940-L1942)
  - [x] 26.8 Record native request worker declaration — baseline evidence only — [Architecture L1944–L1948](ARCHITECTURE.md#L1944-L1948)

### 27. Cross-platform build tests and server contract (P0)

- [ ] 27.0 Cross-platform build tests and server contract — [Architecture L1950–L1956](ARCHITECTURE.md#L1950-L1956)
  - [ ] 27.1 Qualify clean C++20 build — [Architecture L1958–L1960](ARCHITECTURE.md#L1958-L1960)
  - [ ] 27.2 Maintain core and UI tests — [Architecture L1962–L1964](ARCHITECTURE.md#L1962-L1964)
  - [ ] 27.3 Run pinned main server contract — [Architecture L1966–L1968](ARCHITECTURE.md#L1966-L1968)
  - [ ] 27.4 Qualify six native build targets — [Architecture L1970–L1972](ARCHITECTURE.md#L1970-L1972)
  - [ ] 27.5 Maintain sanitizers and CodeQL — [Architecture L1974–L1976](ARCHITECTURE.md#L1974-L1976)
  - [ ] 27.6 Verify ownership and manifest — [Architecture L1978–L1980](ARCHITECTURE.md#L1978-L1980)
  - [x] 27.7 Record historical build evidence — baseline evidence only — [Architecture L1982–L1986](ARCHITECTURE.md#L1982-L1986)

### 28. Installer portable packages and upgrade integrity (P0)

- [ ] 28.0 Installer portable packages and upgrade integrity — [Architecture L1988–L1994](ARCHITECTURE.md#L1988-L1994)
  - [ ] 28.1 Qualify Linux portable runtime — [Architecture L1996–L1998](ARCHITECTURE.md#L1996-L1998)
  - [ ] 28.2 Qualify Linux QtIFW tools — [Architecture L2000–L2004](ARCHITECTURE.md#L2000-L2004)
  - [ ] 28.3 Qualify Windows installer — [Architecture L2006–L2008](ARCHITECTURE.md#L2006-L2008)
  - [ ] 28.4 Qualify macOS DMG and runtime — [Architecture L2010–L2012](ARCHITECTURE.md#L2010-L2012)
  - [ ] 28.5 Preserve installer visual design — [Architecture L2014–L2016](ARCHITECTURE.md#L2014-L2016)
  - [ ] 28.6 Verify upgrades and uninstall — [Architecture L2018–L2020](ARCHITECTURE.md#L2018-L2020)
  - [ ] 28.7 Validate artifact structure and provenance — [Architecture L2022–L2024](ARCHITECTURE.md#L2022-L2024)
  - [ ] 28.8 Gate desktop releases on clean-machine installer and upgrade tests — [#191](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/191) — [Architecture L2026–L2044](ARCHITECTURE.md#L2026-L2044)
  - [x] 28.9 Record artifact validation contract — baseline evidence only — [Architecture L2046–L2050](ARCHITECTURE.md#L2046-L2050)

### 29. Release integrity distribution and license (P0)

- [ ] 29.0 Release integrity distribution and license — [Architecture L2052–L2058](ARCHITECTURE.md#L2052-L2058)
  - [x] 29.1 Record published component baseline — baseline evidence only — [Architecture L2060–L2064](ARCHITECTURE.md#L2060-L2064)
  - [ ] 29.2 Validate exact build and publication — [Architecture L2066–L2068](ARCHITECTURE.md#L2066-L2068)
  - [ ] 29.3 Inventory runtime and notices — [Architecture L2070–L2072](ARCHITECTURE.md#L2070-L2072)
  - [ ] 29.4 Preserve license terms — [Architecture L2074–L2076](ARCHITECTURE.md#L2074-L2076)
  - [ ] 29.5 Coordinate component manifest — [Architecture L2078–L2080](ARCHITECTURE.md#L2078-L2080)
  - [ ] 29.6 Optimize distribution safely — [Architecture L2082–L2084](ARCHITECTURE.md#L2082-L2084)
  - [ ] 29.7 Document install and rollback — [Architecture L2086–L2088](ARCHITECTURE.md#L2086-L2088)

### 30. Security privacy and failure recovery (P0)

- [ ] 30.0 Security privacy and failure recovery — [Architecture L2090–L2096](ARCHITECTURE.md#L2090-L2096)
  - [ ] 30.1 Maintain trust boundary inventory — [Architecture L2098–L2100](ARCHITECTURE.md#L2098-L2100)
  - [ ] 30.2 Keep server authorization authoritative — [Architecture L2102–L2104](ARCHITECTURE.md#L2102-L2104)
  - [ ] 30.3 Protect credential and user data — [Architecture L2106–L2108](ARCHITECTURE.md#L2106-L2108)
  - [ ] 30.4 Fault-inject local and remote operations — [Architecture L2110–L2112](ARCHITECTURE.md#L2110-L2112)
  - [ ] 30.5 Qualify safe startup and rollback — [Architecture L2114–L2116](ARCHITECTURE.md#L2114-L2116)
  - [ ] 30.6 Maintain vulnerability reporting policy — [Architecture L2118–L2120](ARCHITECTURE.md#L2118-L2120)

### 31. Long-term product direction and governance (P2)

- [ ] 31.0 Long-term product direction and governance — [Architecture L2122–L2128](ARCHITECTURE.md#L2122-L2128)
  - [ ] 31.1 Maintain stable brief identities — [Architecture L2130–L2132](ARCHITECTURE.md#L2130-L2132)
  - [ ] 31.2 Plan richer visual authoring — [Architecture L2134–L2136](ARCHITECTURE.md#L2134-L2136)
  - [ ] 31.3 Plan graph extensibility safely — [Architecture L2138–L2140](ARCHITECTURE.md#L2138-L2140)
  - [ ] 31.4 Plan optional isolated extension host — [Architecture L2142–L2144](ARCHITECTURE.md#L2142-L2144)
  - [ ] 31.5 Plan richer team and project workflows — [Architecture L2146–L2148](ARCHITECTURE.md#L2146-L2148)
  - [ ] 31.6 Plan stable native release — [Architecture L2150–L2152](ARCHITECTURE.md#L2150-L2152)
  - [ ] 31.7 Respect centralized governance — [Architecture L2154–L2156](ARCHITECTURE.md#L2154-L2156)

## Open issue coverage

| Issue | Primary brief |
| --- | --- |
| [#141](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/141) | 2.7 |
| [#142](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/142) | 2.8 |
| [#143](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/143) | 2.9 |
| [#147](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/147) | 2.10 |
| [#144](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/144) | 3.7 |
| [#145](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/145) | 3.8 |
| [#148](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/148) | 3.9 |
| [#146](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/146) | 4.7 |
| [#149](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/149) | 4.8 |
| [#150](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/150) | 4.9 |
| [#161](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/161) | 5.7 |
| [#151](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/151) | 6.8 |
| [#152](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/152) | 6.9 |
| [#160](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/160) | 6.10 |
| [#154](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/154) | 7.7 |
| [#155](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/155) | 7.8 |
| [#156](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/156) | 7.9 |
| [#157](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/157) | 8.7 |
| [#153](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/153) | 9.8 |
| [#158](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/158) | 9.9 |
| [#159](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/159) | 9.10 |
| [#163](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/163) | 10.7 |
| [#164](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/164) | 10.8 |
| [#165](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/165) | 11.8 |
| [#166](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/166) | 11.9 |
| [#167](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/167) | 11.10 |
| [#168](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/168) | 11.11 |
| [#170](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/170) | 11.12 |
| [#169](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/169) | 12.7 |
| [#162](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/162) | 13.7 |
| [#187](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/187) | 14.7 |
| [#186](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/186) | 15.7 |
| [#188](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/188) | 17.7 |
| [#183](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/183) | 19.7 |
| [#184](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/184) | 19.8 |
| [#185](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/185) | 19.9 |
| [#178](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/178) | 20.7 |
| [#179](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/179) | 20.8 |
| [#174](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/174) | 21.8 |
| [#175](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/175) | 21.9 |
| [#180](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/180) | 21.10 |
| [#181](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/181) | 21.11 |
| [#182](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/182) | 21.12 |
| [#176](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/176) | 22.7 |
| [#177](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/177) | 22.8 |
| [#171](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/171) | 23.7 |
| [#172](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/172) | 23.8 |
| [#173](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/173) | 23.9 |
| [#189](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/189) | 24.8 |
| [#190](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/190) | 24.9 |
| [#191](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/191) | 28.8 |

## Evidence maintenance

Material GPT-6.2 documentation assistance recorded; maintainer review and actual tests pending. Keep branch-local docs and canonical server references consistent. Regenerate MANIFEST.sha256 after every change. No issue, PR or release mutation.
