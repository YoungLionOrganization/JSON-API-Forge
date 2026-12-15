# JSON API Forge — Python SDK delivery roadmap

Baseline `1351380a6bbcb9a7ddbdc7873b99e89f0e03d939`; 50 open SDK issues mapped. [Architecture](ARCHITECTURE.md) · [Agents](AGENTS.md) · [Public SDK contract](PYTHON_LIBRARY.md). Existing v0.5.2 not new release authority.

## Execution rules

- Read [the shared architecture preamble](ARCHITECTURE.md#L1-L40) once then smallest leaf, parent, dependencies and source/tests. Parent ranges cover only parent text.
- Stable IDs; add children without renumbering. `[x]` explicit source/document/historical evidence only, `[ ]` pending/unverified/planned. Parent checked only if every child checked. Reopen contradictions.
- Reproduce older issue findings before implementation. Record exact SHA, fixture, environment, actual test and gaps; sync/async parity, mock vs real main vs installed package distinct.
- Run `python scripts/sync_roadmap_refs.py`, `python scripts/sync_roadmap_refs.py --check`, `python scripts/check_manifest.py --write`, `python scripts/check_manifest.py`. Keep coupled docs/manifest in atomic Conventional Commits; no issue/PR/release mutation.

## Delivery gates

| Gate | Groups | Exit criteria |
| --- | --- | --- |
| Client safety | 1–7, 25 | Scoped credentials/URL, ownership and bounds, strict JSON and explicit mutation replay |
| Wire and collection contracts | 8–11 | Typed errors/metadata, canonical CRUD/RPC, lazy bounded pagination, atomic batch |
| Enterprise | 12–15 | Transactional construction, circuit and routing correctness, shared-domain replay and bounded bulk |
| Management and integrations | 16–24 | Safe sessions, scoped editing/collaboration, attachment integrity, optional DDM/YoungLion, measured resources |
| Release and future | 26–29 | Real main and installed-wheel tests, platform matrix, reproducibility and owner approval |

Dependencies: 1–6→7; 7→14/15; 5/6→9–11; 12→13→14→15; 3/4/6/7→16–21; 5/6→22/23; 24/25/29 throughout; 26/27 before 28. Critical security work may proceed immediately.

## Verification plan

### 1. Package boundary public API and ownership (P0)

- [ ] 1.0 Package boundary public API and ownership — [Architecture L41–L47](ARCHITECTURE.md#L41-L47)
  - [ ] 1.1 Preserve independent distribution — [Architecture L49–L51](ARCHITECTURE.md#L49-L51)
  - [ ] 1.2 Maintain public exports — [Architecture L53–L55](ARCHITECTURE.md#L53-L55)
  - [ ] 1.3 Define SemVer and deprecation policy — [Architecture L57–L59](ARCHITECTURE.md#L57-L59)
  - [ ] 1.4 Keep optional integrations lazy — [Architecture L61–L63](ARCHITECTURE.md#L61-L63)
  - [ ] 1.5 Preserve generic response type — [Architecture L65–L67](ARCHITECTURE.md#L65-L67)
  - [ ] 1.6 Document source baseline — [Architecture L69–L71](ARCHITECTURE.md#L69-L71)
  - [x] 1.7 Record independent package identity — baseline evidence only — [Architecture L73–L77](ARCHITECTURE.md#L73-L77)

### 2. Client lifecycle transport ownership and sync/async parity (P0)

- [ ] 2.0 Client lifecycle transport ownership and sync/async parity — [Architecture L79–L85](ARCHITECTURE.md#L79-L85)
  - [ ] 2.1 Define client-owned transport — [Architecture L87–L89](ARCHITECTURE.md#L87-L89)
  - [ ] 2.2 Qualify synchronous context manager — [Architecture L91–L93](ARCHITECTURE.md#L91-L93)
  - [ ] 2.3 Qualify asynchronous context manager — [Architecture L95–L97](ARCHITECTURE.md#L95-L97)
  - [ ] 2.4 Preserve async stream ownership — [Architecture L99–L101](ARCHITECTURE.md#L99-L101)
  - [ ] 2.5 Keep sync/async public parity — [Architecture L103–L105](ARCHITECTURE.md#L103-L105)
  - [ ] 2.6 Bound client and response lifetimes — [Architecture L107–L109](ARCHITECTURE.md#L107-L109)

### 3. URL path origin and request construction (P0)

- [ ] 3.0 URL path origin and request construction — [Architecture L111–L117](ARCHITECTURE.md#L111-L117)
  - [ ] 3.1 Validate canonical base URL — [Architecture L119–L121](ARCHITECTURE.md#L119-L121)
  - [ ] 3.2 Encode project/resource/item paths — [Architecture L123–L125](ARCHITECTURE.md#L123-L125)
  - [ ] 3.3 Preserve resource route structure — [Architecture L127–L129](ARCHITECTURE.md#L127-L129)
  - [ ] 3.4 Validate query params and headers — [Architecture L131–L133](ARCHITECTURE.md#L131-L133)
  - [ ] 3.5 Disable unsafe redirects and ambient state — [Architecture L135–L137](ARCHITECTURE.md#L135-L137)
  - [ ] 3.6 Qualify general request interface — [Architecture L139–L141](ARCHITECTURE.md#L139-L141)

### 4. Credentials TLS proxy and connection policy (P0)

- [ ] 4.0 Credentials TLS proxy and connection policy — [Architecture L143–L149](ARCHITECTURE.md#L143-L149)
  - [ ] 4.1 Separate credential types — [Architecture L151–L153](ARCHITECTURE.md#L151-L153)
  - [ ] 4.2 Protect authorization headers — [Architecture L155–L157](ARCHITECTURE.md#L155-L157)
  - [ ] 4.3 Keep TLS verification on — [Architecture L159–L161](ARCHITECTURE.md#L159-L161)
  - [ ] 4.4 Document HTTPX configuration surface — [Architecture L163–L165](ARCHITECTURE.md#L163-L165)
  - [ ] 4.5 Qualify explicit private endpoint policy — [Architecture L167–L169](ARCHITECTURE.md#L167-L169)
  - [ ] 4.6 Test transport failure without network exposure — [Architecture L171–L173](ARCHITECTURE.md#L171-L173)
  - [ ] 4.7 Add configurable HTTP connection pool limits — [#106](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/106) — [Architecture L175–L193](ARCHITECTURE.md#L175-L193)
  - [ ] 4.8 Support explicit private CA and mutual TLS configuration — [#107](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/107) — [Architecture L195–L213](ARCHITECTURE.md#L195-L213)
  - [ ] 4.9 Provide opt-in controlled proxy support — [#108](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/108) — [Architecture L215–L233](ARCHITECTURE.md#L215-L233)
  - [ ] 4.10 Make request credential policy explicit and typed — [#109](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/109) — [Architecture L235–L253](ARCHITECTURE.md#L235-L253)

### 5. Request bodies JSON fidelity and outbound budgets (P0)

- [ ] 5.0 Request bodies JSON fidelity and outbound budgets — [Architecture L255–L261](ARCHITECTURE.md#L255-L261)
  - [ ] 5.1 Separate omitted body from JSON null — [Architecture L263–L265](ARCHITECTURE.md#L263-L265)
  - [ ] 5.2 Validate finite JSON payloads — [Architecture L267–L269](ARCHITECTURE.md#L267-L269)
  - [ ] 5.3 Bound serialization before sending — [Architecture L271–L273](ARCHITECTURE.md#L271-L273)
  - [ ] 5.4 Separate JSON multipart and raw body — [Architecture L275–L277](ARCHITECTURE.md#L275-L277)
  - [ ] 5.5 Preserve header and request ID identity — [Architecture L279–L281](ARCHITECTURE.md#L279-L281)
  - [ ] 5.6 Qualify custom request extension — [Architecture L283–L285](ARCHITECTURE.md#L283-L285)
  - [ ] 5.7 Distinguish intentional JSON null from omitted request body — [#110](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/110) — [Architecture L287–L305](ARCHITECTURE.md#L287-L305)
  - [ ] 5.8 Enforce outbound request body byte budgets — [#111](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/111) — [Architecture L307–L325](ARCHITECTURE.md#L307-L325)

### 6. Response decoding protocol errors and bounds (P0)

- [ ] 6.0 Response decoding protocol errors and bounds — [Architecture L327–L333](ARCHITECTURE.md#L327-L333)
  - [ ] 6.1 Validate response body budget — [Architecture L335–L337](ARCHITECTURE.md#L335-L337)
  - [ ] 6.2 Preserve strict duplicate JSON rejection — [Architecture L339–L341](ARCHITECTURE.md#L339-L341)
  - [ ] 6.3 Decode status and body semantics — [Architecture L343–L345](ARCHITECTURE.md#L343-L345)
  - [ ] 6.4 Preserve response metadata — [Architecture L347–L349](ARCHITECTURE.md#L347-L349)
  - [ ] 6.5 Bound error response parsing — [Architecture L351–L353](ARCHITECTURE.md#L351-L353)
  - [ ] 6.6 Qualify sync/async response cleanup — [Architecture L355–L357](ARCHITECTURE.md#L355-L357)
  - [ ] 6.7 Validate exact response-budget parameter types and ceilings — [#105](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/105) — [Architecture L359–L377](ARCHITECTURE.md#L359-L377)
  - [ ] 6.8 Validate response content type and empty-body semantics — [#113](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/113) — [Architecture L379–L397](ARCHITECTURE.md#L379-L397)
  - [ ] 6.9 Introduce a dedicated protocol error taxonomy — [#114](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/114) — [Architecture L399–L417](ARCHITECTURE.md#L399-L417)
  - [x] 6.10 Record duplicate JSON error export — baseline evidence only — [Architecture L419–L423](ARCHITECTURE.md#L419-L423)

### 7. Retry deadlines and safe mutation replay (P0)

- [ ] 7.0 Retry deadlines and safe mutation replay — [Architecture L425–L431](ARCHITECTURE.md#L425-L431)
  - [x] 7.1 Preserve bounded retry options — [Architecture L433–L437](ARCHITECTURE.md#L433-L437)
  - [ ] 7.2 Define end-to-end deadline — [Architecture L439–L441](ARCHITECTURE.md#L439-L441)
  - [ ] 7.3 Classify safe read replay — [Architecture L443–L445](ARCHITECTURE.md#L443-L445)
  - [x] 7.4 Do not assume method implies safe mutation — [Architecture L447–L457](ARCHITECTURE.md#L447-L457)
  - [ ] 7.5 Treat multipart as non-replayable — [Architecture L459–L461](ARCHITECTURE.md#L459-L461)
  - [ ] 7.6 Keep same request identity per retry — [Architecture L463–L465](ARCHITECTURE.md#L463-L465)
  - [x] 7.7 Test retries with controlled clock — [Architecture L467–L471](ARCHITECTURE.md#L467-L471)
  - [ ] 7.8 Honor HTTP-date Retry-After values — [#90](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/90) — [Architecture L473–L493](ARCHITECTURE.md#L473-L493)
  - [ ] 7.9 Enforce an end-to-end retry deadline — [#91](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/91) — [Architecture L495–L515](ARCHITECTURE.md#L495-L515)
  - [ ] 7.10 Distinguish permanent transport failures from retryable ones — [#92](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/92) — [Architecture L517–L537](ARCHITECTURE.md#L517-L537)
  - [ ] 7.11 Require explicit mutation replay contract — [#93](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/93) — [Architecture L539–L557](ARCHITECTURE.md#L539-L557)
  - [x] 7.12 Record current retry policy defaults — baseline evidence only — [Architecture L559–L563](ARCHITECTURE.md#L559-L563)

### 8. Request observers diagnostics and typed headers (P1)

- [ ] 8.0 Request observers diagnostics and typed headers — [Architecture L565–L571](ARCHITECTURE.md#L565-L571)
  - [ ] 8.1 Preserve structured RequestAttempt — [Architecture L573–L575](ARCHITECTURE.md#L573-L575)
  - [ ] 8.2 Separate observer path template and actual resource — [Architecture L577–L579](ARCHITECTURE.md#L577-L579)
  - [ ] 8.3 Bound diagnostic serialization — [Architecture L581–L583](ARCHITECTURE.md#L581-L583)
  - [ ] 8.4 Define observer failure policy — [Architecture L585–L587](ARCHITECTURE.md#L585-L587)
  - [ ] 8.5 Expose response headers as typed metadata — [Architecture L589–L591](ARCHITECTURE.md#L589-L591)
  - [ ] 8.6 Qualify metrics and tracing integration — [Architecture L593–L595](ARCHITECTURE.md#L593-L595)
  - [ ] 8.7 Bound and redact structured diagnostics serialization — [#115](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/115) — [Architecture L597–L615](ARCHITECTURE.md#L597-L615)
  - [ ] 8.8 Separate route templates from observer resource identifiers — [#116](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/116) — [Architecture L617–L635](ARCHITECTURE.md#L617-L635)
  - [ ] 8.9 Add async-safe observer delivery — [#117](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/117) — [Architecture L637–L655](ARCHITECTURE.md#L637-L655)
  - [ ] 8.10 Expose typed rate-limit and pagination response headers — [#118](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/118) — [Architecture L657–L675](ARCHITECTURE.md#L657-L675)

### 9. CRUD named operations and API contract (P0)

- [ ] 9.0 CRUD named operations and API contract — [Architecture L677–L683](ARCHITECTURE.md#L677-L683)
  - [ ] 9.1 Qualify health and metadata — [Architecture L685–L687](ARCHITECTURE.md#L685-L687)
  - [ ] 9.2 Qualify list/get/create/update/delete — [Architecture L689–L691](ARCHITECTURE.md#L689-L691)
  - [ ] 9.3 Qualify named RPC operations — [Architecture L693–L695](ARCHITECTURE.md#L693-L695)
  - [ ] 9.4 Preserve partial update vs replace — [Architecture L697–L699](ARCHITECTURE.md#L697-L699)
  - [ ] 9.5 Handle conflicts and denied access — [Architecture L701–L703](ARCHITECTURE.md#L701-L703)
  - [ ] 9.6 Maintain contract fixture matrix — [Architecture L705–L707](ARCHITECTURE.md#L705-L707)

### 10. Offset cursor pagination and traversal (P0)

- [ ] 10.0 Offset cursor pagination and traversal — [Architecture L709–L715](ARCHITECTURE.md#L709-L715)
  - [ ] 10.1 Keep offset default and cursor explicit — [Architecture L717–L719](ARCHITECTURE.md#L717-L719)
  - [x] 10.2 Preserve filters across pages — [Architecture L721–L723](ARCHITECTURE.md#L721-L723)
  - [ ] 10.3 Fetch lazily and bound one page — [Architecture L725–L727](ARCHITECTURE.md#L725-L727)
  - [x] 10.4 Detect malformed or repeated continuation — [Architecture L729–L731](ARCHITECTURE.md#L729-L731)
  - [x] 10.5 Define checkpoint semantics — [Architecture L733–L735](ARCHITECTURE.md#L733-L735)
  - [ ] 10.6 Qualify snapshot consistency only with server support — [Architecture L737–L739](ARCHITECTURE.md#L737-L739)
  - [ ] 10.7 Add configurable page-request ceiling and elapsed-time budget — [#120](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/120) — [Architecture L741–L759](ARCHITECTURE.md#L741-L759)
  - [ ] 10.8 Validate offset and continuation metadata against request — [#121](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/121) — [Architecture L761–L779](ARCHITECTURE.md#L761-L779)
    - 10.8 implemented and locally verified with sync/async fixtures. SDK CI pending for #121.
  - [ ] 10.9 Make pagination resumable with explicit checkpoint state — [#122](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/122) — [Architecture L781–L799](ARCHITECTURE.md#L781-L799)
  - [ ] 10.10 Support snapshot-consistent pagination contracts — [#123](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/123) — [Architecture L801–L819](ARCHITECTURE.md#L801-L819)
  - [x] 10.11 Record existing traversal contract — baseline evidence only — [Architecture L821–L825](ARCHITECTURE.md#L821-L825)

### 11. Atomic batch and bulk outcome contracts (P0)

- [ ] 11.0 Atomic batch and bulk outcome contracts — [Architecture L827–L833](ARCHITECTURE.md#L827-L833)
  - [ ] 11.1 Preserve one server atomic batch — [Architecture L835–L837](ARCHITECTURE.md#L835-L837)
  - [ ] 11.2 Distinguish batch from cluster bulk — [Architecture L839–L841](ARCHITECTURE.md#L839-L841)
  - [ ] 11.3 Validate batch response and per-item outcomes — [Architecture L843–L845](ARCHITECTURE.md#L843-L845)
  - [ ] 11.4 Handle uncertain batch outcome — [Architecture L847–L849](ARCHITECTURE.md#L847-L849)
  - [ ] 11.5 Qualify body and count budgets — [Architecture L851–L853](ARCHITECTURE.md#L851-L853)
  - [ ] 11.6 Exercise real server batch fixture — [Architecture L855–L857](ARCHITECTURE.md#L855-L857)
  - [ ] 11.7 Add typed per-item batch outcome validation — [#124](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/124) — [Architecture L859–L877](ARCHITECTURE.md#L859-L877)
  - [x] 11.8 Record existing atomic batch contract — baseline evidence only — [Architecture L879–L883](ARCHITECTURE.md#L879-L883)

### 12. Enterprise endpoint and cluster lifecycle (P0)

- [ ] 12.0 Enterprise endpoint and cluster lifecycle — [Architecture L885–L891](ARCHITECTURE.md#L885-L891)
  - [ ] 12.1 Validate endpoint identity — [Architecture L893–L895](ARCHITECTURE.md#L893-L895)
  - [ ] 12.2 Separate client factory and ownership — [Architecture L897–L899](ARCHITECTURE.md#L897-L899)
  - [ ] 12.3 Construct cluster transactionally — [Architecture L901–L905](ARCHITECTURE.md#L901-L905)
  - [ ] 12.4 Qualify sync/async context manager — [Architecture L907–L909](ARCHITECTURE.md#L907-L909)
  - [ ] 12.5 Define endpoint health source — [Architecture L911–L913](ARCHITECTURE.md#L911-L913)
  - [ ] 12.6 Preserve independent endpoint credentials — [Architecture L915–L917](ARCHITECTURE.md#L915-L917)
  - [ ] 12.7 Implement cluster endpoint construction rollback — [#97](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/97) — [Architecture L919–L937](ARCHITECTURE.md#L919-L937)
  - [ ] 12.8 Support per-endpoint transport configuration — [#102](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/102) — [Architecture L939–L957](ARCHITECTURE.md#L939-L957)

### 13. Weighted routing and circuit breaker state (P0)

- [ ] 13.0 Weighted routing and circuit breaker state — [Architecture L959–L965](ARCHITECTURE.md#L959-L965)
  - [ ] 13.1 Define routing strategies — [Architecture L967–L969](ARCHITECTURE.md#L967-L969)
  - [ ] 13.2 Preserve endpoint affinity — [Architecture L971–L973](ARCHITECTURE.md#L971-L973)
  - [ ] 13.3 Define breaker state machine — [Architecture L975–L977](ARCHITECTURE.md#L975-L977)
  - [ ] 13.4 Classify breaker outcomes — [Architecture L979–L981](ARCHITECTURE.md#L979-L981)
  - [ ] 13.5 Qualify concurrency safety — [Architecture L983–L985](ARCHITECTURE.md#L983-L985)
  - [ ] 13.6 Expose read-only observability — [Architecture L987–L989](ARCHITECTURE.md#L987-L989)
  - [ ] 13.7 Implement half-open circuit-breaker admission — [#95](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/95) — [Architecture L991–L1009](ARCHITECTURE.md#L991-L1009)
  - [ ] 13.8 Correct weighted rendezvous distribution — [#96](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/96) — [Architecture L1011–L1029](ARCHITECTURE.md#L1011-L1029)
  - [ ] 13.9 Add circuit-breaker state observability — [#99](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/99) — [Architecture L1031–L1049](ARCHITECTURE.md#L1031-L1049)

### 14. Cluster failover consistency and total budgets (P0)

- [ ] 14.0 Cluster failover consistency and total budgets — [Architecture L1051–L1057](ARCHITECTURE.md#L1051-L1057)
  - [x] 14.1 Restrict mutation failover by default — [Architecture L1059–L1063](ARCHITECTURE.md#L1059-L1063)
  - [x] 14.2 Share total request budget — [Architecture L1065–L1069](ARCHITECTURE.md#L1065-L1069)
  - [ ] 14.3 Define safe failover error classes — [Architecture L1071–L1073](ARCHITECTURE.md#L1071-L1073)
  - [ ] 14.4 Preserve request and routing identity — [Architecture L1075–L1077](ARCHITECTURE.md#L1075-L1077)
  - [ ] 14.5 Handle all endpoints unavailable — [Architecture L1079–L1081](ARCHITECTURE.md#L1079-L1081)
  - [ ] 14.6 Qualify independent store failure — [Architecture L1083–L1085](ARCHITECTURE.md#L1083-L1085)
  - [ ] 14.7 Protect cluster failover across independent idempotency stores — [#94](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/94) — [Architecture L1087–L1105](ARCHITECTURE.md#L1087-L1105)
  - [ ] 14.8 Add cluster-wide request deadline and failover attempt budget — [#98](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/98) — [Architecture L1107–L1127](ARCHITECTURE.md#L1107-L1127)
  - [ ] 14.9 Expose structured cluster failure diagnostics — [#104](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/104) — [Architecture L1129–L1147](ARCHITECTURE.md#L1129-L1147)

### 15. Bulk scheduling cancellation and recovery (P0)

- [ ] 15.0 Bulk scheduling cancellation and recovery — [Architecture L1149–L1155](ARCHITECTURE.md#L1149-L1155)
  - [x] 15.1 Bound input and in-flight work — [Architecture L1157–L1163](ARCHITECTURE.md#L1157-L1163)
  - [ ] 15.2 Preserve ordered outcomes — [Architecture L1165–L1167](ARCHITECTURE.md#L1165-L1167)
  - [x] 15.3 Cancel and join owned async siblings — [Architecture L1169–L1173](ARCHITECTURE.md#L1169-L1173)
  - [ ] 15.4 Define sync cancellation limits — [Architecture L1175–L1177](ARCHITECTURE.md#L1175-L1177)
  - [ ] 15.5 Provide explicit failed-item resume — [Architecture L1179–L1181](ARCHITECTURE.md#L1179-L1181)
  - [ ] 15.6 Bound health probe concurrency — [Architecture L1183–L1185](ARCHITECTURE.md#L1183-L1185)
  - [ ] 15.7 Bound bulk scheduling queue memory — [#100](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/100) — [Architecture L1187–L1205](ARCHITECTURE.md#L1187-L1205)
  - [ ] 15.8 Define bulk partial-success recovery API — [#101](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/101) — [Architecture L1207–L1225](ARCHITECTURE.md#L1207-L1225)
  - [ ] 15.9 Prevent sequential health check head-of-line blocking — [#103](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/103) — [Architecture L1227–L1245](ARCHITECTURE.md#L1227-L1245)

### 16. Control plane transport and credentials (P0)

- [ ] 16.0 Control plane transport and credentials — [Architecture L1247–L1253](ARCHITECTURE.md#L1247-L1253)
  - [ ] 16.1 Preserve separate management namespace — [Architecture L1255–L1257](ARCHITECTURE.md#L1255-L1257)
  - [ ] 16.2 Validate exact token types — [Architecture L1259–L1261](ARCHITECTURE.md#L1259-L1261)
  - [x] 16.3 Adopt auth response transactionally — [Architecture L1263–L1265](ARCHITECTURE.md#L1263-L1265)
  - [x] 16.4 Guard session generations — [Architecture L1267–L1269](ARCHITECTURE.md#L1267-L1269)
  - [ ] 16.5 Handle expiry and reauthentication — [Architecture L1271–L1273](ARCHITECTURE.md#L1271-L1273)
  - [ ] 16.6 Qualify founder and worker flows — [Architecture L1275–L1277](ARCHITECTURE.md#L1275-L1277)
  - [ ] 16.7 Validate authentication response before replacing an existing session — [#130](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/130) — [Architecture L1279–L1297](ARCHITECTURE.md#L1279-L1297)
  - [ ] 16.8 Provide explicit expired-session handling — [#131](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/131) — [Architecture L1299–L1317](ARCHITECTURE.md#L1299-L1317)
  - [ ] 16.9 Add sync control-plane thread-safety contract — [#132](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/132) — [Architecture L1319–L1337](ARCHITECTURE.md#L1319-L1337)
  - [x] 16.10 Record control-plane token formats — baseline evidence only — [Architecture L1339–L1343](ARCHITECTURE.md#L1339-L1343)

### 17. Control-plane projects documents and capability preflight (P0)

- [ ] 17.0 Control-plane projects documents and capability preflight — [Architecture L1345–L1351](ARCHITECTURE.md#L1345-L1351)
  - [ ] 17.1 Qualify profile and capability reads — [Architecture L1353–L1355](ARCHITECTURE.md#L1353-L1355)
  - [ ] 17.2 Qualify project and document listing — [Architecture L1357–L1359](ARCHITECTURE.md#L1357-L1359)
  - [ ] 17.3 Preserve optimistic save contract — [Architecture L1361–L1363](ARCHITECTURE.md#L1361-L1363)
  - [ ] 17.4 Validate project command semantics — [Architecture L1365–L1367](ARCHITECTURE.md#L1365-L1367)
  - [ ] 17.5 Handle disabled features — [Architecture L1369–L1371](ARCHITECTURE.md#L1369-L1371)
  - [ ] 17.6 Test real server compatibility — [Architecture L1373–L1375](ARCHITECTURE.md#L1373-L1375)
  - [ ] 17.7 Expose conditional document save conflicts as typed errors — [#129](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/129) — [Architecture L1377–L1395](ARCHITECTURE.md#L1377-L1395)
  - [ ] 17.8 Add capability-aware control-plane operation preflight — [#134](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/134) — [Architecture L1397–L1415](ARCHITECTURE.md#L1397-L1415)

### 18. Control-plane identity roles membership and audit (P0)

- [ ] 18.0 Control-plane identity roles membership and audit — [Architecture L1417–L1423](ARCHITECTURE.md#L1417-L1423)
  - [ ] 18.1 Qualify profile updates — [Architecture L1425–L1427](ARCHITECTURE.md#L1425-L1427)
  - [ ] 18.2 Qualify roles and membership APIs — [Architecture L1429–L1431](ARCHITECTURE.md#L1429-L1431)
  - [ ] 18.3 Qualify invitation creation — [Architecture L1433–L1435](ARCHITECTURE.md#L1433-L1435)
  - [ ] 18.4 Qualify disabled member and revocation — [Architecture L1437–L1439](ARCHITECTURE.md#L1437-L1439)
  - [ ] 18.5 Qualify audit retrieval — [Architecture L1441–L1443](ARCHITECTURE.md#L1441-L1443)
  - [ ] 18.6 Maintain sync/async control-plane parity — [Architecture L1445–L1447](ARCHITECTURE.md#L1445-L1447)

### 19. Collaboration database browse and call integration (P1)

- [ ] 19.0 Collaboration database browse and call integration — [Architecture L1449–L1455](ARCHITECTURE.md#L1449-L1455)
  - [ ] 19.1 Qualify areas and messages — [Architecture L1457–L1459](ARCHITECTURE.md#L1457-L1459)
  - [ ] 19.2 Qualify notes and attachments listing — [Architecture L1461–L1463](ARCHITECTURE.md#L1461-L1463)
  - [ ] 19.3 Qualify read-only database browser — [Architecture L1465–L1467](ARCHITECTURE.md#L1465-L1467)
  - [ ] 19.4 Qualify call start/ticket — [Architecture L1469–L1471](ARCHITECTURE.md#L1469-L1471)
  - [ ] 19.5 Construct same-origin call URL — [Architecture L1473–L1475](ARCHITECTURE.md#L1473-L1475)
  - [ ] 19.6 Document signaling and client limits — [Architecture L1477–L1479](ARCHITECTURE.md#L1477-L1479)
  - [ ] 19.7 Provide message history traversal in control-plane SDK — [#133](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/133) — [Architecture L1481–L1499](ARCHITECTURE.md#L1481-L1499)

### 20. Attachment upload and source identity (P0)

- [ ] 20.0 Attachment upload and source identity — [Architecture L1501–L1507](ARCHITECTURE.md#L1501-L1507)
  - [ ] 20.1 Open only regular source files — [Architecture L1509–L1511](ARCHITECTURE.md#L1509-L1511)
  - [ ] 20.2 Bound attachment size — [Architecture L1513–L1515](ARCHITECTURE.md#L1513-L1515)
  - [ ] 20.3 Preserve immutable upload snapshot — [Architecture L1517–L1519](ARCHITECTURE.md#L1517-L1519)
  - [ ] 20.4 Offload blocking file I/O in async path — [Architecture L1521–L1523](ARCHITECTURE.md#L1521-L1523)
  - [ ] 20.5 Qualify failure and uncertain commit — [Architecture L1525–L1527](ARCHITECTURE.md#L1525-L1527)
  - [ ] 20.6 Test cross-platform source boundaries — [Architecture L1529–L1531](ARCHITECTURE.md#L1529-L1531)

### 21. Attachment downloads durability and destination policy (P0)

- [ ] 21.0 Attachment downloads durability and destination policy — [Architecture L1533–L1539](ARCHITECTURE.md#L1533-L1539)
  - [ ] 21.1 Stream to private temporary file — [Architecture L1541–L1543](ARCHITECTURE.md#L1541-L1543)
  - [ ] 21.2 Confine destination identity — [Architecture L1545–L1547](ARCHITECTURE.md#L1545-L1547)
  - [ ] 21.3 Make overwrite explicit — [Architecture L1549–L1551](ARCHITECTURE.md#L1549-L1551)
  - [ ] 21.4 Distinguish atomic visibility from durability — [Architecture L1553–L1555](ARCHITECTURE.md#L1553-L1555)
  - [ ] 21.5 Verify server integrity metadata — [Architecture L1557–L1559](ARCHITECTURE.md#L1557-L1559)
  - [ ] 21.6 Qualify async cancellation and cleanup — [Architecture L1561–L1563](ARCHITECTURE.md#L1561-L1563)
  - [ ] 21.7 Support memory-bounded streaming downloads — [#119](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/119) — [Architecture L1565–L1583](ARCHITECTURE.md#L1565-L1583)
  - [ ] 21.8 Make attachment overwrite policy explicit — [#125](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/125) — [Architecture L1585–L1603](ARCHITECTURE.md#L1585-L1603)
  - [ ] 21.9 Distinguish post-commit attachment durability failures — [#126](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/126) — [Architecture L1605–L1623](ARCHITECTURE.md#L1605-L1623)
  - [ ] 21.10 Support attachment destination identity confinement — [#127](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/127) — [Architecture L1625–L1643](ARCHITECTURE.md#L1625-L1643)
  - [ ] 21.11 Add attachment integrity contract for downloads — [#128](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/128) — [Architecture L1645–L1663](ARCHITECTURE.md#L1645-L1663)

### 22. DDM adapter type fidelity and conversion budgets (P1)

- [ ] 22.0 DDM adapter type fidelity and conversion budgets — [Architecture L1665–L1671](ARCHITECTURE.md#L1665-L1671)
  - [ ] 22.1 Keep DDM optional — [Architecture L1673–L1675](ARCHITECTURE.md#L1673-L1675)
  - [ ] 22.2 Define conversion domain — [Architecture L1677–L1679](ARCHITECTURE.md#L1677-L1679)
  - [x] 22.3 Preserve JSON mapping keys — [Architecture L1681–L1685](ARCHITECTURE.md#L1681-L1685)
  - [x] 22.4 Bound recursive conversion — [Architecture L1687–L1691](ARCHITECTURE.md#L1687-L1691)
  - [ ] 22.5 Preserve response root fidelity — [Architecture L1693–L1695](ARCHITECTURE.md#L1693-L1695)
  - [ ] 22.6 Align with DDM core evolution — [Architecture L1697–L1699](ARCHITECTURE.md#L1697-L1699)
  - [ ] 22.7 Qualify sync/async facades — [Architecture L1701–L1703](ARCHITECTURE.md#L1701-L1703)
  - [ ] 22.8 Bound recursive DDM conversion and detect cycles — [#135](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/135) — [Architecture L1705–L1723](ARCHITECTURE.md#L1705-L1723)
  - [ ] 22.9 Prevent DDM mapping key coercion collisions — [#136](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/136) — [Architecture L1725–L1743](ARCHITECTURE.md#L1725-L1743)
  - [ ] 22.10 Preserve DDM response root-type fidelity — [#137](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/137) — [Architecture L1745–L1763](ARCHITECTURE.md#L1745-L1763)
  - [x] 22.11 Record optional DDM extra — baseline evidence only — [Architecture L1765–L1769](ARCHITECTURE.md#L1765-L1769)

### 23. YoungLion integration and optional ecosystem (P1)

- [ ] 23.0 YoungLion integration and optional ecosystem — [Architecture L1771–L1777](ARCHITECTURE.md#L1771-L1777)
  - [ ] 23.1 Preserve YoungLion facade contract — [Architecture L1779–L1781](ARCHITECTURE.md#L1779-L1781)
  - [ ] 23.2 Add parity without duplicated semantics — [Architecture L1783–L1785](ARCHITECTURE.md#L1783-L1785)
  - [ ] 23.3 Qualify extras dependency boundaries — [Architecture L1787–L1789](ARCHITECTURE.md#L1787-L1789)
  - [ ] 23.4 Define future integration contract — [Architecture L1791–L1793](ARCHITECTURE.md#L1791-L1793)
  - [ ] 23.5 Keep examples secret-safe — [Architecture L1795–L1797](ARCHITECTURE.md#L1795-L1797)
  - [ ] 23.6 Document supported conversion limitations — [Architecture L1799–L1801](ARCHITECTURE.md#L1799-L1801)
  - [ ] 23.7 Provide async YoungLion facade parity — [#138](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/138) — [Architecture L1803–L1821](ARCHITECTURE.md#L1803-L1821)

### 24. Performance bounded memory and adaptive resource strategy (P1)

- [ ] 24.0 Performance bounded memory and adaptive resource strategy — [Architecture L1823–L1829](ARCHITECTURE.md#L1823-L1829)
  - [ ] 24.1 Measure real workload envelope — [Architecture L1831–L1833](ARCHITECTURE.md#L1831-L1833)
  - [ ] 24.2 Separate network I/O from CPU/file work — [Architecture L1835–L1837](ARCHITECTURE.md#L1835-L1837)
  - [ ] 24.3 Lazy fetch and unload response resources — [Architecture L1839–L1841](ARCHITECTURE.md#L1839-L1841)
  - [ ] 24.4 Bound global scheduling — [Architecture L1843–L1845](ARCHITECTURE.md#L1843-L1845)
  - [ ] 24.5 Choose automatic strategy by measured workload — [Architecture L1847–L1849](ARCHITECTURE.md#L1847-L1849)
  - [ ] 24.6 Benchmark sync vs async and bulk — [Architecture L1851–L1853](ARCHITECTURE.md#L1851-L1853)
  - [ ] 24.7 Keep dependency footprint minimal — [Architecture L1855–L1857](ARCHITECTURE.md#L1855-L1857)

### 25. Security privacy and failure injection (P0)

- [ ] 25.0 Security privacy and failure injection — [Architecture L1859–L1865](ARCHITECTURE.md#L1859-L1865)
  - [ ] 25.1 Maintain trust model — [Architecture L1867–L1869](ARCHITECTURE.md#L1867-L1869)
  - [ ] 25.2 Redact sensitive data consistently — [Architecture L1871–L1873](ARCHITECTURE.md#L1871-L1873)
  - [ ] 25.3 Test malicious/malformed inputs defensively — [Architecture L1875–L1877](ARCHITECTURE.md#L1875-L1877)
  - [ ] 25.4 Fault-inject lifecycle failures — [Architecture L1879–L1881](ARCHITECTURE.md#L1879-L1881)
  - [ ] 25.5 Keep transport verification strict — [Architecture L1883–L1885](ARCHITECTURE.md#L1883-L1885)
  - [ ] 25.6 Review dependencies and AI provenance — [Architecture L1887–L1889](ARCHITECTURE.md#L1887-L1889)

### 26. Typing documentation compatibility and installed package (P0)

- [ ] 26.0 Typing documentation compatibility and installed package — [Architecture L1891–L1897](ARCHITECTURE.md#L1891-L1897)
  - [ ] 26.1 Maintain public type surface — [Architecture L1899–L1901](ARCHITECTURE.md#L1899-L1901)
  - [ ] 26.2 Validate minimum and maximum dependencies — [Architecture L1903–L1905](ARCHITECTURE.md#L1903-L1905)
  - [x] 26.3 Check installed wheel outside checkout — [Architecture L1907–L1911](ARCHITECTURE.md#L1907-L1911)
  - [ ] 26.4 Verify documentation examples — [Architecture L1913–L1915](ARCHITECTURE.md#L1913-L1915)
  - [ ] 26.5 Maintain compatibility matrix — [Architecture L1917–L1919](ARCHITECTURE.md#L1917-L1919)
  - [ ] 26.6 Keep package metadata truthful — [Architecture L1921–L1923](ARCHITECTURE.md#L1921-L1923)
  - [ ] 26.7 Validate minimum and maximum supported HTTPX versions — [#139](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/139) — [Architecture L1925–L1943](ARCHITECTURE.md#L1925-L1943)
  - [ ] 26.8 Add installed-wheel public typing and import contract gate — [#140](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/140) — [Architecture L1945–L1963](ARCHITECTURE.md#L1945-L1963)

### 27. Server contract tests cross-platform CI and coverage (P0)

- [ ] 27.0 Server contract tests cross-platform CI and coverage — [Architecture L1965–L1971](ARCHITECTURE.md#L1965-L1971)
  - [ ] 27.1 Keep pinned main integration separate — [Architecture L1973–L1975](ARCHITECTURE.md#L1973-L1975)
  - [ ] 27.2 Expand real contract coverage — [Architecture L1977–L1979](ARCHITECTURE.md#L1977-L1979)
  - [ ] 27.3 Maintain Python 3.10–3.14 matrix — [Architecture L1981–L1985](ARCHITECTURE.md#L1981-L1985)
  - [ ] 27.4 Resolve current SDK workflow gap — [Architecture L1987–L1989](ARCHITECTURE.md#L1987-L1989)
  - [ ] 27.5 Qualify distro PEP 517 install — [Architecture L1991–L1993](ARCHITECTURE.md#L1991-L1993)
  - [ ] 27.6 Maintain critical branch coverage — [Architecture L1995–L1997](ARCHITECTURE.md#L1995-L1997)
  - [ ] 27.7 Verify branch ownership manifest and CodeQL — [Architecture L1999–L2001](ARCHITECTURE.md#L1999-L2001)
  - [x] 27.8 Record historical workflow outcomes — baseline evidence only — [Architecture L2003–L2007](ARCHITECTURE.md#L2003-L2007)

### 28. Reproducible package artifacts license and suite release (P0)

- [ ] 28.0 Reproducible package artifacts license and suite release — [Architecture L2009–L2015](ARCHITECTURE.md#L2009-L2015)
  - [ ] 28.1 Record existing release baseline — [Architecture L2017–L2019](ARCHITECTURE.md#L2017-L2019)
  - [ ] 28.2 Qualify reproducible distributions — [Architecture L2021–L2025](ARCHITECTURE.md#L2021-L2025)
  - [ ] 28.3 Validate artifact provenance — [Architecture L2027–L2029](ARCHITECTURE.md#L2027-L2029)
  - [ ] 28.4 Preserve actual license terms — [Architecture L2031–L2033](ARCHITECTURE.md#L2031-L2033)
  - [ ] 28.5 Review license metadata mismatch — [Architecture L2035–L2037](ARCHITECTURE.md#L2035-L2037)
  - [ ] 28.6 Keep publication manual and authorized — [Architecture L2039–L2041](ARCHITECTURE.md#L2039-L2041)
  - [ ] 28.7 Coordinate GitHub-first distribution — [Architecture L2043–L2045](ARCHITECTURE.md#L2043-L2045)
  - [x] 28.8 Record published component and license — baseline evidence only — [Architecture L2047–L2051](ARCHITECTURE.md#L2047-L2051)

### 29. Long-term SDK direction and governance (P2)

- [ ] 29.0 Long-term SDK direction and governance — [Architecture L2053–L2059](ARCHITECTURE.md#L2053-L2059)
  - [ ] 29.1 Maintain stable numbered requirements — [Architecture L2061–L2063](ARCHITECTURE.md#L2061-L2063)
  - [ ] 29.2 Define compatible future client generation — [Architecture L2065–L2067](ARCHITECTURE.md#L2065-L2067)
  - [ ] 29.3 Evaluate advanced streaming and transport adapters — [Architecture L2069–L2071](ARCHITECTURE.md#L2069-L2071)
  - [ ] 29.4 Evaluate enterprise features safely — [Architecture L2073–L2075](ARCHITECTURE.md#L2073-L2075)
  - [ ] 29.5 Expand optional DDM integration carefully — [Architecture L2077–L2079](ARCHITECTURE.md#L2077-L2079)
  - [ ] 29.6 Define v1 acceptance without release promise — [Architecture L2081–L2083](ARCHITECTURE.md#L2081-L2083)
  - [ ] 29.7 Record human and AI review — [Architecture L2085–L2087](ARCHITECTURE.md#L2085-L2087)

## Open issue coverage

| Issue | Primary brief |
| --- | --- |
| [#106](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/106) | 4.7 |
| [#107](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/107) | 4.8 |
| [#108](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/108) | 4.9 |
| [#109](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/109) | 4.10 |
| [#110](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/110) | 5.7 |
| [#111](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/111) | 5.8 |
| [#105](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/105) | 6.7 |
| [#113](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/113) | 6.8 |
| [#114](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/114) | 6.9 |
| [#90](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/90) | 7.8 |
| [#91](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/91) | 7.9 |
| [#92](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/92) | 7.10 |
| [#93](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/93) | 7.11 |
| [#115](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/115) | 8.7 |
| [#116](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/116) | 8.8 |
| [#117](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/117) | 8.9 |
| [#118](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/118) | 8.10 |
| [#120](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/120) | 10.7 |
| [#121](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/121) | 10.8 |
| [#122](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/122) | 10.9 |
| [#123](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/123) | 10.10 |
| [#124](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/124) | 11.7 |
| [#97](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/97) | 12.7 |
| [#102](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/102) | 12.8 |
| [#95](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/95) | 13.7 |
| [#96](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/96) | 13.8 |
| [#99](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/99) | 13.9 |
| [#94](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/94) | 14.7 |
| [#98](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/98) | 14.8 |
| [#104](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/104) | 14.9 |
| [#100](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/100) | 15.7 |
| [#101](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/101) | 15.8 |
| [#103](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/103) | 15.9 |
| [#130](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/130) | 16.7 |
| [#131](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/131) | 16.8 |
| [#132](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/132) | 16.9 |
| [#129](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/129) | 17.7 |
| [#134](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/134) | 17.8 |
| [#133](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/133) | 19.7 |
| [#119](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/119) | 21.7 |
| [#125](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/125) | 21.8 |
| [#126](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/126) | 21.9 |
| [#127](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/127) | 21.10 |
| [#128](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/128) | 21.11 |
| [#135](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/135) | 22.8 |
| [#136](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/136) | 22.9 |
| [#137](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/137) | 22.10 |
| [#138](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/138) | 23.7 |
| [#139](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/139) | 26.7 |
| [#140](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/140) | 26.8 |

## Existing PR dependencies

#209 response budget hard-ceiling proposal remains open; compare against 6 and issue #105 before implementation. #211 distribution belongs to main. Do not merge any PR from this task.

## Evidence maintenance

Record exact tests and material GPT-6.2 documentation assistance; maintainer human review pending. Update public contract and examples as behavior changes, regenerate manifest. No issue/PR/release mutation.
