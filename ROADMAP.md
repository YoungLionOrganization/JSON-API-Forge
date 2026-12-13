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
  - [ ] 2.8 Bound local document loading before allocating buffers — [#142](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/142) — [Architecture L133–L151](ARCHITECTURE.md#L133-L151)
  - [ ] 2.9 Enforce local workspace filesystem confinement — [#143](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/143) — [Architecture L153–L171](ARCHITECTURE.md#L153-L171)
  - [ ] 2.10 Make local project creation transactional — [#147](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/147) — [Architecture L173–L191](ARCHITECTURE.md#L173-L191)

### 3. Document codec JSON and authoritative validation (P0)

- [ ] 3.0 Document codec JSON and authoritative validation — [Architecture L193–L199](ARCHITECTURE.md#L193-L199)
  - [ ] 3.1 Keep document bytes and revision consistent — [Architecture L201–L203](ARCHITECTURE.md#L201-L203)
  - [ ] 3.2 Bound parser resources — [Architecture L205–L207](ARCHITECTURE.md#L205-L207)
  - [ ] 3.3 Preserve JSON type fidelity — [Architecture L209–L211](ARCHITECTURE.md#L209-L211)
  - [ ] 3.4 Separate structural and semantic validation — [Architecture L213–L215](ARCHITECTURE.md#L213-L215)
  - [ ] 3.5 Pin schema compatibility — [Architecture L217–L219](ARCHITECTURE.md#L217-L219)
  - [ ] 3.6 Retain source and error identity — [Architecture L221–L223](ARCHITECTURE.md#L221-L223)
  - [ ] 3.7 Reject ambiguous duplicate JSON object members before editing — [#144](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/144) — [Architecture L225–L243](ARCHITECTURE.md#L225-L243)
  - [ ] 3.8 Validate UTF-8 before converting local documents to editor text — [#145](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/145) — [Architecture L245–L263](ARCHITECTURE.md#L245-L263)
  - [ ] 3.9 Validate local projects against authoritative server schemas — [#148](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/148) — [Architecture L265–L283](ARCHITECTURE.md#L265-L283)

### 4. Document transactions revisions and recovery (P0)

- [ ] 4.0 Document transactions revisions and recovery — [Architecture L285–L291](ARCHITECTURE.md#L285-L291)
  - [ ] 4.1 Model base working and remote revisions — [Architecture L293–L295](ARCHITECTURE.md#L293-L295)
  - [ ] 4.2 Serialize save ownership — [Architecture L297–L299](ARCHITECTURE.md#L297-L299)
  - [ ] 4.3 Guard local and remote conflict handling — [Architecture L301–L303](ARCHITECTURE.md#L301-L303)
  - [ ] 4.4 Preserve mode-specific undo contract — [Architecture L305–L307](ARCHITECTURE.md#L305-L307)
  - [ ] 4.5 Define recovery journal policy — [Architecture L309–L311](ARCHITECTURE.md#L309-L311)
  - [ ] 4.6 Test failure after commit — [Architecture L313–L315](ARCHITECTURE.md#L313-L315)
  - [ ] 4.7 Add crash-recovery journal for unsaved documents — [#146](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/146) — [Architecture L317–L335](ARCHITECTURE.md#L317-L335)
  - [ ] 4.8 Provide explicit three-way merge for remote revision conflicts — [#149](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/149) — [Architecture L337–L355](ARCHITECTURE.md#L337-L355)
  - [ ] 4.9 Verify cross-mode undo and redo semantics — [#150](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/150) — [Architecture L357–L375](ARCHITECTURE.md#L357-L375)

### 5. Code editor and diagnostics (P1)

- [ ] 5.0 Code editor and diagnostics — [Architecture L377–L383](ARCHITECTURE.md#L377-L383)
  - [ ] 5.1 Preserve native code editing — [Architecture L385–L387](ARCHITECTURE.md#L385-L387)
  - [ ] 5.2 Map validation to source positions — [Architecture L389–L391](ARCHITECTURE.md#L389-L391)
  - [ ] 5.3 Support bounded large-document experience — [Architecture L393–L395](ARCHITECTURE.md#L393-L395)
  - [ ] 5.4 Keep editing and validation distinct — [Architecture L397–L399](ARCHITECTURE.md#L397-L399)
  - [ ] 5.5 Provide search and navigation direction — [Architecture L401–L403](ARCHITECTURE.md#L401-L403)
  - [ ] 5.6 Qualify accessibility and editor shortcuts — [Architecture L405–L407](ARCHITECTURE.md#L405-L407)
  - [ ] 5.7 Expose validation errors inline in the code editor — [#161](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/161) — [Architecture L409–L427](ARCHITECTURE.md#L409-L427)

### 6. Visual designer typed form and document tree (P1)

- [ ] 6.0 Visual designer typed form and document tree — [Architecture L429–L435](ARCHITECTURE.md#L429-L435)
  - [ ] 6.1 Preserve searchable component palette — [Architecture L437–L439](ARCHITECTURE.md#L437-L439)
  - [ ] 6.2 Keep recursive outline identity — [Architecture L441–L443](ARCHITECTURE.md#L441-L443)
  - [ ] 6.3 Validate typed property editor — [Architecture L445–L447](ARCHITECTURE.md#L445-L447)
  - [ ] 6.4 Qualify duplicate and array operations — [Architecture L449–L451](ARCHITECTURE.md#L449-L451)
  - [ ] 6.5 Maintain shared code/visual document — [Architecture L453–L455](ARCHITECTURE.md#L453-L455)
  - [ ] 6.6 Bound designer history and rendering — [Architecture L457–L459](ARCHITECTURE.md#L457-L459)
  - [ ] 6.7 Verify drag/drop and keyboard alternatives — [Architecture L461–L463](ARCHITECTURE.md#L461-L463)
  - [ ] 6.8 Bound visual designer undo history by bytes — [#151](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/151) — [Architecture L465–L483](ARCHITECTURE.md#L465-L483)
  - [ ] 6.9 Virtualize or incrementally update the visual document tree — [#152](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/152) — [Architecture L485–L503](ARCHITECTURE.md#L485-L503)
  - [ ] 6.10 Support safe structural renaming in the visual designer — [#160](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/160) — [Architecture L505–L523](ARCHITECTURE.md#L505-L523)

### 7. Graph document schema and model invariants (P0)

- [ ] 7.0 Graph document schema and model invariants — [Architecture L525–L531](ARCHITECTURE.md#L525-L531)
  - [ ] 7.1 Preserve graph storage contract — [Architecture L533–L535](ARCHITECTURE.md#L533-L535)
  - [ ] 7.2 Validate node and edge identity — [Architecture L537–L539](ARCHITECTURE.md#L537-L539)
  - [ ] 7.3 Reject cycles and invalid fan-in — [Architecture L541–L543](ARCHITECTURE.md#L541-L543)
  - [ ] 7.4 Separate executable and design nodes — [Architecture L545–L547](ARCHITECTURE.md#L545-L547)
  - [ ] 7.5 Qualify graph import and recovery — [Architecture L549–L551](ARCHITECTURE.md#L549-L551)
  - [ ] 7.6 Maintain canonical graph schema parity — [Architecture L553–L555](ARCHITECTURE.md#L553-L555)
  - [ ] 7.7 Validate graph property schemas before compilation — [#154](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/154) — [Architecture L557–L575](ARCHITECTURE.md#L557-L575)
  - [ ] 7.8 Add graph schema version migration and recovery — [#155](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/155) — [Architecture L577–L595](ARCHITECTURE.md#L577-L595)
  - [ ] 7.9 Validate graph port compatibility in the connection UI — [#156](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/156) — [Architecture L597–L615](ARCHITECTURE.md#L597-L615)
  - [x] 7.10 Record graph design boundary — baseline evidence only — [Architecture L617–L621](ARCHITECTURE.md#L617-L621)

### 8. Graph compiler and operation preview (P0)

- [ ] 8.0 Graph compiler and operation preview — [Architecture L623–L629](ARCHITECTURE.md#L623-L629)
  - [ ] 8.1 Compile deterministic config fragment — [Architecture L631–L633](ARCHITECTURE.md#L631-L633)
  - [ ] 8.2 Reject unsupported graph semantics — [Architecture L635–L637](ARCHITECTURE.md#L635-L637)
  - [ ] 8.3 Validate authorization and effect intent — [Architecture L639–L641](ARCHITECTURE.md#L639-L641)
  - [ ] 8.4 Separate preview and apply — [Architecture L643–L645](ARCHITECTURE.md#L643-L645)
  - [ ] 8.5 Qualify compile server contract — [Architecture L647–L649](ARCHITECTURE.md#L647-L649)
  - [ ] 8.6 Define compiler extension policy — [Architecture L651–L653](ARCHITECTURE.md#L651-L653)
  - [ ] 8.7 Make graph compilation diagnostics traceable to source nodes — [#157](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/157) — [Architecture L655–L673](ARCHITECTURE.md#L655-L673)

### 9. Graph interaction undo and layout (P1)

- [ ] 9.0 Graph interaction undo and layout — [Architecture L675–L681](ARCHITECTURE.md#L675-L681)
  - [ ] 9.1 Preserve native canvas navigation — [Architecture L683–L685](ARCHITECTURE.md#L683-L685)
  - [ ] 9.2 Define editing transaction boundaries — [Architecture L687–L689](ARCHITECTURE.md#L687-L689)
  - [ ] 9.3 Qualify wire interaction — [Architecture L691–L693](ARCHITECTURE.md#L691-L693)
  - [ ] 9.4 Preserve graph selection and viewport — [Architecture L695–L697](ARCHITECTURE.md#L695-L697)
  - [ ] 9.5 Bound scene resources — [Architecture L699–L701](ARCHITECTURE.md#L699-L701)
  - [ ] 9.6 Qualify deterministic auto layout — [Architecture L703–L705](ARCHITECTURE.md#L703-L705)
  - [ ] 9.7 Qualify clipboard as untrusted graph fragment — [Architecture L707–L709](ARCHITECTURE.md#L707-L709)
  - [ ] 9.8 Add graph editor undo and redo transactions — [#153](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/153) — [Architecture L711–L729](ARCHITECTURE.md#L711-L729)
  - [ ] 9.9 Make graph auto-layout deterministic and collision-aware — [#158](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/158) — [Architecture L731–L749](ARCHITECTURE.md#L731-L749)
  - [ ] 9.10 Add graph clipboard copy and paste with identity remapping — [#159](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/159) — [Architecture L751–L769](ARCHITECTURE.md#L751-L769)

### 10. Remote connection profiles and TLS trust (P0)

- [ ] 10.0 Remote connection profiles and TLS trust — [Architecture L771–L777](ARCHITECTURE.md#L771-L777)
  - [ ] 10.1 Validate endpoint canonical identity — [Architecture L779–L781](ARCHITECTURE.md#L779-L781)
  - [ ] 10.2 Separate saved preferences from secrets — [Architecture L783–L785](ARCHITECTURE.md#L783-L785)
  - [ ] 10.3 Reject insecure transport downgrade — [Architecture L787–L789](ARCHITECTURE.md#L787-L789)
  - [ ] 10.4 Handle cPanel cold start honestly — [Architecture L791–L793](ARCHITECTURE.md#L791-L793)
  - [ ] 10.5 Freeze origin and session generation — [Architecture L795–L797](ARCHITECTURE.md#L795-L797)
  - [ ] 10.6 Qualify connection diagnostics — [Architecture L799–L801](ARCHITECTURE.md#L799-L801)
  - [ ] 10.7 Add typed connection profile and secret storage policy — [#163](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/163) — [Architecture L803–L821](ARCHITECTURE.md#L803-L821)
  - [ ] 10.8 Allow explicit trusted enterprise CA configuration — [#164](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/164) — [Architecture L823–L841](ARCHITECTURE.md#L823-L841)

### 11. ApiClient transport scheduling and response contract (P0)

- [ ] 11.0 ApiClient transport scheduling and response contract — [Architecture L843–L849](ARCHITECTURE.md#L843-L849)
  - [ ] 11.1 Encode route segments safely — [Architecture L851–L853](ARCHITECTURE.md#L851-L853)
  - [ ] 11.2 Separate safe retry from mutation — [Architecture L855–L857](ARCHITECTURE.md#L855-L857)
  - [ ] 11.3 Apply generation-aware request ownership — [Architecture L859–L861](ARCHITECTURE.md#L859-L861)
  - [ ] 11.4 Bound network input and aggregate buffers — [Architecture L863–L865](ARCHITECTURE.md#L863-L865)
  - [ ] 11.5 Validate response before state changes — [Architecture L867–L869](ARCHITECTURE.md#L867-L869)
  - [ ] 11.6 Qualify timeout and retry preferences — [Architecture L871–L873](ARCHITECTURE.md#L871-L873)
  - [ ] 11.7 Propagate request correlation — [Architecture L875–L877](ARCHITECTURE.md#L875-L877)
  - [ ] 11.8 Honor server throttling hints for safe GET retries — [#165](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/165) — [Architecture L879–L897](ARCHITECTURE.md#L879-L897)
  - [ ] 11.9 Enforce total API request deadline across retries — [#166](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/166) — [Architecture L899–L917](ARCHITECTURE.md#L899-L917)
  - [ ] 11.10 Bound aggregate concurrent response buffers — [#167](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/167) — [Architecture L919–L937](ARCHITECTURE.md#L919-L937)
  - [ ] 11.11 Validate response shape per API operation — [#168](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/168) — [Architecture L939–L957](ARCHITECTURE.md#L939-L957)
  - [ ] 11.12 Add operation-level request correlation diagnostics — [#170](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/170) — [Architecture L959–L977](ARCHITECTURE.md#L959-L977)
  - [x] 11.13 Record transport preference defaults — baseline evidence only — [Architecture L979–L983](ARCHITECTURE.md#L979-L983)

### 12. Authentication sessions founder and recovery (P0)

- [ ] 12.0 Authentication sessions founder and recovery — [Architecture L985–L991](ARCHITECTURE.md#L985-L991)
  - [ ] 12.1 Keep Founder setup one time — [Architecture L993–L995](ARCHITECTURE.md#L993-L995)
  - [ ] 12.2 Qualify worker login and invitation — [Architecture L997–L999](ARCHITECTURE.md#L997-L999)
  - [ ] 12.3 Adopt validated session only — [Architecture L1001–L1003](ARCHITECTURE.md#L1001-L1003)
  - [ ] 12.4 Handle 401 and expired credentials — [Architecture L1005–L1007](ARCHITECTURE.md#L1005-L1007)
  - [ ] 12.5 Qualify logout and disconnect — [Architecture L1009–L1011](ARCHITECTURE.md#L1009-L1011)
  - [ ] 12.6 Keep UI permission hints nonauthoritative — [Architecture L1013–L1015](ARCHITECTURE.md#L1013-L1015)
  - [ ] 12.7 Make authentication expiry recovery preserve unsaved work — [#169](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/169) — [Architecture L1017–L1035](ARCHITECTURE.md#L1017-L1035)

### 13. Project browser navigation and remote validation (P1)

- [ ] 13.0 Project browser navigation and remote validation — [Architecture L1037–L1043](ARCHITECTURE.md#L1037-L1043)
  - [ ] 13.1 Preserve project/document selection — [Architecture L1045–L1047](ARCHITECTURE.md#L1045-L1047)
  - [ ] 13.2 Validate project and document listing — [Architecture L1049–L1051](ARCHITECTURE.md#L1049-L1051)
  - [ ] 13.3 Qualify remote document save lifecycle — [Architecture L1053–L1055](ARCHITECTURE.md#L1053-L1055)
  - [ ] 13.4 Handle server-disabled features — [Architecture L1057–L1059](ARCHITECTURE.md#L1057-L1059)
  - [ ] 13.5 Provide scoped remote project creation — [Architecture L1061–L1063](ARCHITECTURE.md#L1061-L1063)
  - [ ] 13.6 Qualify workspace switching and cancel — [Architecture L1065–L1067](ARCHITECTURE.md#L1065-L1067)
  - [ ] 13.7 Preserve editor navigation state when refreshing document lists — [#162](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/162) — [Architecture L1069–L1087](ARCHITECTURE.md#L1069-L1087)

### 14. Team roles member administration and invitations (P0)

- [ ] 14.0 Team roles member administration and invitations — [Architecture L1089–L1095](ARCHITECTURE.md#L1089-L1095)
  - [ ] 14.1 Display member profile and effective scope — [Architecture L1097–L1099](ARCHITECTURE.md#L1097-L1099)
  - [ ] 14.2 Create delegated roles within bounds — [Architecture L1101–L1103](ARCHITECTURE.md#L1101-L1103)
  - [ ] 14.3 Update memberships transactionally — [Architecture L1105–L1107](ARCHITECTURE.md#L1105-L1107)
  - [ ] 14.4 Protect invitation lifecycle — [Architecture L1109–L1111](ARCHITECTURE.md#L1109-L1111)
  - [ ] 14.5 Qualify Founder restrictions — [Architecture L1113–L1115](ARCHITECTURE.md#L1113-L1115)
  - [ ] 14.6 Expose safe audit review — [Architecture L1117–L1119](ARCHITECTURE.md#L1117-L1119)
  - [ ] 14.7 Protect invitation tokens copied to clipboard — [#187](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/187) — [Architecture L1121–L1139](ARCHITECTURE.md#L1121-L1139)

### 15. Spaces chat notes and collaboration (P1)

- [ ] 15.0 Spaces chat notes and collaboration — [Architecture L1141–L1147](ARCHITECTURE.md#L1141-L1147)
  - [ ] 15.1 Qualify spaces availability — [Architecture L1149–L1151](ARCHITECTURE.md#L1149-L1151)
  - [ ] 15.2 Preserve room identity — [Architecture L1153–L1155](ARCHITECTURE.md#L1153-L1155)
  - [ ] 15.3 Keep composer pinned and responsive — [Architecture L1157–L1159](ARCHITECTURE.md#L1157-L1159)
  - [ ] 15.4 Qualify notes editing — [Architecture L1161–L1163](ARCHITECTURE.md#L1161-L1163)
  - [ ] 15.5 Validate rich message display — [Architecture L1165–L1167](ARCHITECTURE.md#L1165-L1167)
  - [ ] 15.6 Bound refresh and background work — [Architecture L1169–L1171](ARCHITECTURE.md#L1169-L1171)
  - [ ] 15.7 Add complete collaboration message history navigation — [#186](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/186) — [Architecture L1173–L1191](ARCHITECTURE.md#L1173-L1191)

### 16. Attachment transfers and local file safety (P0)

- [ ] 16.0 Attachment transfers and local file safety — [Architecture L1193–L1199](ARCHITECTURE.md#L1193-L1199)
  - [ ] 16.1 Select explicit local file — [Architecture L1201–L1203](ARCHITECTURE.md#L1201-L1203)
  - [ ] 16.2 Bound transfer and progress — [Architecture L1205–L1207](ARCHITECTURE.md#L1205-L1207)
  - [ ] 16.3 Validate download destination — [Architecture L1209–L1211](ARCHITECTURE.md#L1209-L1211)
  - [ ] 16.4 Verify integrity and outcome — [Architecture L1213–L1215](ARCHITECTURE.md#L1213-L1215)
  - [ ] 16.5 Keep attachments scoped — [Architecture L1217–L1219](ARCHITECTURE.md#L1217-L1219)
  - [ ] 16.6 Qualify concurrent transfer shutdown — [Architecture L1221–L1223](ARCHITECTURE.md#L1221-L1223)

### 17. Read-only database browser and audit (P0)

- [ ] 17.0 Read-only database browser and audit — [Architecture L1225–L1231](ARCHITECTURE.md#L1225-L1231)
  - [ ] 17.1 Expose only server-declared resources — [Architecture L1233–L1235](ARCHITECTURE.md#L1233-L1235)
  - [ ] 17.2 Validate table and column metadata — [Architecture L1237–L1239](ARCHITECTURE.md#L1237-L1239)
  - [ ] 17.3 Bound page retrieval and rendering — [Architecture L1241–L1243](ARCHITECTURE.md#L1241-L1243)
  - [ ] 17.4 Preserve ordering and pagination context — [Architecture L1245–L1247](ARCHITECTURE.md#L1245-L1247)
  - [ ] 17.5 Qualify audit filters and access — [Architecture L1249–L1251](ARCHITECTURE.md#L1249-L1251)
  - [ ] 17.6 Test read-only guarantee — [Architecture L1253–L1255](ARCHITECTURE.md#L1253-L1255)
  - [ ] 17.7 Add database browser pagination and stable row identity — [#188](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/188) — [Architecture L1257–L1275](ARCHITECTURE.md#L1257-L1275)

### 18. Voice video calls and WebEngine lifecycle (P1)

- [ ] 18.0 Voice video calls and WebEngine lifecycle — [Architecture L1277–L1283](ARCHITECTURE.md#L1277-L1283)
  - [ ] 18.1 Use scoped one-time call ticket — [Architecture L1285–L1287](ARCHITECTURE.md#L1285-L1287)
  - [ ] 18.2 Qualify embedded call surface — [Architecture L1289–L1291](ARCHITECTURE.md#L1289-L1291)
  - [ ] 18.3 Qualify system browser fallback — [Architecture L1293–L1295](ARCHITECTURE.md#L1293-L1295)
  - [ ] 18.4 Validate call lifecycle — [Architecture L1297–L1299](ARCHITECTURE.md#L1297-L1299)
  - [ ] 18.5 Distinguish signaling and media capabilities — [Architecture L1301–L1303](ARCHITECTURE.md#L1301-L1303)
  - [ ] 18.6 Verify physical devices and browser fixture — [Architecture L1305–L1307](ARCHITECTURE.md#L1305-L1307)
  - [x] 18.7 Record documented call surface — baseline evidence only — [Architecture L1309–L1313](ARCHITECTURE.md#L1309-L1313)

### 19. Template catalog generation and server validation (P1)

- [ ] 19.0 Template catalog generation and server validation — [Architecture L1315–L1321](ARCHITECTURE.md#L1315-L1321)
  - [ ] 19.1 Preserve eight bundled templates — [Architecture L1323–L1325](ARCHITECTURE.md#L1323-L1325)
  - [ ] 19.2 Validate template parameters — [Architecture L1327–L1329](ARCHITECTURE.md#L1327-L1329)
  - [ ] 19.3 Stage manifest fragments graph runbook — [Architecture L1331–L1333](ARCHITECTURE.md#L1331-L1333)
  - [ ] 19.4 Align graph and schema versions — [Architecture L1335–L1337](ARCHITECTURE.md#L1335-L1337)
  - [ ] 19.5 Verify template boot and endpoint smoke — [Architecture L1339–L1341](ARCHITECTURE.md#L1339-L1341)
  - [ ] 19.6 Keep templates maintainable — [Architecture L1343–L1345](ARCHITECTURE.md#L1343-L1345)
  - [ ] 19.7 Validate template catalog schema and version compatibility — [#183](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/183) — [Architecture L1347–L1365](ARCHITECTURE.md#L1347-L1365)
  - [ ] 19.8 Make template generation rollback and collision handling explicit — [#184](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/184) — [Architecture L1367–L1385](ARCHITECTURE.md#L1367-L1385)
  - [ ] 19.9 Add reproducible template server contract fixtures — [#185](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/185) — [Architecture L1387–L1405](ARCHITECTURE.md#L1387-L1405)
  - [x] 19.10 Record template catalog scope — baseline evidence only — [Architecture L1407–L1411](ARCHITECTURE.md#L1407-L1411)

### 20. Native plugin SDK and host contract (P0)

- [ ] 20.0 Native plugin SDK and host contract — [Architecture L1413–L1419](ARCHITECTURE.md#L1413-L1419)
  - [ ] 20.1 Document existing API v2 — [Architecture L1421–L1423](ARCHITECTURE.md#L1421-L1423)
  - [ ] 20.2 Validate manifest and native identity — [Architecture L1425–L1427](ARCHITECTURE.md#L1425-L1427)
  - [ ] 20.3 Separate advisory and enforceable permissions — [Architecture L1429–L1431](ARCHITECTURE.md#L1429-L1431)
  - [ ] 20.4 Define host contribution ownership — [Architecture L1433–L1435](ARCHITECTURE.md#L1433-L1435)
  - [ ] 20.5 Qualify ABI compatibility — [Architecture L1437–L1439](ARCHITECTURE.md#L1437-L1439)
  - [ ] 20.6 Maintain minimal SDK examples — [Architecture L1441–L1443](ARCHITECTURE.md#L1441-L1443)
  - [ ] 20.7 Make native plugin ABI compatibility checks actionable — [#178](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/178) — [Architecture L1445–L1463](ARCHITECTURE.md#L1445-L1463)
  - [ ] 20.8 Clarify native plugin permissions and trust boundaries — [#179](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/179) — [Architecture L1465–L1483](ARCHITECTURE.md#L1465-L1483)
  - [x] 20.9 Record plugin API v2 header — baseline evidence only — [Architecture L1485–L1489](ARCHITECTURE.md#L1485-L1489)

### 21. Plugin installation archive integrity and portability (P0)

- [ ] 21.0 Plugin installation archive integrity and portability — [Architecture L1491–L1497](ARCHITECTURE.md#L1491-L1497)
  - [ ] 21.1 Preserve archive limits — [Architecture L1499–L1501](ARCHITECTURE.md#L1499-L1501)
  - [ ] 21.2 Confine extraction to managed root — [Architecture L1503–L1505](ARCHITECTURE.md#L1503-L1505)
  - [ ] 21.3 Verify package and binary digest — [Architecture L1507–L1509](ARCHITECTURE.md#L1507-L1509)
  - [ ] 21.4 Stage package before publication — [Architecture L1511–L1513](ARCHITECTURE.md#L1511-L1513)
  - [ ] 21.5 Keep plugin upgrade explicit — [Architecture L1515–L1517](ARCHITECTURE.md#L1515-L1517)
  - [ ] 21.6 Bound archive work and cancellation — [Architecture L1519–L1521](ARCHITECTURE.md#L1519-L1521)
  - [ ] 21.7 Qualify malformed and cross-platform fixtures — [Architecture L1523–L1525](ARCHITECTURE.md#L1523-L1525)
  - [ ] 21.8 Verify independent plugin publisher authenticity — [#174](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/174) — [Architecture L1527–L1545](ARCHITECTURE.md#L1527-L1545)
  - [ ] 21.9 Make plugin upgrades transactional with rollback — [#175](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/175) — [Architecture L1547–L1565](ARCHITECTURE.md#L1547-L1565)
  - [ ] 21.10 Fuzz ZIP parsing and decompression boundaries — [#180](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/180) — [Architecture L1567–L1585](ARCHITECTURE.md#L1567-L1585)
  - [ ] 21.11 Test plugin installation portability of filenames — [#181](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/181) — [Architecture L1587–L1605](ARCHITECTURE.md#L1587-L1605)
  - [ ] 21.12 Bound plugin archive import UI latency — [#182](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/182) — [Architecture L1607–L1625](ARCHITECTURE.md#L1607-L1625)

### 22. Plugin activation safe mode and unload lifecycle (P0)

- [ ] 22.0 Plugin activation safe mode and unload lifecycle — [Architecture L1627–L1633](ARCHITECTURE.md#L1627-L1633)
  - [ ] 22.1 Require explicit per-ID enablement — [Architecture L1635–L1637](ARCHITECTURE.md#L1635-L1637)
  - [ ] 22.2 Track initialization phases — [Architecture L1639–L1641](ARCHITECTURE.md#L1639-L1641)
  - [ ] 22.3 Protect startup recovery — [Architecture L1643–L1645](ARCHITECTURE.md#L1643-L1645)
  - [ ] 22.4 Define shutdown ordering — [Architecture L1647–L1649](ARCHITECTURE.md#L1647-L1649)
  - [ ] 22.5 Qualify native failure limitations — [Architecture L1651–L1653](ARCHITECTURE.md#L1651-L1653)
  - [ ] 22.6 Maintain disable/uninstall and cleanup — [Architecture L1655–L1657](ARCHITECTURE.md#L1655-L1657)
  - [ ] 22.7 Handle native plugin unload failures explicitly — [#176](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/176) — [Architecture L1659–L1677](ARCHITECTURE.md#L1659-L1677)
  - [ ] 22.8 Provide safe mode for native plugin startup failures — [#177](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/177) — [Architecture L1679–L1697](ARCHITECTURE.md#L1679-L1697)

### 23. Forge-backed plugin catalog client (P1)

- [ ] 23.0 Forge-backed plugin catalog client — [Architecture L1699–L1705](ARCHITECTURE.md#L1699-L1705)
  - [ ] 23.1 Preserve catalog as metadata source — [Architecture L1707–L1709](ARCHITECTURE.md#L1707-L1709)
  - [ ] 23.2 Validate catalog origin and package URLs — [Architecture L1711–L1713](ARCHITECTURE.md#L1711-L1713)
  - [ ] 23.3 Bound response and page policy — [Architecture L1715–L1717](ARCHITECTURE.md#L1715-L1717)
  - [ ] 23.4 Separate catalog from publisher trust — [Architecture L1719–L1721](ARCHITECTURE.md#L1719-L1721)
  - [ ] 23.5 Qualify refresh lifecycle — [Architecture L1723–L1725](ARCHITECTURE.md#L1723-L1725)
  - [ ] 23.6 Provide detailed compatibility display — [Architecture L1727–L1729](ARCHITECTURE.md#L1727-L1729)
  - [ ] 23.7 Make plugin catalog fetch generation-aware — [#171](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/171) — [Architecture L1731–L1749](ARCHITECTURE.md#L1731-L1749)
  - [ ] 23.8 Guarantee one terminal outcome per catalog request — [#172](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/172) — [Architecture L1751–L1769](ARCHITECTURE.md#L1751-L1769)
  - [ ] 23.9 Add catalog pagination and bounded refresh policy — [#173](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/173) — [Architecture L1771–L1789](ARCHITECTURE.md#L1771-L1789)

### 24. Python SDK panel and generated examples (P1)

- [ ] 24.0 Python SDK panel and generated examples — [Architecture L1791–L1797](ARCHITECTURE.md#L1791-L1797)
  - [ ] 24.1 Generate typed sync/async snippets — [Architecture L1799–L1801](ARCHITECTURE.md#L1799-L1801)
  - [ ] 24.2 Generate enterprise routing safely — [Architecture L1803–L1805](ARCHITECTURE.md#L1803-L1805)
  - [ ] 24.3 Generate optional YoungLion/DDM snippets — [Architecture L1807–L1809](ARCHITECTURE.md#L1807-L1809)
  - [ ] 24.4 Keep secrets outside generated code — [Architecture L1811–L1813](ARCHITECTURE.md#L1811-L1813)
  - [ ] 24.5 Execute interpreter without shell — [Architecture L1815–L1817](ARCHITECTURE.md#L1815-L1817)
  - [ ] 24.6 Qualify installed SDK checks — [Architecture L1819–L1821](ARCHITECTURE.md#L1819-L1821)
  - [ ] 24.7 Align local HTTP policy — [Architecture L1823–L1825](ARCHITECTURE.md#L1823-L1825)
  - [ ] 24.8 Bound Python subprocess output during SDK checks — [#189](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/189) — [Architecture L1827–L1845](ARCHITECTURE.md#L1827-L1845)
  - [ ] 24.9 Align generated Python snippets with endpoint security settings — [#190](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/190) — [Architecture L1847–L1865](ARCHITECTURE.md#L1847-L1865)

### 25. Design system accessibility and settings (P1)

- [ ] 25.0 Design system accessibility and settings — [Architecture L1867–L1873](ARCHITECTURE.md#L1867-L1873)
  - [ ] 25.1 Preserve Amber Gold and Graphite Gray — [Architecture L1875–L1877](ARCHITECTURE.md#L1875-L1877)
  - [ ] 25.2 Qualify responsive shell — [Architecture L1879–L1881](ARCHITECTURE.md#L1879-L1881)
  - [ ] 25.3 Plan complete Light/Dark/System support — [Architecture L1883–L1885](ARCHITECTURE.md#L1883-L1885)
  - [ ] 25.4 Plan localization pipeline — [Architecture L1887–L1889](ARCHITECTURE.md#L1887-L1889)
  - [ ] 25.5 Qualify bounded settings — [Architecture L1891–L1893](ARCHITECTURE.md#L1891-L1893)
  - [ ] 25.6 Qualify keyboard and reduced motion — [Architecture L1895–L1897](ARCHITECTURE.md#L1895-L1897)
  - [ ] 25.7 Maintain consistent error/loading states — [Architecture L1899–L1901](ARCHITECTURE.md#L1899-L1901)

### 26. Performance resource ownership and responsiveness (P1)

- [ ] 26.0 Performance resource ownership and responsiveness — [Architecture L1903–L1909](ARCHITECTURE.md#L1903-L1909)
  - [ ] 26.1 Establish workload and metrics — [Architecture L1911–L1913](ARCHITECTURE.md#L1911-L1913)
  - [ ] 26.2 Offload bounded eligible work — [Architecture L1915–L1917](ARCHITECTURE.md#L1915-L1917)
  - [ ] 26.3 Lazy load optional modules — [Architecture L1919–L1921](ARCHITECTURE.md#L1919-L1921)
  - [ ] 26.4 Unload inactive resources — [Architecture L1923–L1925](ARCHITECTURE.md#L1923-L1925)
  - [ ] 26.5 Use adaptive selection only after profiling — [Architecture L1927–L1929](ARCHITECTURE.md#L1927-L1929)
  - [ ] 26.6 Bound request and task queues — [Architecture L1931–L1933](ARCHITECTURE.md#L1931-L1933)
  - [ ] 26.7 Measure native performance separately — [Architecture L1935–L1937](ARCHITECTURE.md#L1935-L1937)
  - [x] 26.8 Record native request worker declaration — baseline evidence only — [Architecture L1939–L1943](ARCHITECTURE.md#L1939-L1943)

### 27. Cross-platform build tests and server contract (P0)

- [ ] 27.0 Cross-platform build tests and server contract — [Architecture L1945–L1951](ARCHITECTURE.md#L1945-L1951)
  - [ ] 27.1 Qualify clean C++20 build — [Architecture L1953–L1955](ARCHITECTURE.md#L1953-L1955)
  - [ ] 27.2 Maintain core and UI tests — [Architecture L1957–L1959](ARCHITECTURE.md#L1957-L1959)
  - [ ] 27.3 Run pinned main server contract — [Architecture L1961–L1963](ARCHITECTURE.md#L1961-L1963)
  - [ ] 27.4 Qualify six native build targets — [Architecture L1965–L1967](ARCHITECTURE.md#L1965-L1967)
  - [ ] 27.5 Maintain sanitizers and CodeQL — [Architecture L1969–L1971](ARCHITECTURE.md#L1969-L1971)
  - [ ] 27.6 Verify ownership and manifest — [Architecture L1973–L1975](ARCHITECTURE.md#L1973-L1975)
  - [x] 27.7 Record historical build evidence — baseline evidence only — [Architecture L1977–L1981](ARCHITECTURE.md#L1977-L1981)

### 28. Installer portable packages and upgrade integrity (P0)

- [ ] 28.0 Installer portable packages and upgrade integrity — [Architecture L1983–L1989](ARCHITECTURE.md#L1983-L1989)
  - [ ] 28.1 Qualify Linux portable runtime — [Architecture L1991–L1993](ARCHITECTURE.md#L1991-L1993)
  - [ ] 28.2 Qualify Linux QtIFW tools — [Architecture L1995–L1997](ARCHITECTURE.md#L1995-L1997)
  - [ ] 28.3 Qualify Windows installer — [Architecture L1999–L2001](ARCHITECTURE.md#L1999-L2001)
  - [ ] 28.4 Qualify macOS DMG and runtime — [Architecture L2003–L2005](ARCHITECTURE.md#L2003-L2005)
  - [ ] 28.5 Preserve installer visual design — [Architecture L2007–L2009](ARCHITECTURE.md#L2007-L2009)
  - [ ] 28.6 Verify upgrades and uninstall — [Architecture L2011–L2013](ARCHITECTURE.md#L2011-L2013)
  - [ ] 28.7 Validate artifact structure and provenance — [Architecture L2015–L2017](ARCHITECTURE.md#L2015-L2017)
  - [ ] 28.8 Gate desktop releases on clean-machine installer and upgrade tests — [#191](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/191) — [Architecture L2019–L2037](ARCHITECTURE.md#L2019-L2037)
  - [x] 28.9 Record artifact validation contract — baseline evidence only — [Architecture L2039–L2043](ARCHITECTURE.md#L2039-L2043)

### 29. Release integrity distribution and license (P0)

- [ ] 29.0 Release integrity distribution and license — [Architecture L2045–L2051](ARCHITECTURE.md#L2045-L2051)
  - [x] 29.1 Record published component baseline — baseline evidence only — [Architecture L2053–L2057](ARCHITECTURE.md#L2053-L2057)
  - [ ] 29.2 Validate exact build and publication — [Architecture L2059–L2061](ARCHITECTURE.md#L2059-L2061)
  - [ ] 29.3 Inventory runtime and notices — [Architecture L2063–L2065](ARCHITECTURE.md#L2063-L2065)
  - [ ] 29.4 Preserve license terms — [Architecture L2067–L2069](ARCHITECTURE.md#L2067-L2069)
  - [ ] 29.5 Coordinate component manifest — [Architecture L2071–L2073](ARCHITECTURE.md#L2071-L2073)
  - [ ] 29.6 Optimize distribution safely — [Architecture L2075–L2077](ARCHITECTURE.md#L2075-L2077)
  - [ ] 29.7 Document install and rollback — [Architecture L2079–L2081](ARCHITECTURE.md#L2079-L2081)

### 30. Security privacy and failure recovery (P0)

- [ ] 30.0 Security privacy and failure recovery — [Architecture L2083–L2089](ARCHITECTURE.md#L2083-L2089)
  - [ ] 30.1 Maintain trust boundary inventory — [Architecture L2091–L2093](ARCHITECTURE.md#L2091-L2093)
  - [ ] 30.2 Keep server authorization authoritative — [Architecture L2095–L2097](ARCHITECTURE.md#L2095-L2097)
  - [ ] 30.3 Protect credential and user data — [Architecture L2099–L2101](ARCHITECTURE.md#L2099-L2101)
  - [ ] 30.4 Fault-inject local and remote operations — [Architecture L2103–L2105](ARCHITECTURE.md#L2103-L2105)
  - [ ] 30.5 Qualify safe startup and rollback — [Architecture L2107–L2109](ARCHITECTURE.md#L2107-L2109)
  - [ ] 30.6 Maintain vulnerability reporting policy — [Architecture L2111–L2113](ARCHITECTURE.md#L2111-L2113)

### 31. Long-term product direction and governance (P2)

- [ ] 31.0 Long-term product direction and governance — [Architecture L2115–L2121](ARCHITECTURE.md#L2115-L2121)
  - [ ] 31.1 Maintain stable brief identities — [Architecture L2123–L2125](ARCHITECTURE.md#L2123-L2125)
  - [ ] 31.2 Plan richer visual authoring — [Architecture L2127–L2129](ARCHITECTURE.md#L2127-L2129)
  - [ ] 31.3 Plan graph extensibility safely — [Architecture L2131–L2133](ARCHITECTURE.md#L2131-L2133)
  - [ ] 31.4 Plan optional isolated extension host — [Architecture L2135–L2137](ARCHITECTURE.md#L2135-L2137)
  - [ ] 31.5 Plan richer team and project workflows — [Architecture L2139–L2141](ARCHITECTURE.md#L2139-L2141)
  - [ ] 31.6 Plan stable native release — [Architecture L2143–L2145](ARCHITECTURE.md#L2143-L2145)
  - [ ] 31.7 Respect centralized governance — [Architecture L2147–L2149](ARCHITECTURE.md#L2147-L2149)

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
