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
  - [ ] 2.7 Prevent external local document changes from being overwritten — [#141](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/141) — [Architecture L113–L133](ARCHITECTURE.md#L113-L133)
  - [ ] 2.8 Bound local document loading before allocating buffers — [#142](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/142) — [Architecture L135–L155](ARCHITECTURE.md#L135-L155)
  - [ ] 2.9 Enforce local workspace filesystem confinement — [#143](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/143) — [Architecture L157–L175](ARCHITECTURE.md#L157-L175)
  - [ ] 2.10 Make local project creation transactional — [#147](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/147) — [Architecture L177–L195](ARCHITECTURE.md#L177-L195)

### 3. Document codec JSON and authoritative validation (P0)

- [ ] 3.0 Document codec JSON and authoritative validation — [Architecture L197–L203](ARCHITECTURE.md#L197-L203)
  - [ ] 3.1 Keep document bytes and revision consistent — [Architecture L205–L207](ARCHITECTURE.md#L205-L207)
  - [ ] 3.2 Bound parser resources — [Architecture L209–L211](ARCHITECTURE.md#L209-L211)
  - [ ] 3.3 Preserve JSON type fidelity — [Architecture L213–L215](ARCHITECTURE.md#L213-L215)
  - [ ] 3.4 Separate structural and semantic validation — [Architecture L217–L219](ARCHITECTURE.md#L217-L219)
  - [ ] 3.5 Pin schema compatibility — [Architecture L221–L223](ARCHITECTURE.md#L221-L223)
  - [ ] 3.6 Retain source and error identity — [Architecture L225–L227](ARCHITECTURE.md#L225-L227)
  - [ ] 3.7 Reject ambiguous duplicate JSON object members before editing — [#144](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/144) — [Architecture L229–L250](ARCHITECTURE.md#L229-L250)
  - [ ] 3.8 Validate UTF-8 before converting local documents to editor text — [#145](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/145) — [Architecture L252–L270](ARCHITECTURE.md#L252-L270)
  - [ ] 3.9 Validate local projects against authoritative server schemas — [#148](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/148) — [Architecture L272–L290](ARCHITECTURE.md#L272-L290)

### 4. Document transactions revisions and recovery (P0)

- [ ] 4.0 Document transactions revisions and recovery — [Architecture L292–L298](ARCHITECTURE.md#L292-L298)
  - [ ] 4.1 Model base working and remote revisions — [Architecture L300–L302](ARCHITECTURE.md#L300-L302)
  - [ ] 4.2 Serialize save ownership — [Architecture L304–L306](ARCHITECTURE.md#L304-L306)
  - [ ] 4.3 Guard local and remote conflict handling — [Architecture L308–L310](ARCHITECTURE.md#L308-L310)
  - [ ] 4.4 Preserve mode-specific undo contract — [Architecture L312–L314](ARCHITECTURE.md#L312-L314)
  - [ ] 4.5 Define recovery journal policy — [Architecture L316–L318](ARCHITECTURE.md#L316-L318)
  - [ ] 4.6 Test failure after commit — [Architecture L320–L322](ARCHITECTURE.md#L320-L322)
  - [ ] 4.7 Add crash-recovery journal for unsaved documents — [#146](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/146) — [Architecture L324–L342](ARCHITECTURE.md#L324-L342)
  - [ ] 4.8 Provide explicit three-way merge for remote revision conflicts — [#149](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/149) — [Architecture L344–L362](ARCHITECTURE.md#L344-L362)
  - [ ] 4.9 Verify cross-mode undo and redo semantics — [#150](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/150) — [Architecture L364–L382](ARCHITECTURE.md#L364-L382)

### 5. Code editor and diagnostics (P1)

- [ ] 5.0 Code editor and diagnostics — [Architecture L384–L390](ARCHITECTURE.md#L384-L390)
  - [ ] 5.1 Preserve native code editing — [Architecture L392–L394](ARCHITECTURE.md#L392-L394)
  - [ ] 5.2 Map validation to source positions — [Architecture L396–L398](ARCHITECTURE.md#L396-L398)
  - [ ] 5.3 Support bounded large-document experience — [Architecture L400–L402](ARCHITECTURE.md#L400-L402)
  - [ ] 5.4 Keep editing and validation distinct — [Architecture L404–L406](ARCHITECTURE.md#L404-L406)
  - [ ] 5.5 Provide search and navigation direction — [Architecture L408–L410](ARCHITECTURE.md#L408-L410)
  - [ ] 5.6 Qualify accessibility and editor shortcuts — [Architecture L412–L414](ARCHITECTURE.md#L412-L414)
  - [ ] 5.7 Expose validation errors inline in the code editor — [#161](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/161) — [Architecture L416–L434](ARCHITECTURE.md#L416-L434)

### 6. Visual designer typed form and document tree (P1)

- [ ] 6.0 Visual designer typed form and document tree — [Architecture L436–L442](ARCHITECTURE.md#L436-L442)
  - [ ] 6.1 Preserve searchable component palette — [Architecture L444–L446](ARCHITECTURE.md#L444-L446)
  - [ ] 6.2 Keep recursive outline identity — [Architecture L448–L450](ARCHITECTURE.md#L448-L450)
  - [ ] 6.3 Validate typed property editor — [Architecture L452–L454](ARCHITECTURE.md#L452-L454)
  - [ ] 6.4 Qualify duplicate and array operations — [Architecture L456–L458](ARCHITECTURE.md#L456-L458)
  - [ ] 6.5 Maintain shared code/visual document — [Architecture L460–L462](ARCHITECTURE.md#L460-L462)
  - [ ] 6.6 Bound designer history and rendering — [Architecture L464–L466](ARCHITECTURE.md#L464-L466)
  - [ ] 6.7 Verify drag/drop and keyboard alternatives — [Architecture L468–L470](ARCHITECTURE.md#L468-L470)
  - [ ] 6.8 Bound visual designer undo history by bytes — [#151](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/151) — [Architecture L472–L490](ARCHITECTURE.md#L472-L490)
  - [ ] 6.9 Virtualize or incrementally update the visual document tree — [#152](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/152) — [Architecture L492–L510](ARCHITECTURE.md#L492-L510)
  - [ ] 6.10 Support safe structural renaming in the visual designer — [#160](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/160) — [Architecture L512–L530](ARCHITECTURE.md#L512-L530)

### 7. Graph document schema and model invariants (P0)

- [ ] 7.0 Graph document schema and model invariants — [Architecture L532–L538](ARCHITECTURE.md#L532-L538)
  - [ ] 7.1 Preserve graph storage contract — [Architecture L540–L542](ARCHITECTURE.md#L540-L542)
  - [ ] 7.2 Validate node and edge identity — [Architecture L544–L546](ARCHITECTURE.md#L544-L546)
  - [ ] 7.3 Reject cycles and invalid fan-in — [Architecture L548–L550](ARCHITECTURE.md#L548-L550)
  - [ ] 7.4 Separate executable and design nodes — [Architecture L552–L554](ARCHITECTURE.md#L552-L554)
  - [ ] 7.5 Qualify graph import and recovery — [Architecture L556–L558](ARCHITECTURE.md#L556-L558)
  - [ ] 7.6 Maintain canonical graph schema parity — [Architecture L560–L562](ARCHITECTURE.md#L560-L562)
  - [ ] 7.7 Validate graph property schemas before compilation — [#154](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/154) — [Architecture L564–L582](ARCHITECTURE.md#L564-L582)
  - [ ] 7.8 Add graph schema version migration and recovery — [#155](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/155) — [Architecture L584–L602](ARCHITECTURE.md#L584-L602)
  - [ ] 7.9 Validate graph port compatibility in the connection UI — [#156](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/156) — [Architecture L604–L622](ARCHITECTURE.md#L604-L622)
  - [x] 7.10 Record graph design boundary — baseline evidence only — [Architecture L624–L628](ARCHITECTURE.md#L624-L628)

### 8. Graph compiler and operation preview (P0)

- [ ] 8.0 Graph compiler and operation preview — [Architecture L630–L636](ARCHITECTURE.md#L630-L636)
  - [ ] 8.1 Compile deterministic config fragment — [Architecture L638–L640](ARCHITECTURE.md#L638-L640)
  - [ ] 8.2 Reject unsupported graph semantics — [Architecture L642–L644](ARCHITECTURE.md#L642-L644)
  - [ ] 8.3 Validate authorization and effect intent — [Architecture L646–L648](ARCHITECTURE.md#L646-L648)
  - [ ] 8.4 Separate preview and apply — [Architecture L650–L652](ARCHITECTURE.md#L650-L652)
  - [ ] 8.5 Qualify compile server contract — [Architecture L654–L656](ARCHITECTURE.md#L654-L656)
  - [ ] 8.6 Define compiler extension policy — [Architecture L658–L660](ARCHITECTURE.md#L658-L660)
  - [ ] 8.7 Make graph compilation diagnostics traceable to source nodes — [#157](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/157) — [Architecture L662–L680](ARCHITECTURE.md#L662-L680)

### 9. Graph interaction undo and layout (P1)

- [ ] 9.0 Graph interaction undo and layout — [Architecture L682–L688](ARCHITECTURE.md#L682-L688)
  - [ ] 9.1 Preserve native canvas navigation — [Architecture L690–L692](ARCHITECTURE.md#L690-L692)
  - [ ] 9.2 Define editing transaction boundaries — [Architecture L694–L696](ARCHITECTURE.md#L694-L696)
  - [ ] 9.3 Qualify wire interaction — [Architecture L698–L700](ARCHITECTURE.md#L698-L700)
  - [ ] 9.4 Preserve graph selection and viewport — [Architecture L702–L704](ARCHITECTURE.md#L702-L704)
  - [ ] 9.5 Bound scene resources — [Architecture L706–L708](ARCHITECTURE.md#L706-L708)
  - [ ] 9.6 Qualify deterministic auto layout — [Architecture L710–L712](ARCHITECTURE.md#L710-L712)
  - [ ] 9.7 Qualify clipboard as untrusted graph fragment — [Architecture L714–L716](ARCHITECTURE.md#L714-L716)
  - [ ] 9.8 Add graph editor undo and redo transactions — [#153](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/153) — [Architecture L718–L736](ARCHITECTURE.md#L718-L736)
  - [ ] 9.9 Make graph auto-layout deterministic and collision-aware — [#158](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/158) — [Architecture L738–L756](ARCHITECTURE.md#L738-L756)
  - [ ] 9.10 Add graph clipboard copy and paste with identity remapping — [#159](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/159) — [Architecture L758–L776](ARCHITECTURE.md#L758-L776)

### 10. Remote connection profiles and TLS trust (P0)

- [ ] 10.0 Remote connection profiles and TLS trust — [Architecture L778–L784](ARCHITECTURE.md#L778-L784)
  - [ ] 10.1 Validate endpoint canonical identity — [Architecture L786–L788](ARCHITECTURE.md#L786-L788)
  - [ ] 10.2 Separate saved preferences from secrets — [Architecture L790–L792](ARCHITECTURE.md#L790-L792)
  - [ ] 10.3 Reject insecure transport downgrade — [Architecture L794–L796](ARCHITECTURE.md#L794-L796)
  - [ ] 10.4 Handle cPanel cold start honestly — [Architecture L798–L800](ARCHITECTURE.md#L798-L800)
  - [ ] 10.5 Freeze origin and session generation — [Architecture L802–L804](ARCHITECTURE.md#L802-L804)
  - [ ] 10.6 Qualify connection diagnostics — [Architecture L806–L808](ARCHITECTURE.md#L806-L808)
  - [ ] 10.7 Add typed connection profile and secret storage policy — [#163](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/163) — [Architecture L810–L828](ARCHITECTURE.md#L810-L828)
  - [ ] 10.8 Allow explicit trusted enterprise CA configuration — [#164](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/164) — [Architecture L830–L848](ARCHITECTURE.md#L830-L848)

### 11. ApiClient transport scheduling and response contract (P0)

- [ ] 11.0 ApiClient transport scheduling and response contract — [Architecture L850–L856](ARCHITECTURE.md#L850-L856)
  - [ ] 11.1 Encode route segments safely — [Architecture L858–L860](ARCHITECTURE.md#L858-L860)
  - [ ] 11.2 Separate safe retry from mutation — [Architecture L862–L864](ARCHITECTURE.md#L862-L864)
  - [ ] 11.3 Apply generation-aware request ownership — [Architecture L866–L868](ARCHITECTURE.md#L866-L868)
  - [ ] 11.4 Bound network input and aggregate buffers — [Architecture L870–L872](ARCHITECTURE.md#L870-L872)
  - [ ] 11.5 Validate response before state changes — [Architecture L874–L876](ARCHITECTURE.md#L874-L876)
  - [ ] 11.6 Qualify timeout and retry preferences — [Architecture L878–L880](ARCHITECTURE.md#L878-L880)
  - [ ] 11.7 Propagate request correlation — [Architecture L882–L884](ARCHITECTURE.md#L882-L884)
  - [ ] 11.8 Honor server throttling hints for safe GET retries — [#165](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/165) — [Architecture L886–L904](ARCHITECTURE.md#L886-L904)
  - [ ] 11.9 Enforce total API request deadline across retries — [#166](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/166) — [Architecture L906–L924](ARCHITECTURE.md#L906-L924)
  - [ ] 11.10 Bound aggregate concurrent response buffers — [#167](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/167) — [Architecture L926–L944](ARCHITECTURE.md#L926-L944)
  - [ ] 11.11 Validate response shape per API operation — [#168](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/168) — [Architecture L946–L964](ARCHITECTURE.md#L946-L964)
  - [ ] 11.12 Add operation-level request correlation diagnostics — [#170](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/170) — [Architecture L966–L984](ARCHITECTURE.md#L966-L984)
  - [x] 11.13 Record transport preference defaults — baseline evidence only — [Architecture L986–L990](ARCHITECTURE.md#L986-L990)

### 12. Authentication sessions founder and recovery (P0)

- [ ] 12.0 Authentication sessions founder and recovery — [Architecture L992–L998](ARCHITECTURE.md#L992-L998)
  - [ ] 12.1 Keep Founder setup one time — [Architecture L1000–L1002](ARCHITECTURE.md#L1000-L1002)
  - [ ] 12.2 Qualify worker login and invitation — [Architecture L1004–L1006](ARCHITECTURE.md#L1004-L1006)
  - [ ] 12.3 Adopt validated session only — [Architecture L1008–L1010](ARCHITECTURE.md#L1008-L1010)
  - [ ] 12.4 Handle 401 and expired credentials — [Architecture L1012–L1014](ARCHITECTURE.md#L1012-L1014)
  - [ ] 12.5 Qualify logout and disconnect — [Architecture L1016–L1018](ARCHITECTURE.md#L1016-L1018)
  - [ ] 12.6 Keep UI permission hints nonauthoritative — [Architecture L1020–L1022](ARCHITECTURE.md#L1020-L1022)
  - [ ] 12.7 Make authentication expiry recovery preserve unsaved work — [#169](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/169) — [Architecture L1024–L1042](ARCHITECTURE.md#L1024-L1042)

### 13. Project browser navigation and remote validation (P1)

- [ ] 13.0 Project browser navigation and remote validation — [Architecture L1044–L1050](ARCHITECTURE.md#L1044-L1050)
  - [ ] 13.1 Preserve project/document selection — [Architecture L1052–L1054](ARCHITECTURE.md#L1052-L1054)
  - [ ] 13.2 Validate project and document listing — [Architecture L1056–L1058](ARCHITECTURE.md#L1056-L1058)
  - [ ] 13.3 Qualify remote document save lifecycle — [Architecture L1060–L1062](ARCHITECTURE.md#L1060-L1062)
  - [ ] 13.4 Handle server-disabled features — [Architecture L1064–L1066](ARCHITECTURE.md#L1064-L1066)
  - [ ] 13.5 Provide scoped remote project creation — [Architecture L1068–L1070](ARCHITECTURE.md#L1068-L1070)
  - [ ] 13.6 Qualify workspace switching and cancel — [Architecture L1072–L1074](ARCHITECTURE.md#L1072-L1074)
  - [ ] 13.7 Preserve editor navigation state when refreshing document lists — [#162](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/162) — [Architecture L1076–L1094](ARCHITECTURE.md#L1076-L1094)

### 14. Team roles member administration and invitations (P0)

- [ ] 14.0 Team roles member administration and invitations — [Architecture L1096–L1102](ARCHITECTURE.md#L1096-L1102)
  - [ ] 14.1 Display member profile and effective scope — [Architecture L1104–L1106](ARCHITECTURE.md#L1104-L1106)
  - [ ] 14.2 Create delegated roles within bounds — [Architecture L1108–L1110](ARCHITECTURE.md#L1108-L1110)
  - [ ] 14.3 Update memberships transactionally — [Architecture L1112–L1114](ARCHITECTURE.md#L1112-L1114)
  - [ ] 14.4 Protect invitation lifecycle — [Architecture L1116–L1118](ARCHITECTURE.md#L1116-L1118)
  - [ ] 14.5 Qualify Founder restrictions — [Architecture L1120–L1122](ARCHITECTURE.md#L1120-L1122)
  - [ ] 14.6 Expose safe audit review — [Architecture L1124–L1126](ARCHITECTURE.md#L1124-L1126)
  - [ ] 14.7 Protect invitation tokens copied to clipboard — [#187](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/187) — [Architecture L1128–L1146](ARCHITECTURE.md#L1128-L1146)

### 15. Spaces chat notes and collaboration (P1)

- [ ] 15.0 Spaces chat notes and collaboration — [Architecture L1148–L1154](ARCHITECTURE.md#L1148-L1154)
  - [ ] 15.1 Qualify spaces availability — [Architecture L1156–L1158](ARCHITECTURE.md#L1156-L1158)
  - [ ] 15.2 Preserve room identity — [Architecture L1160–L1162](ARCHITECTURE.md#L1160-L1162)
  - [ ] 15.3 Keep composer pinned and responsive — [Architecture L1164–L1166](ARCHITECTURE.md#L1164-L1166)
  - [ ] 15.4 Qualify notes editing — [Architecture L1168–L1170](ARCHITECTURE.md#L1168-L1170)
  - [ ] 15.5 Validate rich message display — [Architecture L1172–L1174](ARCHITECTURE.md#L1172-L1174)
  - [ ] 15.6 Bound refresh and background work — [Architecture L1176–L1178](ARCHITECTURE.md#L1176-L1178)
  - [ ] 15.7 Add complete collaboration message history navigation — [#186](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/186) — [Architecture L1180–L1198](ARCHITECTURE.md#L1180-L1198)

### 16. Attachment transfers and local file safety (P0)

- [ ] 16.0 Attachment transfers and local file safety — [Architecture L1200–L1206](ARCHITECTURE.md#L1200-L1206)
  - [ ] 16.1 Select explicit local file — [Architecture L1208–L1210](ARCHITECTURE.md#L1208-L1210)
  - [ ] 16.2 Bound transfer and progress — [Architecture L1212–L1214](ARCHITECTURE.md#L1212-L1214)
  - [ ] 16.3 Validate download destination — [Architecture L1216–L1218](ARCHITECTURE.md#L1216-L1218)
  - [ ] 16.4 Verify integrity and outcome — [Architecture L1220–L1222](ARCHITECTURE.md#L1220-L1222)
  - [ ] 16.5 Keep attachments scoped — [Architecture L1224–L1226](ARCHITECTURE.md#L1224-L1226)
  - [ ] 16.6 Qualify concurrent transfer shutdown — [Architecture L1228–L1230](ARCHITECTURE.md#L1228-L1230)

### 17. Read-only database browser and audit (P0)

- [ ] 17.0 Read-only database browser and audit — [Architecture L1232–L1238](ARCHITECTURE.md#L1232-L1238)
  - [ ] 17.1 Expose only server-declared resources — [Architecture L1240–L1242](ARCHITECTURE.md#L1240-L1242)
  - [ ] 17.2 Validate table and column metadata — [Architecture L1244–L1246](ARCHITECTURE.md#L1244-L1246)
  - [ ] 17.3 Bound page retrieval and rendering — [Architecture L1248–L1250](ARCHITECTURE.md#L1248-L1250)
  - [ ] 17.4 Preserve ordering and pagination context — [Architecture L1252–L1254](ARCHITECTURE.md#L1252-L1254)
  - [ ] 17.5 Qualify audit filters and access — [Architecture L1256–L1258](ARCHITECTURE.md#L1256-L1258)
  - [ ] 17.6 Test read-only guarantee — [Architecture L1260–L1262](ARCHITECTURE.md#L1260-L1262)
  - [ ] 17.7 Add database browser pagination and stable row identity — [#188](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/188) — [Architecture L1264–L1282](ARCHITECTURE.md#L1264-L1282)

### 18. Voice video calls and WebEngine lifecycle (P1)

- [ ] 18.0 Voice video calls and WebEngine lifecycle — [Architecture L1284–L1290](ARCHITECTURE.md#L1284-L1290)
  - [ ] 18.1 Use scoped one-time call ticket — [Architecture L1292–L1294](ARCHITECTURE.md#L1292-L1294)
  - [ ] 18.2 Qualify embedded call surface — [Architecture L1296–L1298](ARCHITECTURE.md#L1296-L1298)
  - [ ] 18.3 Qualify system browser fallback — [Architecture L1300–L1302](ARCHITECTURE.md#L1300-L1302)
  - [ ] 18.4 Validate call lifecycle — [Architecture L1304–L1306](ARCHITECTURE.md#L1304-L1306)
  - [ ] 18.5 Distinguish signaling and media capabilities — [Architecture L1308–L1310](ARCHITECTURE.md#L1308-L1310)
  - [ ] 18.6 Verify physical devices and browser fixture — [Architecture L1312–L1314](ARCHITECTURE.md#L1312-L1314)
  - [x] 18.7 Record documented call surface — baseline evidence only — [Architecture L1316–L1320](ARCHITECTURE.md#L1316-L1320)

### 19. Template catalog generation and server validation (P1)

- [ ] 19.0 Template catalog generation and server validation — [Architecture L1322–L1328](ARCHITECTURE.md#L1322-L1328)
  - [ ] 19.1 Preserve eight bundled templates — [Architecture L1330–L1332](ARCHITECTURE.md#L1330-L1332)
  - [ ] 19.2 Validate template parameters — [Architecture L1334–L1336](ARCHITECTURE.md#L1334-L1336)
  - [ ] 19.3 Stage manifest fragments graph runbook — [Architecture L1338–L1340](ARCHITECTURE.md#L1338-L1340)
  - [ ] 19.4 Align graph and schema versions — [Architecture L1342–L1344](ARCHITECTURE.md#L1342-L1344)
  - [ ] 19.5 Verify template boot and endpoint smoke — [Architecture L1346–L1348](ARCHITECTURE.md#L1346-L1348)
  - [ ] 19.6 Keep templates maintainable — [Architecture L1350–L1352](ARCHITECTURE.md#L1350-L1352)
  - [ ] 19.7 Validate template catalog schema and version compatibility — [#183](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/183) — [Architecture L1354–L1372](ARCHITECTURE.md#L1354-L1372)
  - [ ] 19.8 Make template generation rollback and collision handling explicit — [#184](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/184) — [Architecture L1374–L1392](ARCHITECTURE.md#L1374-L1392)
  - [ ] 19.9 Add reproducible template server contract fixtures — [#185](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/185) — [Architecture L1394–L1412](ARCHITECTURE.md#L1394-L1412)
  - [x] 19.10 Record template catalog scope — baseline evidence only — [Architecture L1414–L1418](ARCHITECTURE.md#L1414-L1418)

### 20. Native plugin SDK and host contract (P0)

- [ ] 20.0 Native plugin SDK and host contract — [Architecture L1420–L1426](ARCHITECTURE.md#L1420-L1426)
  - [ ] 20.1 Document existing API v2 — [Architecture L1428–L1430](ARCHITECTURE.md#L1428-L1430)
  - [ ] 20.2 Validate manifest and native identity — [Architecture L1432–L1434](ARCHITECTURE.md#L1432-L1434)
  - [ ] 20.3 Separate advisory and enforceable permissions — [Architecture L1436–L1438](ARCHITECTURE.md#L1436-L1438)
  - [ ] 20.4 Define host contribution ownership — [Architecture L1440–L1442](ARCHITECTURE.md#L1440-L1442)
  - [ ] 20.5 Qualify ABI compatibility — [Architecture L1444–L1446](ARCHITECTURE.md#L1444-L1446)
  - [ ] 20.6 Maintain minimal SDK examples — [Architecture L1448–L1450](ARCHITECTURE.md#L1448-L1450)
  - [ ] 20.7 Make native plugin ABI compatibility checks actionable — [#178](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/178) — [Architecture L1452–L1470](ARCHITECTURE.md#L1452-L1470)
  - [ ] 20.8 Clarify native plugin permissions and trust boundaries — [#179](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/179) — [Architecture L1472–L1490](ARCHITECTURE.md#L1472-L1490)
  - [x] 20.9 Record plugin API v2 header — baseline evidence only — [Architecture L1492–L1496](ARCHITECTURE.md#L1492-L1496)

### 21. Plugin installation archive integrity and portability (P0)

- [ ] 21.0 Plugin installation archive integrity and portability — [Architecture L1498–L1504](ARCHITECTURE.md#L1498-L1504)
  - [ ] 21.1 Preserve archive limits — [Architecture L1506–L1508](ARCHITECTURE.md#L1506-L1508)
  - [ ] 21.2 Confine extraction to managed root — [Architecture L1510–L1512](ARCHITECTURE.md#L1510-L1512)
  - [ ] 21.3 Verify package and binary digest — [Architecture L1514–L1516](ARCHITECTURE.md#L1514-L1516)
  - [ ] 21.4 Stage package before publication — [Architecture L1518–L1520](ARCHITECTURE.md#L1518-L1520)
  - [ ] 21.5 Keep plugin upgrade explicit — [Architecture L1522–L1524](ARCHITECTURE.md#L1522-L1524)
  - [ ] 21.6 Bound archive work and cancellation — [Architecture L1526–L1528](ARCHITECTURE.md#L1526-L1528)
  - [ ] 21.7 Qualify malformed and cross-platform fixtures — [Architecture L1530–L1532](ARCHITECTURE.md#L1530-L1532)
  - [ ] 21.8 Verify independent plugin publisher authenticity — [#174](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/174) — [Architecture L1534–L1552](ARCHITECTURE.md#L1534-L1552)
  - [ ] 21.9 Make plugin upgrades transactional with rollback — [#175](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/175) — [Architecture L1554–L1572](ARCHITECTURE.md#L1554-L1572)
  - [ ] 21.10 Fuzz ZIP parsing and decompression boundaries — [#180](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/180) — [Architecture L1574–L1592](ARCHITECTURE.md#L1574-L1592)
  - [ ] 21.11 Test plugin installation portability of filenames — [#181](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/181) — [Architecture L1594–L1612](ARCHITECTURE.md#L1594-L1612)
  - [ ] 21.12 Bound plugin archive import UI latency — [#182](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/182) — [Architecture L1614–L1632](ARCHITECTURE.md#L1614-L1632)

### 22. Plugin activation safe mode and unload lifecycle (P0)

- [ ] 22.0 Plugin activation safe mode and unload lifecycle — [Architecture L1634–L1640](ARCHITECTURE.md#L1634-L1640)
  - [ ] 22.1 Require explicit per-ID enablement — [Architecture L1642–L1644](ARCHITECTURE.md#L1642-L1644)
  - [ ] 22.2 Track initialization phases — [Architecture L1646–L1648](ARCHITECTURE.md#L1646-L1648)
  - [ ] 22.3 Protect startup recovery — [Architecture L1650–L1652](ARCHITECTURE.md#L1650-L1652)
  - [ ] 22.4 Define shutdown ordering — [Architecture L1654–L1656](ARCHITECTURE.md#L1654-L1656)
  - [ ] 22.5 Qualify native failure limitations — [Architecture L1658–L1660](ARCHITECTURE.md#L1658-L1660)
  - [ ] 22.6 Maintain disable/uninstall and cleanup — [Architecture L1662–L1664](ARCHITECTURE.md#L1662-L1664)
  - [ ] 22.7 Handle native plugin unload failures explicitly — [#176](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/176) — [Architecture L1666–L1684](ARCHITECTURE.md#L1666-L1684)
  - [ ] 22.8 Provide safe mode for native plugin startup failures — [#177](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/177) — [Architecture L1686–L1704](ARCHITECTURE.md#L1686-L1704)

### 23. Forge-backed plugin catalog client (P1)

- [ ] 23.0 Forge-backed plugin catalog client — [Architecture L1706–L1712](ARCHITECTURE.md#L1706-L1712)
  - [ ] 23.1 Preserve catalog as metadata source — [Architecture L1714–L1716](ARCHITECTURE.md#L1714-L1716)
  - [ ] 23.2 Validate catalog origin and package URLs — [Architecture L1718–L1720](ARCHITECTURE.md#L1718-L1720)
  - [ ] 23.3 Bound response and page policy — [Architecture L1722–L1724](ARCHITECTURE.md#L1722-L1724)
  - [ ] 23.4 Separate catalog from publisher trust — [Architecture L1726–L1728](ARCHITECTURE.md#L1726-L1728)
  - [ ] 23.5 Qualify refresh lifecycle — [Architecture L1730–L1732](ARCHITECTURE.md#L1730-L1732)
  - [ ] 23.6 Provide detailed compatibility display — [Architecture L1734–L1736](ARCHITECTURE.md#L1734-L1736)
  - [ ] 23.7 Make plugin catalog fetch generation-aware — [#171](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/171) — [Architecture L1738–L1756](ARCHITECTURE.md#L1738-L1756)
  - [ ] 23.8 Guarantee one terminal outcome per catalog request — [#172](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/172) — [Architecture L1758–L1776](ARCHITECTURE.md#L1758-L1776)
  - [ ] 23.9 Add catalog pagination and bounded refresh policy — [#173](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/173) — [Architecture L1778–L1796](ARCHITECTURE.md#L1778-L1796)

### 24. Python SDK panel and generated examples (P1)

- [ ] 24.0 Python SDK panel and generated examples — [Architecture L1798–L1804](ARCHITECTURE.md#L1798-L1804)
  - [ ] 24.1 Generate typed sync/async snippets — [Architecture L1806–L1808](ARCHITECTURE.md#L1806-L1808)
  - [ ] 24.2 Generate enterprise routing safely — [Architecture L1810–L1812](ARCHITECTURE.md#L1810-L1812)
  - [ ] 24.3 Generate optional YoungLion/DDM snippets — [Architecture L1814–L1816](ARCHITECTURE.md#L1814-L1816)
  - [ ] 24.4 Keep secrets outside generated code — [Architecture L1818–L1820](ARCHITECTURE.md#L1818-L1820)
  - [ ] 24.5 Execute interpreter without shell — [Architecture L1822–L1824](ARCHITECTURE.md#L1822-L1824)
  - [ ] 24.6 Qualify installed SDK checks — [Architecture L1826–L1828](ARCHITECTURE.md#L1826-L1828)
  - [ ] 24.7 Align local HTTP policy — [Architecture L1830–L1832](ARCHITECTURE.md#L1830-L1832)
  - [ ] 24.8 Bound Python subprocess output during SDK checks — [#189](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/189) — [Architecture L1834–L1852](ARCHITECTURE.md#L1834-L1852)
  - [ ] 24.9 Align generated Python snippets with endpoint security settings — [#190](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/190) — [Architecture L1854–L1872](ARCHITECTURE.md#L1854-L1872)

### 25. Design system accessibility and settings (P1)

- [ ] 25.0 Design system accessibility and settings — [Architecture L1874–L1880](ARCHITECTURE.md#L1874-L1880)
  - [ ] 25.1 Preserve Amber Gold and Graphite Gray — [Architecture L1882–L1884](ARCHITECTURE.md#L1882-L1884)
  - [ ] 25.2 Qualify responsive shell — [Architecture L1886–L1888](ARCHITECTURE.md#L1886-L1888)
  - [ ] 25.3 Plan complete Light/Dark/System support — [Architecture L1890–L1892](ARCHITECTURE.md#L1890-L1892)
  - [ ] 25.4 Plan localization pipeline — [Architecture L1894–L1896](ARCHITECTURE.md#L1894-L1896)
  - [ ] 25.5 Qualify bounded settings — [Architecture L1898–L1900](ARCHITECTURE.md#L1898-L1900)
  - [ ] 25.6 Qualify keyboard and reduced motion — [Architecture L1902–L1904](ARCHITECTURE.md#L1902-L1904)
  - [ ] 25.7 Maintain consistent error/loading states — [Architecture L1906–L1908](ARCHITECTURE.md#L1906-L1908)

### 26. Performance resource ownership and responsiveness (P1)

- [ ] 26.0 Performance resource ownership and responsiveness — [Architecture L1910–L1916](ARCHITECTURE.md#L1910-L1916)
  - [ ] 26.1 Establish workload and metrics — [Architecture L1918–L1920](ARCHITECTURE.md#L1918-L1920)
  - [ ] 26.2 Offload bounded eligible work — [Architecture L1922–L1924](ARCHITECTURE.md#L1922-L1924)
  - [ ] 26.3 Lazy load optional modules — [Architecture L1926–L1928](ARCHITECTURE.md#L1926-L1928)
  - [ ] 26.4 Unload inactive resources — [Architecture L1930–L1932](ARCHITECTURE.md#L1930-L1932)
  - [ ] 26.5 Use adaptive selection only after profiling — [Architecture L1934–L1936](ARCHITECTURE.md#L1934-L1936)
  - [ ] 26.6 Bound request and task queues — [Architecture L1938–L1940](ARCHITECTURE.md#L1938-L1940)
  - [ ] 26.7 Measure native performance separately — [Architecture L1942–L1944](ARCHITECTURE.md#L1942-L1944)
  - [x] 26.8 Record native request worker declaration — baseline evidence only — [Architecture L1946–L1950](ARCHITECTURE.md#L1946-L1950)

### 27. Cross-platform build tests and server contract (P0)

- [ ] 27.0 Cross-platform build tests and server contract — [Architecture L1952–L1958](ARCHITECTURE.md#L1952-L1958)
  - [ ] 27.1 Qualify clean C++20 build — [Architecture L1960–L1962](ARCHITECTURE.md#L1960-L1962)
  - [ ] 27.2 Maintain core and UI tests — [Architecture L1964–L1966](ARCHITECTURE.md#L1964-L1966)
  - [ ] 27.3 Run pinned main server contract — [Architecture L1968–L1970](ARCHITECTURE.md#L1968-L1970)
  - [ ] 27.4 Qualify six native build targets — [Architecture L1972–L1974](ARCHITECTURE.md#L1972-L1974)
  - [ ] 27.5 Maintain sanitizers and CodeQL — [Architecture L1976–L1978](ARCHITECTURE.md#L1976-L1978)
  - [ ] 27.6 Verify ownership and manifest — [Architecture L1980–L1982](ARCHITECTURE.md#L1980-L1982)
  - [x] 27.7 Record historical build evidence — baseline evidence only — [Architecture L1984–L1988](ARCHITECTURE.md#L1984-L1988)

### 28. Installer portable packages and upgrade integrity (P0)

- [ ] 28.0 Installer portable packages and upgrade integrity — [Architecture L1990–L1996](ARCHITECTURE.md#L1990-L1996)
  - [ ] 28.1 Qualify Linux portable runtime — [Architecture L1998–L2000](ARCHITECTURE.md#L1998-L2000)
  - [ ] 28.2 Qualify Linux QtIFW tools — [Architecture L2002–L2006](ARCHITECTURE.md#L2002-L2006)
  - [ ] 28.3 Qualify Windows installer — [Architecture L2008–L2010](ARCHITECTURE.md#L2008-L2010)
  - [ ] 28.4 Qualify macOS DMG and runtime — [Architecture L2012–L2014](ARCHITECTURE.md#L2012-L2014)
  - [ ] 28.5 Preserve installer visual design — [Architecture L2016–L2018](ARCHITECTURE.md#L2016-L2018)
  - [ ] 28.6 Verify upgrades and uninstall — [Architecture L2020–L2022](ARCHITECTURE.md#L2020-L2022)
  - [ ] 28.7 Validate artifact structure and provenance — [Architecture L2024–L2026](ARCHITECTURE.md#L2024-L2026)
  - [ ] 28.8 Gate desktop releases on clean-machine installer and upgrade tests — [#191](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/191) — [Architecture L2028–L2046](ARCHITECTURE.md#L2028-L2046)
  - [x] 28.9 Record artifact validation contract — baseline evidence only — [Architecture L2048–L2052](ARCHITECTURE.md#L2048-L2052)

### 29. Release integrity distribution and license (P0)

- [ ] 29.0 Release integrity distribution and license — [Architecture L2054–L2060](ARCHITECTURE.md#L2054-L2060)
  - [x] 29.1 Record published component baseline — baseline evidence only — [Architecture L2062–L2066](ARCHITECTURE.md#L2062-L2066)
  - [ ] 29.2 Validate exact build and publication — [Architecture L2068–L2070](ARCHITECTURE.md#L2068-L2070)
  - [ ] 29.3 Inventory runtime and notices — [Architecture L2072–L2074](ARCHITECTURE.md#L2072-L2074)
  - [ ] 29.4 Preserve license terms — [Architecture L2076–L2078](ARCHITECTURE.md#L2076-L2078)
  - [ ] 29.5 Coordinate component manifest — [Architecture L2080–L2082](ARCHITECTURE.md#L2080-L2082)
  - [ ] 29.6 Optimize distribution safely — [Architecture L2084–L2086](ARCHITECTURE.md#L2084-L2086)
  - [ ] 29.7 Document install and rollback — [Architecture L2088–L2090](ARCHITECTURE.md#L2088-L2090)

### 30. Security privacy and failure recovery (P0)

- [ ] 30.0 Security privacy and failure recovery — [Architecture L2092–L2098](ARCHITECTURE.md#L2092-L2098)
  - [ ] 30.1 Maintain trust boundary inventory — [Architecture L2100–L2102](ARCHITECTURE.md#L2100-L2102)
  - [ ] 30.2 Keep server authorization authoritative — [Architecture L2104–L2106](ARCHITECTURE.md#L2104-L2106)
  - [ ] 30.3 Protect credential and user data — [Architecture L2108–L2110](ARCHITECTURE.md#L2108-L2110)
  - [ ] 30.4 Fault-inject local and remote operations — [Architecture L2112–L2114](ARCHITECTURE.md#L2112-L2114)
  - [ ] 30.5 Qualify safe startup and rollback — [Architecture L2116–L2118](ARCHITECTURE.md#L2116-L2118)
  - [ ] 30.6 Maintain vulnerability reporting policy — [Architecture L2120–L2122](ARCHITECTURE.md#L2120-L2122)

### 31. Long-term product direction and governance (P2)

- [ ] 31.0 Long-term product direction and governance — [Architecture L2124–L2130](ARCHITECTURE.md#L2124-L2130)
  - [ ] 31.1 Maintain stable brief identities — [Architecture L2132–L2134](ARCHITECTURE.md#L2132-L2134)
  - [ ] 31.2 Plan richer visual authoring — [Architecture L2136–L2138](ARCHITECTURE.md#L2136-L2138)
  - [ ] 31.3 Plan graph extensibility safely — [Architecture L2140–L2142](ARCHITECTURE.md#L2140-L2142)
  - [ ] 31.4 Plan optional isolated extension host — [Architecture L2144–L2146](ARCHITECTURE.md#L2144-L2146)
  - [ ] 31.5 Plan richer team and project workflows — [Architecture L2148–L2150](ARCHITECTURE.md#L2148-L2150)
  - [ ] 31.6 Plan stable native release — [Architecture L2152–L2154](ARCHITECTURE.md#L2152-L2154)
  - [ ] 31.7 Respect centralized governance — [Architecture L2156–L2158](ARCHITECTURE.md#L2156-L2158)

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
