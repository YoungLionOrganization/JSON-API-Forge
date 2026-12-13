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
| Client safety | 1–7, 26 | Scoped credentials/URL, ownership and bounds, strict JSON and explicit mutation replay |
| Wire and collection contracts | 8–11 | Typed errors/metadata, canonical CRUD/RPC, lazy bounded pagination, atomic batch |
| Enterprise | 12–15 | Transactional construction, circuit and routing correctness, shared-domain replay and bounded bulk |
| Management and integrations | 16–24 | Safe sessions, scoped editing/collaboration, attachment integrity, optional DDM/YoungLion, measured resources |
| Release and future | 25, 27–29 | Real main and installed-wheel tests, platform matrix, reproducibility and owner approval |

Dependencies: 1–6→7; 7→14/15; 5/6→9–11; 12→13→14→15; 3/4/6/7→16–21; 5/6→22/23; 24/26/29 throughout; 25/27 before 28. Critical security work may proceed immediately.

## Verification plan

### 1. Package boundary public API and ownership (P0)

- [ ] 1.0 Package boundary public API and ownership — [Architecture L41–L45](ARCHITECTURE.md#L41-L45)
  - [ ] 1.1 Preserve independent distribution — [Architecture L47–L49](ARCHITECTURE.md#L47-L49)
  - [ ] 1.2 Maintain public exports — [Architecture L51–L53](ARCHITECTURE.md#L51-L53)
  - [ ] 1.3 Define SemVer and deprecation policy — [Architecture L55–L57](ARCHITECTURE.md#L55-L57)
  - [ ] 1.4 Keep optional integrations lazy — [Architecture L59–L61](ARCHITECTURE.md#L59-L61)
  - [ ] 1.5 Preserve generic response type — [Architecture L63–L65](ARCHITECTURE.md#L63-L65)
  - [ ] 1.6 Document source baseline — [Architecture L67–L69](ARCHITECTURE.md#L67-L69)
  - [x] 1.7 Record independent package identity — baseline evidence only — [Architecture L71–L75](ARCHITECTURE.md#L71-L75)

### 2. Client lifecycle transport ownership and sync/async parity (P0)

- [ ] 2.0 Client lifecycle transport ownership and sync/async parity — [Architecture L77–L81](ARCHITECTURE.md#L77-L81)
  - [ ] 2.1 Define client-owned transport — [Architecture L83–L85](ARCHITECTURE.md#L83-L85)
  - [ ] 2.2 Qualify synchronous context manager — [Architecture L87–L89](ARCHITECTURE.md#L87-L89)
  - [ ] 2.3 Qualify asynchronous context manager — [Architecture L91–L93](ARCHITECTURE.md#L91-L93)
  - [ ] 2.4 Preserve async stream ownership — [Architecture L95–L97](ARCHITECTURE.md#L95-L97)
  - [ ] 2.5 Keep sync/async public parity — [Architecture L99–L101](ARCHITECTURE.md#L99-L101)
  - [ ] 2.6 Bound client and response lifetimes — [Architecture L103–L105](ARCHITECTURE.md#L103-L105)

### 3. URL path origin and request construction (P0)

- [ ] 3.0 URL path origin and request construction — [Architecture L107–L111](ARCHITECTURE.md#L107-L111)
  - [ ] 3.1 Validate canonical base URL — [Architecture L113–L115](ARCHITECTURE.md#L113-L115)
  - [ ] 3.2 Encode project/resource/item paths — [Architecture L117–L119](ARCHITECTURE.md#L117-L119)
  - [ ] 3.3 Preserve resource route structure — [Architecture L121–L123](ARCHITECTURE.md#L121-L123)
  - [ ] 3.4 Validate query params and headers — [Architecture L125–L127](ARCHITECTURE.md#L125-L127)
  - [ ] 3.5 Disable unsafe redirects and ambient state — [Architecture L129–L131](ARCHITECTURE.md#L129-L131)
  - [ ] 3.6 Qualify general request interface — [Architecture L133–L135](ARCHITECTURE.md#L133-L135)

### 4. Credentials TLS proxy and connection policy (P0)

- [ ] 4.0 Credentials TLS proxy and connection policy — [Architecture L137–L141](ARCHITECTURE.md#L137-L141)
  - [ ] 4.1 Separate credential types — [Architecture L143–L145](ARCHITECTURE.md#L143-L145)
  - [ ] 4.2 Protect authorization headers — [Architecture L147–L149](ARCHITECTURE.md#L147-L149)
  - [ ] 4.3 Keep TLS verification on — [Architecture L151–L153](ARCHITECTURE.md#L151-L153)
  - [ ] 4.4 Document HTTPX configuration surface — [Architecture L155–L157](ARCHITECTURE.md#L155-L157)
  - [ ] 4.5 Qualify explicit private endpoint policy — [Architecture L159–L161](ARCHITECTURE.md#L159-L161)
  - [ ] 4.6 Test transport failure without network exposure — [Architecture L163–L165](ARCHITECTURE.md#L163-L165)
  - [ ] 4.7 Add configurable HTTP connection pool limits — [#106](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/106) — [Architecture L167–L185](ARCHITECTURE.md#L167-L185)
  - [ ] 4.8 Support explicit private CA and mutual TLS configuration — [#107](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/107) — [Architecture L187–L205](ARCHITECTURE.md#L187-L205)
  - [ ] 4.9 Provide opt-in controlled proxy support — [#108](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/108) — [Architecture L207–L225](ARCHITECTURE.md#L207-L225)
  - [ ] 4.10 Make request credential policy explicit and typed — [#109](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/109) — [Architecture L227–L245](ARCHITECTURE.md#L227-L245)

### 5. Request bodies JSON fidelity and outbound budgets (P0)

- [ ] 5.0 Request bodies JSON fidelity and outbound budgets — [Architecture L247–L251](ARCHITECTURE.md#L247-L251)
  - [ ] 5.1 Separate omitted body from JSON null — [Architecture L253–L255](ARCHITECTURE.md#L253-L255)
  - [ ] 5.2 Validate finite JSON payloads — [Architecture L257–L259](ARCHITECTURE.md#L257-L259)
  - [ ] 5.3 Bound serialization before sending — [Architecture L261–L263](ARCHITECTURE.md#L261-L263)
  - [ ] 5.4 Separate JSON multipart and raw body — [Architecture L265–L267](ARCHITECTURE.md#L265-L267)
  - [ ] 5.5 Preserve header and request ID identity — [Architecture L269–L271](ARCHITECTURE.md#L269-L271)
  - [ ] 5.6 Qualify custom request extension — [Architecture L273–L275](ARCHITECTURE.md#L273-L275)
  - [ ] 5.7 Distinguish intentional JSON null from omitted request body — [#110](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/110) — [Architecture L277–L295](ARCHITECTURE.md#L277-L295)
  - [ ] 5.8 Enforce outbound request body byte budgets — [#111](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/111) — [Architecture L297–L315](ARCHITECTURE.md#L297-L315)

### 6. Response decoding protocol errors and bounds (P0)

- [ ] 6.0 Response decoding protocol errors and bounds — [Architecture L317–L321](ARCHITECTURE.md#L317-L321)
  - [ ] 6.1 Validate response body budget — [Architecture L323–L325](ARCHITECTURE.md#L323-L325)
  - [ ] 6.2 Preserve strict duplicate JSON rejection — [Architecture L327–L329](ARCHITECTURE.md#L327-L329)
  - [ ] 6.3 Decode status and body semantics — [Architecture L331–L333](ARCHITECTURE.md#L331-L333)
  - [ ] 6.4 Preserve response metadata — [Architecture L335–L337](ARCHITECTURE.md#L335-L337)
  - [ ] 6.5 Bound error response parsing — [Architecture L339–L341](ARCHITECTURE.md#L339-L341)
  - [ ] 6.6 Qualify sync/async response cleanup — [Architecture L343–L345](ARCHITECTURE.md#L343-L345)
  - [ ] 6.7 Validate exact response-budget parameter types and ceilings — [#105](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/105) — [Architecture L347–L365](ARCHITECTURE.md#L347-L365)
  - [ ] 6.8 Validate response content type and empty-body semantics — [#113](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/113) — [Architecture L367–L385](ARCHITECTURE.md#L367-L385)
  - [ ] 6.9 Introduce a dedicated protocol error taxonomy — [#114](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/114) — [Architecture L387–L405](ARCHITECTURE.md#L387-L405)
  - [x] 6.10 Record duplicate JSON error export — baseline evidence only — [Architecture L407–L411](ARCHITECTURE.md#L407-L411)

### 7. Retry deadlines and safe mutation replay (P0)

- [ ] 7.0 Retry deadlines and safe mutation replay — [Architecture L413–L417](ARCHITECTURE.md#L413-L417)
  - [ ] 7.1 Preserve bounded retry options — [Architecture L419–L421](ARCHITECTURE.md#L419-L421)
  - [ ] 7.2 Define end-to-end deadline — [Architecture L423–L425](ARCHITECTURE.md#L423-L425)
  - [ ] 7.3 Classify safe read replay — [Architecture L427–L429](ARCHITECTURE.md#L427-L429)
  - [ ] 7.4 Do not assume method implies safe mutation — [Architecture L431–L433](ARCHITECTURE.md#L431-L433)
  - [ ] 7.5 Treat multipart as non-replayable — [Architecture L435–L437](ARCHITECTURE.md#L435-L437)
  - [ ] 7.6 Keep same request identity per retry — [Architecture L439–L441](ARCHITECTURE.md#L439-L441)
  - [ ] 7.7 Test retries with controlled clock — [Architecture L443–L445](ARCHITECTURE.md#L443-L445)
  - [ ] 7.8 Honor HTTP-date Retry-After values — [#90](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/90) — [Architecture L447–L465](ARCHITECTURE.md#L447-L465)
  - [ ] 7.9 Enforce an end-to-end retry deadline — [#91](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/91) — [Architecture L467–L485](ARCHITECTURE.md#L467-L485)
  - [ ] 7.10 Distinguish permanent transport failures from retryable ones — [#92](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/92) — [Architecture L487–L505](ARCHITECTURE.md#L487-L505)
  - [ ] 7.11 Require explicit mutation replay contract — [#93](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/93) — [Architecture L507–L525](ARCHITECTURE.md#L507-L525)
  - [x] 7.12 Record current retry policy defaults — baseline evidence only — [Architecture L527–L531](ARCHITECTURE.md#L527-L531)

### 8. Request observers diagnostics and typed headers (P1)

- [ ] 8.0 Request observers diagnostics and typed headers — [Architecture L533–L537](ARCHITECTURE.md#L533-L537)
  - [ ] 8.1 Preserve structured RequestAttempt — [Architecture L539–L541](ARCHITECTURE.md#L539-L541)
  - [ ] 8.2 Separate observer path template and actual resource — [Architecture L543–L545](ARCHITECTURE.md#L543-L545)
  - [ ] 8.3 Bound diagnostic serialization — [Architecture L547–L549](ARCHITECTURE.md#L547-L549)
  - [ ] 8.4 Define observer failure policy — [Architecture L551–L553](ARCHITECTURE.md#L551-L553)
  - [ ] 8.5 Expose response headers as typed metadata — [Architecture L555–L557](ARCHITECTURE.md#L555-L557)
  - [ ] 8.6 Qualify metrics and tracing integration — [Architecture L559–L561](ARCHITECTURE.md#L559-L561)
  - [ ] 8.7 Bound and redact structured diagnostics serialization — [#115](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/115) — [Architecture L563–L581](ARCHITECTURE.md#L563-L581)
  - [ ] 8.8 Separate route templates from observer resource identifiers — [#116](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/116) — [Architecture L583–L601](ARCHITECTURE.md#L583-L601)
  - [ ] 8.9 Add async-safe observer delivery — [#117](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/117) — [Architecture L603–L621](ARCHITECTURE.md#L603-L621)
  - [ ] 8.10 Expose typed rate-limit and pagination response headers — [#118](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/118) — [Architecture L623–L641](ARCHITECTURE.md#L623-L641)

### 9. CRUD named operations and API contract (P0)

- [ ] 9.0 CRUD named operations and API contract — [Architecture L643–L647](ARCHITECTURE.md#L643-L647)
  - [ ] 9.1 Qualify health and metadata — [Architecture L649–L651](ARCHITECTURE.md#L649-L651)
  - [ ] 9.2 Qualify list/get/create/update/delete — [Architecture L653–L655](ARCHITECTURE.md#L653-L655)
  - [ ] 9.3 Qualify named RPC operations — [Architecture L657–L659](ARCHITECTURE.md#L657-L659)
  - [ ] 9.4 Preserve partial update vs replace — [Architecture L661–L663](ARCHITECTURE.md#L661-L663)
  - [ ] 9.5 Handle conflicts and denied access — [Architecture L665–L667](ARCHITECTURE.md#L665-L667)
  - [ ] 9.6 Maintain contract fixture matrix — [Architecture L669–L671](ARCHITECTURE.md#L669-L671)

### 10. Offset cursor pagination and traversal (P0)

- [ ] 10.0 Offset cursor pagination and traversal — [Architecture L673–L677](ARCHITECTURE.md#L673-L677)
  - [ ] 10.1 Keep offset default and cursor explicit — [Architecture L679–L681](ARCHITECTURE.md#L679-L681)
  - [ ] 10.2 Preserve filters across pages — [Architecture L683–L685](ARCHITECTURE.md#L683-L685)
  - [ ] 10.3 Fetch lazily and bound one page — [Architecture L687–L689](ARCHITECTURE.md#L687-L689)
  - [ ] 10.4 Detect malformed or repeated continuation — [Architecture L691–L693](ARCHITECTURE.md#L691-L693)
  - [ ] 10.5 Define checkpoint semantics — [Architecture L695–L697](ARCHITECTURE.md#L695-L697)
  - [ ] 10.6 Qualify snapshot consistency only with server support — [Architecture L699–L701](ARCHITECTURE.md#L699-L701)
  - [ ] 10.7 Add configurable page-request ceiling and elapsed-time budget — [#120](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/120) — [Architecture L703–L721](ARCHITECTURE.md#L703-L721)
  - [ ] 10.8 Validate offset and continuation metadata against request — [#121](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/121) — [Architecture L723–L741](ARCHITECTURE.md#L723-L741)
  - [ ] 10.9 Make pagination resumable with explicit checkpoint state — [#122](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/122) — [Architecture L743–L761](ARCHITECTURE.md#L743-L761)
  - [ ] 10.10 Support snapshot-consistent pagination contracts — [#123](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/123) — [Architecture L763–L781](ARCHITECTURE.md#L763-L781)
  - [x] 10.11 Record existing traversal contract — baseline evidence only — [Architecture L783–L787](ARCHITECTURE.md#L783-L787)

### 11. Atomic batch and bulk outcome contracts (P0)

- [ ] 11.0 Atomic batch and bulk outcome contracts — [Architecture L789–L793](ARCHITECTURE.md#L789-L793)
  - [ ] 11.1 Preserve one server atomic batch — [Architecture L795–L797](ARCHITECTURE.md#L795-L797)
  - [ ] 11.2 Distinguish batch from cluster bulk — [Architecture L799–L801](ARCHITECTURE.md#L799-L801)
  - [ ] 11.3 Validate batch response and per-item outcomes — [Architecture L803–L805](ARCHITECTURE.md#L803-L805)
  - [ ] 11.4 Handle uncertain batch outcome — [Architecture L807–L809](ARCHITECTURE.md#L807-L809)
  - [ ] 11.5 Qualify body and count budgets — [Architecture L811–L813](ARCHITECTURE.md#L811-L813)
  - [ ] 11.6 Exercise real server batch fixture — [Architecture L815–L817](ARCHITECTURE.md#L815-L817)
  - [ ] 11.7 Add typed per-item batch outcome validation — [#124](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/124) — [Architecture L819–L837](ARCHITECTURE.md#L819-L837)
  - [x] 11.8 Record existing atomic batch contract — baseline evidence only — [Architecture L839–L843](ARCHITECTURE.md#L839-L843)

### 12. Enterprise endpoint and cluster lifecycle (P0)

- [ ] 12.0 Enterprise endpoint and cluster lifecycle — [Architecture L845–L849](ARCHITECTURE.md#L845-L849)
  - [ ] 12.1 Validate endpoint identity — [Architecture L851–L853](ARCHITECTURE.md#L851-L853)
  - [ ] 12.2 Separate client factory and ownership — [Architecture L855–L857](ARCHITECTURE.md#L855-L857)
  - [ ] 12.3 Construct cluster transactionally — [Architecture L859–L861](ARCHITECTURE.md#L859-L861)
  - [ ] 12.4 Qualify sync/async context manager — [Architecture L863–L865](ARCHITECTURE.md#L863-L865)
  - [ ] 12.5 Define endpoint health source — [Architecture L867–L869](ARCHITECTURE.md#L867-L869)
  - [ ] 12.6 Preserve independent endpoint credentials — [Architecture L871–L873](ARCHITECTURE.md#L871-L873)
  - [ ] 12.7 Implement cluster endpoint construction rollback — [#97](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/97) — [Architecture L875–L893](ARCHITECTURE.md#L875-L893)
  - [ ] 12.8 Support per-endpoint transport configuration — [#102](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/102) — [Architecture L895–L913](ARCHITECTURE.md#L895-L913)

### 13. Weighted routing and circuit breaker state (P0)

- [ ] 13.0 Weighted routing and circuit breaker state — [Architecture L915–L919](ARCHITECTURE.md#L915-L919)
  - [ ] 13.1 Define routing strategies — [Architecture L921–L923](ARCHITECTURE.md#L921-L923)
  - [ ] 13.2 Preserve endpoint affinity — [Architecture L925–L927](ARCHITECTURE.md#L925-L927)
  - [ ] 13.3 Define breaker state machine — [Architecture L929–L931](ARCHITECTURE.md#L929-L931)
  - [ ] 13.4 Classify breaker outcomes — [Architecture L933–L935](ARCHITECTURE.md#L933-L935)
  - [ ] 13.5 Qualify concurrency safety — [Architecture L937–L939](ARCHITECTURE.md#L937-L939)
  - [ ] 13.6 Expose read-only observability — [Architecture L941–L943](ARCHITECTURE.md#L941-L943)
  - [ ] 13.7 Implement half-open circuit-breaker admission — [#95](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/95) — [Architecture L945–L963](ARCHITECTURE.md#L945-L963)
  - [ ] 13.8 Correct weighted rendezvous distribution — [#96](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/96) — [Architecture L965–L983](ARCHITECTURE.md#L965-L983)
  - [ ] 13.9 Add circuit-breaker state observability — [#99](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/99) — [Architecture L985–L1003](ARCHITECTURE.md#L985-L1003)

### 14. Cluster failover consistency and total budgets (P0)

- [ ] 14.0 Cluster failover consistency and total budgets — [Architecture L1005–L1009](ARCHITECTURE.md#L1005-L1009)
  - [ ] 14.1 Restrict mutation failover by default — [Architecture L1011–L1013](ARCHITECTURE.md#L1011-L1013)
  - [ ] 14.2 Share total request budget — [Architecture L1015–L1017](ARCHITECTURE.md#L1015-L1017)
  - [ ] 14.3 Define safe failover error classes — [Architecture L1019–L1021](ARCHITECTURE.md#L1019-L1021)
  - [ ] 14.4 Preserve request and routing identity — [Architecture L1023–L1025](ARCHITECTURE.md#L1023-L1025)
  - [ ] 14.5 Handle all endpoints unavailable — [Architecture L1027–L1029](ARCHITECTURE.md#L1027-L1029)
  - [ ] 14.6 Qualify independent store failure — [Architecture L1031–L1033](ARCHITECTURE.md#L1031-L1033)
  - [ ] 14.7 Protect cluster failover across independent idempotency stores — [#94](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/94) — [Architecture L1035–L1053](ARCHITECTURE.md#L1035-L1053)
  - [ ] 14.8 Add cluster-wide request deadline and failover attempt budget — [#98](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/98) — [Architecture L1055–L1073](ARCHITECTURE.md#L1055-L1073)
  - [ ] 14.9 Expose structured cluster failure diagnostics — [#104](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/104) — [Architecture L1075–L1093](ARCHITECTURE.md#L1075-L1093)

### 15. Bulk scheduling cancellation and recovery (P0)

- [ ] 15.0 Bulk scheduling cancellation and recovery — [Architecture L1095–L1099](ARCHITECTURE.md#L1095-L1099)
  - [ ] 15.1 Bound input and in-flight work — [Architecture L1101–L1103](ARCHITECTURE.md#L1101-L1103)
  - [ ] 15.2 Preserve ordered outcomes — [Architecture L1105–L1107](ARCHITECTURE.md#L1105-L1107)
  - [ ] 15.3 Cancel and join owned async siblings — [Architecture L1109–L1111](ARCHITECTURE.md#L1109-L1111)
  - [ ] 15.4 Define sync cancellation limits — [Architecture L1113–L1115](ARCHITECTURE.md#L1113-L1115)
  - [ ] 15.5 Provide explicit failed-item resume — [Architecture L1117–L1119](ARCHITECTURE.md#L1117-L1119)
  - [ ] 15.6 Bound health probe concurrency — [Architecture L1121–L1123](ARCHITECTURE.md#L1121-L1123)
  - [ ] 15.7 Bound bulk scheduling queue memory — [#100](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/100) — [Architecture L1125–L1143](ARCHITECTURE.md#L1125-L1143)
  - [ ] 15.8 Define bulk partial-success recovery API — [#101](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/101) — [Architecture L1145–L1163](ARCHITECTURE.md#L1145-L1163)
  - [ ] 15.9 Prevent sequential health check head-of-line blocking — [#103](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/103) — [Architecture L1165–L1183](ARCHITECTURE.md#L1165-L1183)

### 16. Control plane transport and credentials (P0)

- [ ] 16.0 Control plane transport and credentials — [Architecture L1185–L1189](ARCHITECTURE.md#L1185-L1189)
  - [ ] 16.1 Preserve separate management namespace — [Architecture L1191–L1193](ARCHITECTURE.md#L1191-L1193)
  - [ ] 16.2 Validate exact token types — [Architecture L1195–L1197](ARCHITECTURE.md#L1195-L1197)
  - [ ] 16.3 Adopt auth response transactionally — [Architecture L1199–L1201](ARCHITECTURE.md#L1199-L1201)
  - [ ] 16.4 Guard session generations — [Architecture L1203–L1205](ARCHITECTURE.md#L1203-L1205)
  - [ ] 16.5 Handle expiry and reauthentication — [Architecture L1207–L1209](ARCHITECTURE.md#L1207-L1209)
  - [ ] 16.6 Qualify founder and worker flows — [Architecture L1211–L1213](ARCHITECTURE.md#L1211-L1213)
  - [ ] 16.7 Validate authentication response before replacing an existing session — [#130](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/130) — [Architecture L1215–L1233](ARCHITECTURE.md#L1215-L1233)
  - [ ] 16.8 Provide explicit expired-session handling — [#131](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/131) — [Architecture L1235–L1253](ARCHITECTURE.md#L1235-L1253)
  - [ ] 16.9 Add sync control-plane thread-safety contract — [#132](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/132) — [Architecture L1255–L1273](ARCHITECTURE.md#L1255-L1273)
  - [x] 16.10 Record control-plane token formats — baseline evidence only — [Architecture L1275–L1279](ARCHITECTURE.md#L1275-L1279)

### 17. Control-plane projects documents and capability preflight (P0)

- [ ] 17.0 Control-plane projects documents and capability preflight — [Architecture L1281–L1285](ARCHITECTURE.md#L1281-L1285)
  - [ ] 17.1 Qualify profile and capability reads — [Architecture L1287–L1289](ARCHITECTURE.md#L1287-L1289)
  - [ ] 17.2 Qualify project and document listing — [Architecture L1291–L1293](ARCHITECTURE.md#L1291-L1293)
  - [ ] 17.3 Preserve optimistic save contract — [Architecture L1295–L1297](ARCHITECTURE.md#L1295-L1297)
  - [ ] 17.4 Validate project command semantics — [Architecture L1299–L1301](ARCHITECTURE.md#L1299-L1301)
  - [ ] 17.5 Handle disabled features — [Architecture L1303–L1305](ARCHITECTURE.md#L1303-L1305)
  - [ ] 17.6 Test real server compatibility — [Architecture L1307–L1309](ARCHITECTURE.md#L1307-L1309)
  - [ ] 17.7 Expose conditional document save conflicts as typed errors — [#129](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/129) — [Architecture L1311–L1329](ARCHITECTURE.md#L1311-L1329)
  - [ ] 17.8 Add capability-aware control-plane operation preflight — [#134](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/134) — [Architecture L1331–L1349](ARCHITECTURE.md#L1331-L1349)

### 18. Control-plane identity roles membership and audit (P0)

- [ ] 18.0 Control-plane identity roles membership and audit — [Architecture L1351–L1355](ARCHITECTURE.md#L1351-L1355)
  - [ ] 18.1 Qualify profile updates — [Architecture L1357–L1359](ARCHITECTURE.md#L1357-L1359)
  - [ ] 18.2 Qualify roles and membership APIs — [Architecture L1361–L1363](ARCHITECTURE.md#L1361-L1363)
  - [ ] 18.3 Qualify invitation creation — [Architecture L1365–L1367](ARCHITECTURE.md#L1365-L1367)
  - [ ] 18.4 Qualify disabled member and revocation — [Architecture L1369–L1371](ARCHITECTURE.md#L1369-L1371)
  - [ ] 18.5 Qualify audit retrieval — [Architecture L1373–L1375](ARCHITECTURE.md#L1373-L1375)
  - [ ] 18.6 Maintain sync/async control-plane parity — [Architecture L1377–L1379](ARCHITECTURE.md#L1377-L1379)

### 19. Collaboration database browse and call integration (P1)

- [ ] 19.0 Collaboration database browse and call integration — [Architecture L1381–L1385](ARCHITECTURE.md#L1381-L1385)
  - [ ] 19.1 Qualify areas and messages — [Architecture L1387–L1389](ARCHITECTURE.md#L1387-L1389)
  - [ ] 19.2 Qualify notes and attachments listing — [Architecture L1391–L1393](ARCHITECTURE.md#L1391-L1393)
  - [ ] 19.3 Qualify read-only database browser — [Architecture L1395–L1397](ARCHITECTURE.md#L1395-L1397)
  - [ ] 19.4 Qualify call start/ticket — [Architecture L1399–L1401](ARCHITECTURE.md#L1399-L1401)
  - [ ] 19.5 Construct same-origin call URL — [Architecture L1403–L1405](ARCHITECTURE.md#L1403-L1405)
  - [ ] 19.6 Document signaling and client limits — [Architecture L1407–L1409](ARCHITECTURE.md#L1407-L1409)
  - [ ] 19.7 Provide message history traversal in control-plane SDK — [#133](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/133) — [Architecture L1411–L1429](ARCHITECTURE.md#L1411-L1429)

### 20. Attachment upload and source identity (P0)

- [ ] 20.0 Attachment upload and source identity — [Architecture L1431–L1435](ARCHITECTURE.md#L1431-L1435)
  - [ ] 20.1 Open only regular source files — [Architecture L1437–L1439](ARCHITECTURE.md#L1437-L1439)
  - [ ] 20.2 Bound attachment size — [Architecture L1441–L1443](ARCHITECTURE.md#L1441-L1443)
  - [ ] 20.3 Preserve immutable upload snapshot — [Architecture L1445–L1447](ARCHITECTURE.md#L1445-L1447)
  - [ ] 20.4 Offload blocking file I/O in async path — [Architecture L1449–L1451](ARCHITECTURE.md#L1449-L1451)
  - [ ] 20.5 Qualify failure and uncertain commit — [Architecture L1453–L1455](ARCHITECTURE.md#L1453-L1455)
  - [ ] 20.6 Test cross-platform source boundaries — [Architecture L1457–L1459](ARCHITECTURE.md#L1457-L1459)

### 21. Attachment downloads durability and destination policy (P0)

- [ ] 21.0 Attachment downloads durability and destination policy — [Architecture L1461–L1465](ARCHITECTURE.md#L1461-L1465)
  - [ ] 21.1 Stream to private temporary file — [Architecture L1467–L1469](ARCHITECTURE.md#L1467-L1469)
  - [ ] 21.2 Confine destination identity — [Architecture L1471–L1473](ARCHITECTURE.md#L1471-L1473)
  - [ ] 21.3 Make overwrite explicit — [Architecture L1475–L1477](ARCHITECTURE.md#L1475-L1477)
  - [ ] 21.4 Distinguish atomic visibility from durability — [Architecture L1479–L1481](ARCHITECTURE.md#L1479-L1481)
  - [ ] 21.5 Verify server integrity metadata — [Architecture L1483–L1485](ARCHITECTURE.md#L1483-L1485)
  - [ ] 21.6 Qualify async cancellation and cleanup — [Architecture L1487–L1489](ARCHITECTURE.md#L1487-L1489)
  - [ ] 21.7 Support memory-bounded streaming downloads — [#119](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/119) — [Architecture L1491–L1509](ARCHITECTURE.md#L1491-L1509)
  - [ ] 21.8 Make attachment overwrite policy explicit — [#125](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/125) — [Architecture L1511–L1529](ARCHITECTURE.md#L1511-L1529)
  - [ ] 21.9 Distinguish post-commit attachment durability failures — [#126](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/126) — [Architecture L1531–L1549](ARCHITECTURE.md#L1531-L1549)
  - [ ] 21.10 Support attachment destination identity confinement — [#127](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/127) — [Architecture L1551–L1569](ARCHITECTURE.md#L1551-L1569)
  - [ ] 21.11 Add attachment integrity contract for downloads — [#128](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/128) — [Architecture L1571–L1589](ARCHITECTURE.md#L1571-L1589)

### 22. DDM adapter type fidelity and conversion budgets (P1)

- [ ] 22.0 DDM adapter type fidelity and conversion budgets — [Architecture L1591–L1595](ARCHITECTURE.md#L1591-L1595)
  - [ ] 22.1 Keep DDM optional — [Architecture L1597–L1599](ARCHITECTURE.md#L1597-L1599)
  - [ ] 22.2 Define conversion domain — [Architecture L1601–L1603](ARCHITECTURE.md#L1601-L1603)
  - [ ] 22.3 Preserve JSON mapping keys — [Architecture L1605–L1607](ARCHITECTURE.md#L1605-L1607)
  - [ ] 22.4 Bound recursive conversion — [Architecture L1609–L1611](ARCHITECTURE.md#L1609-L1611)
  - [ ] 22.5 Preserve response root fidelity — [Architecture L1613–L1615](ARCHITECTURE.md#L1613-L1615)
  - [ ] 22.6 Align with DDM core evolution — [Architecture L1617–L1619](ARCHITECTURE.md#L1617-L1619)
  - [ ] 22.7 Qualify sync/async facades — [Architecture L1621–L1623](ARCHITECTURE.md#L1621-L1623)
  - [ ] 22.8 Bound recursive DDM conversion and detect cycles — [#135](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/135) — [Architecture L1625–L1643](ARCHITECTURE.md#L1625-L1643)
  - [ ] 22.9 Prevent DDM mapping key coercion collisions — [#136](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/136) — [Architecture L1645–L1663](ARCHITECTURE.md#L1645-L1663)
  - [ ] 22.10 Preserve DDM response root-type fidelity — [#137](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/137) — [Architecture L1665–L1683](ARCHITECTURE.md#L1665-L1683)
  - [x] 22.11 Record optional DDM extra — baseline evidence only — [Architecture L1685–L1689](ARCHITECTURE.md#L1685-L1689)

### 23. YoungLion integration and optional ecosystem (P1)

- [ ] 23.0 YoungLion integration and optional ecosystem — [Architecture L1691–L1695](ARCHITECTURE.md#L1691-L1695)
  - [ ] 23.1 Preserve YoungLion facade contract — [Architecture L1697–L1699](ARCHITECTURE.md#L1697-L1699)
  - [ ] 23.2 Add parity without duplicated semantics — [Architecture L1701–L1703](ARCHITECTURE.md#L1701-L1703)
  - [ ] 23.3 Qualify extras dependency boundaries — [Architecture L1705–L1707](ARCHITECTURE.md#L1705-L1707)
  - [ ] 23.4 Define future integration contract — [Architecture L1709–L1711](ARCHITECTURE.md#L1709-L1711)
  - [ ] 23.5 Keep examples secret-safe — [Architecture L1713–L1715](ARCHITECTURE.md#L1713-L1715)
  - [ ] 23.6 Document supported conversion limitations — [Architecture L1717–L1719](ARCHITECTURE.md#L1717-L1719)
  - [ ] 23.7 Provide async YoungLion facade parity — [#138](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/138) — [Architecture L1721–L1739](ARCHITECTURE.md#L1721-L1739)

### 24. Performance bounded memory and adaptive resource strategy (P1)

- [ ] 24.0 Performance bounded memory and adaptive resource strategy — [Architecture L1741–L1745](ARCHITECTURE.md#L1741-L1745)
  - [ ] 24.1 Measure real workload envelope — [Architecture L1747–L1749](ARCHITECTURE.md#L1747-L1749)
  - [ ] 24.2 Separate network I/O from CPU/file work — [Architecture L1751–L1753](ARCHITECTURE.md#L1751-L1753)
  - [ ] 24.3 Lazy fetch and unload response resources — [Architecture L1755–L1757](ARCHITECTURE.md#L1755-L1757)
  - [ ] 24.4 Bound global scheduling — [Architecture L1759–L1761](ARCHITECTURE.md#L1759-L1761)
  - [ ] 24.5 Choose automatic strategy by measured workload — [Architecture L1763–L1765](ARCHITECTURE.md#L1763-L1765)
  - [ ] 24.6 Benchmark sync vs async and bulk — [Architecture L1767–L1769](ARCHITECTURE.md#L1767-L1769)
  - [ ] 24.7 Keep dependency footprint minimal — [Architecture L1771–L1773](ARCHITECTURE.md#L1771-L1773)

### 25. Security privacy and failure injection (P0)

- [ ] 25.0 Security privacy and failure injection — [Architecture L1775–L1779](ARCHITECTURE.md#L1775-L1779)
  - [ ] 25.1 Maintain trust model — [Architecture L1781–L1783](ARCHITECTURE.md#L1781-L1783)
  - [ ] 25.2 Redact sensitive data consistently — [Architecture L1785–L1787](ARCHITECTURE.md#L1785-L1787)
  - [ ] 25.3 Test malicious/malformed inputs defensively — [Architecture L1789–L1791](ARCHITECTURE.md#L1789-L1791)
  - [ ] 25.4 Fault-inject lifecycle failures — [Architecture L1793–L1795](ARCHITECTURE.md#L1793-L1795)
  - [ ] 25.5 Keep transport verification strict — [Architecture L1797–L1799](ARCHITECTURE.md#L1797-L1799)
  - [ ] 25.6 Review dependencies and AI provenance — [Architecture L1801–L1803](ARCHITECTURE.md#L1801-L1803)

### 26. Typing documentation compatibility and installed package (P0)

- [ ] 26.0 Typing documentation compatibility and installed package — [Architecture L1805–L1809](ARCHITECTURE.md#L1805-L1809)
  - [ ] 26.1 Maintain public type surface — [Architecture L1811–L1813](ARCHITECTURE.md#L1811-L1813)
  - [ ] 26.2 Validate minimum and maximum dependencies — [Architecture L1815–L1817](ARCHITECTURE.md#L1815-L1817)
  - [ ] 26.3 Check installed wheel outside checkout — [Architecture L1819–L1821](ARCHITECTURE.md#L1819-L1821)
  - [ ] 26.4 Verify documentation examples — [Architecture L1823–L1825](ARCHITECTURE.md#L1823-L1825)
  - [ ] 26.5 Maintain compatibility matrix — [Architecture L1827–L1829](ARCHITECTURE.md#L1827-L1829)
  - [ ] 26.6 Keep package metadata truthful — [Architecture L1831–L1833](ARCHITECTURE.md#L1831-L1833)
  - [ ] 26.7 Validate minimum and maximum supported HTTPX versions — [#139](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/139) — [Architecture L1835–L1853](ARCHITECTURE.md#L1835-L1853)
  - [ ] 26.8 Add installed-wheel public typing and import contract gate — [#140](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/140) — [Architecture L1855–L1873](ARCHITECTURE.md#L1855-L1873)

### 27. Server contract tests cross-platform CI and coverage (P0)

- [ ] 27.0 Server contract tests cross-platform CI and coverage — [Architecture L1875–L1879](ARCHITECTURE.md#L1875-L1879)
  - [ ] 27.1 Keep pinned main integration separate — [Architecture L1881–L1883](ARCHITECTURE.md#L1881-L1883)
  - [ ] 27.2 Expand real contract coverage — [Architecture L1885–L1887](ARCHITECTURE.md#L1885-L1887)
  - [ ] 27.3 Maintain Python 3.10–3.14 matrix — [Architecture L1889–L1891](ARCHITECTURE.md#L1889-L1891)
  - [ ] 27.4 Resolve current SDK workflow gap — [Architecture L1893–L1895](ARCHITECTURE.md#L1893-L1895)
  - [ ] 27.5 Qualify distro PEP 517 install — [Architecture L1897–L1899](ARCHITECTURE.md#L1897-L1899)
  - [ ] 27.6 Maintain critical branch coverage — [Architecture L1901–L1903](ARCHITECTURE.md#L1901-L1903)
  - [ ] 27.7 Verify branch ownership manifest and CodeQL — [Architecture L1905–L1907](ARCHITECTURE.md#L1905-L1907)
  - [x] 27.8 Record historical workflow outcomes — baseline evidence only — [Architecture L1909–L1913](ARCHITECTURE.md#L1909-L1913)

### 28. Reproducible package artifacts license and suite release (P0)

- [ ] 28.0 Reproducible package artifacts license and suite release — [Architecture L1915–L1919](ARCHITECTURE.md#L1915-L1919)
  - [ ] 28.1 Record existing release baseline — [Architecture L1921–L1923](ARCHITECTURE.md#L1921-L1923)
  - [ ] 28.2 Qualify reproducible distributions — [Architecture L1925–L1927](ARCHITECTURE.md#L1925-L1927)
  - [ ] 28.3 Validate artifact provenance — [Architecture L1929–L1931](ARCHITECTURE.md#L1929-L1931)
  - [ ] 28.4 Preserve actual license terms — [Architecture L1933–L1935](ARCHITECTURE.md#L1933-L1935)
  - [ ] 28.5 Review license metadata mismatch — [Architecture L1937–L1939](ARCHITECTURE.md#L1937-L1939)
  - [ ] 28.6 Keep publication manual and authorized — [Architecture L1941–L1943](ARCHITECTURE.md#L1941-L1943)
  - [ ] 28.7 Coordinate GitHub-first distribution — [Architecture L1945–L1947](ARCHITECTURE.md#L1945-L1947)
  - [x] 28.8 Record published component and license — baseline evidence only — [Architecture L1949–L1953](ARCHITECTURE.md#L1949-L1953)

### 29. Long-term SDK direction and governance (P2)

- [ ] 29.0 Long-term SDK direction and governance — [Architecture L1955–L1959](ARCHITECTURE.md#L1955-L1959)
  - [ ] 29.1 Maintain stable numbered requirements — [Architecture L1961–L1963](ARCHITECTURE.md#L1961-L1963)
  - [ ] 29.2 Define compatible future client generation — [Architecture L1965–L1967](ARCHITECTURE.md#L1965-L1967)
  - [ ] 29.3 Evaluate advanced streaming and transport adapters — [Architecture L1969–L1971](ARCHITECTURE.md#L1969-L1971)
  - [ ] 29.4 Evaluate enterprise features safely — [Architecture L1973–L1975](ARCHITECTURE.md#L1973-L1975)
  - [ ] 29.5 Expand optional DDM integration carefully — [Architecture L1977–L1979](ARCHITECTURE.md#L1977-L1979)
  - [ ] 29.6 Define v1 acceptance without release promise — [Architecture L1981–L1983](ARCHITECTURE.md#L1981-L1983)
  - [ ] 29.7 Record human and AI review — [Architecture L1985–L1987](ARCHITECTURE.md#L1985-L1987)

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
