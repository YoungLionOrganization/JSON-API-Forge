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
  - [ ] 7.9 Enforce an end-to-end retry deadline — [#91](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/91) — [Architecture L495–L513](ARCHITECTURE.md#L495-L513)
  - [ ] 7.10 Distinguish permanent transport failures from retryable ones — [#92](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/92) — [Architecture L515–L535](ARCHITECTURE.md#L515-L535)
  - [ ] 7.11 Require explicit mutation replay contract — [#93](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/93) — [Architecture L537–L555](ARCHITECTURE.md#L537-L555)
  - [x] 7.12 Record current retry policy defaults — baseline evidence only — [Architecture L557–L561](ARCHITECTURE.md#L557-L561)

### 8. Request observers diagnostics and typed headers (P1)

- [ ] 8.0 Request observers diagnostics and typed headers — [Architecture L563–L569](ARCHITECTURE.md#L563-L569)
  - [ ] 8.1 Preserve structured RequestAttempt — [Architecture L571–L573](ARCHITECTURE.md#L571-L573)
  - [ ] 8.2 Separate observer path template and actual resource — [Architecture L575–L577](ARCHITECTURE.md#L575-L577)
  - [ ] 8.3 Bound diagnostic serialization — [Architecture L579–L581](ARCHITECTURE.md#L579-L581)
  - [ ] 8.4 Define observer failure policy — [Architecture L583–L585](ARCHITECTURE.md#L583-L585)
  - [ ] 8.5 Expose response headers as typed metadata — [Architecture L587–L589](ARCHITECTURE.md#L587-L589)
  - [ ] 8.6 Qualify metrics and tracing integration — [Architecture L591–L593](ARCHITECTURE.md#L591-L593)
  - [ ] 8.7 Bound and redact structured diagnostics serialization — [#115](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/115) — [Architecture L595–L613](ARCHITECTURE.md#L595-L613)
  - [ ] 8.8 Separate route templates from observer resource identifiers — [#116](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/116) — [Architecture L615–L633](ARCHITECTURE.md#L615-L633)
  - [ ] 8.9 Add async-safe observer delivery — [#117](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/117) — [Architecture L635–L653](ARCHITECTURE.md#L635-L653)
  - [ ] 8.10 Expose typed rate-limit and pagination response headers — [#118](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/118) — [Architecture L655–L673](ARCHITECTURE.md#L655-L673)

### 9. CRUD named operations and API contract (P0)

- [ ] 9.0 CRUD named operations and API contract — [Architecture L675–L681](ARCHITECTURE.md#L675-L681)
  - [ ] 9.1 Qualify health and metadata — [Architecture L683–L685](ARCHITECTURE.md#L683-L685)
  - [ ] 9.2 Qualify list/get/create/update/delete — [Architecture L687–L689](ARCHITECTURE.md#L687-L689)
  - [ ] 9.3 Qualify named RPC operations — [Architecture L691–L693](ARCHITECTURE.md#L691-L693)
  - [ ] 9.4 Preserve partial update vs replace — [Architecture L695–L697](ARCHITECTURE.md#L695-L697)
  - [ ] 9.5 Handle conflicts and denied access — [Architecture L699–L701](ARCHITECTURE.md#L699-L701)
  - [ ] 9.6 Maintain contract fixture matrix — [Architecture L703–L705](ARCHITECTURE.md#L703-L705)

### 10. Offset cursor pagination and traversal (P0)

- [ ] 10.0 Offset cursor pagination and traversal — [Architecture L707–L713](ARCHITECTURE.md#L707-L713)
  - [ ] 10.1 Keep offset default and cursor explicit — [Architecture L715–L717](ARCHITECTURE.md#L715-L717)
  - [ ] 10.2 Preserve filters across pages — [Architecture L719–L721](ARCHITECTURE.md#L719-L721)
  - [ ] 10.3 Fetch lazily and bound one page — [Architecture L723–L725](ARCHITECTURE.md#L723-L725)
  - [ ] 10.4 Detect malformed or repeated continuation — [Architecture L727–L729](ARCHITECTURE.md#L727-L729)
  - [ ] 10.5 Define checkpoint semantics — [Architecture L731–L733](ARCHITECTURE.md#L731-L733)
  - [ ] 10.6 Qualify snapshot consistency only with server support — [Architecture L735–L737](ARCHITECTURE.md#L735-L737)
  - [ ] 10.7 Add configurable page-request ceiling and elapsed-time budget — [#120](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/120) — [Architecture L739–L757](ARCHITECTURE.md#L739-L757)
  - [ ] 10.8 Validate offset and continuation metadata against request — [#121](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/121) — [Architecture L759–L777](ARCHITECTURE.md#L759-L777)
  - [ ] 10.9 Make pagination resumable with explicit checkpoint state — [#122](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/122) — [Architecture L779–L797](ARCHITECTURE.md#L779-L797)
  - [ ] 10.10 Support snapshot-consistent pagination contracts — [#123](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/123) — [Architecture L799–L817](ARCHITECTURE.md#L799-L817)
  - [x] 10.11 Record existing traversal contract — baseline evidence only — [Architecture L819–L823](ARCHITECTURE.md#L819-L823)

### 11. Atomic batch and bulk outcome contracts (P0)

- [ ] 11.0 Atomic batch and bulk outcome contracts — [Architecture L825–L831](ARCHITECTURE.md#L825-L831)
  - [ ] 11.1 Preserve one server atomic batch — [Architecture L833–L835](ARCHITECTURE.md#L833-L835)
  - [ ] 11.2 Distinguish batch from cluster bulk — [Architecture L837–L839](ARCHITECTURE.md#L837-L839)
  - [ ] 11.3 Validate batch response and per-item outcomes — [Architecture L841–L843](ARCHITECTURE.md#L841-L843)
  - [ ] 11.4 Handle uncertain batch outcome — [Architecture L845–L847](ARCHITECTURE.md#L845-L847)
  - [ ] 11.5 Qualify body and count budgets — [Architecture L849–L851](ARCHITECTURE.md#L849-L851)
  - [ ] 11.6 Exercise real server batch fixture — [Architecture L853–L855](ARCHITECTURE.md#L853-L855)
  - [ ] 11.7 Add typed per-item batch outcome validation — [#124](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/124) — [Architecture L857–L875](ARCHITECTURE.md#L857-L875)
  - [x] 11.8 Record existing atomic batch contract — baseline evidence only — [Architecture L877–L881](ARCHITECTURE.md#L877-L881)

### 12. Enterprise endpoint and cluster lifecycle (P0)

- [ ] 12.0 Enterprise endpoint and cluster lifecycle — [Architecture L883–L889](ARCHITECTURE.md#L883-L889)
  - [ ] 12.1 Validate endpoint identity — [Architecture L891–L893](ARCHITECTURE.md#L891-L893)
  - [ ] 12.2 Separate client factory and ownership — [Architecture L895–L897](ARCHITECTURE.md#L895-L897)
  - [ ] 12.3 Construct cluster transactionally — [Architecture L899–L901](ARCHITECTURE.md#L899-L901)
  - [ ] 12.4 Qualify sync/async context manager — [Architecture L903–L905](ARCHITECTURE.md#L903-L905)
  - [ ] 12.5 Define endpoint health source — [Architecture L907–L909](ARCHITECTURE.md#L907-L909)
  - [ ] 12.6 Preserve independent endpoint credentials — [Architecture L911–L913](ARCHITECTURE.md#L911-L913)
  - [ ] 12.7 Implement cluster endpoint construction rollback — [#97](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/97) — [Architecture L915–L933](ARCHITECTURE.md#L915-L933)
  - [ ] 12.8 Support per-endpoint transport configuration — [#102](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/102) — [Architecture L935–L953](ARCHITECTURE.md#L935-L953)

### 13. Weighted routing and circuit breaker state (P0)

- [ ] 13.0 Weighted routing and circuit breaker state — [Architecture L955–L961](ARCHITECTURE.md#L955-L961)
  - [ ] 13.1 Define routing strategies — [Architecture L963–L965](ARCHITECTURE.md#L963-L965)
  - [ ] 13.2 Preserve endpoint affinity — [Architecture L967–L969](ARCHITECTURE.md#L967-L969)
  - [ ] 13.3 Define breaker state machine — [Architecture L971–L973](ARCHITECTURE.md#L971-L973)
  - [ ] 13.4 Classify breaker outcomes — [Architecture L975–L977](ARCHITECTURE.md#L975-L977)
  - [ ] 13.5 Qualify concurrency safety — [Architecture L979–L981](ARCHITECTURE.md#L979-L981)
  - [ ] 13.6 Expose read-only observability — [Architecture L983–L985](ARCHITECTURE.md#L983-L985)
  - [ ] 13.7 Implement half-open circuit-breaker admission — [#95](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/95) — [Architecture L987–L1005](ARCHITECTURE.md#L987-L1005)
  - [ ] 13.8 Correct weighted rendezvous distribution — [#96](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/96) — [Architecture L1007–L1025](ARCHITECTURE.md#L1007-L1025)
  - [ ] 13.9 Add circuit-breaker state observability — [#99](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/99) — [Architecture L1027–L1045](ARCHITECTURE.md#L1027-L1045)

### 14. Cluster failover consistency and total budgets (P0)

- [ ] 14.0 Cluster failover consistency and total budgets — [Architecture L1047–L1053](ARCHITECTURE.md#L1047-L1053)
  - [x] 14.1 Restrict mutation failover by default — [Architecture L1055–L1059](ARCHITECTURE.md#L1055-L1059)
  - [ ] 14.2 Share total request budget — [Architecture L1061–L1063](ARCHITECTURE.md#L1061-L1063)
  - [ ] 14.3 Define safe failover error classes — [Architecture L1065–L1067](ARCHITECTURE.md#L1065-L1067)
  - [ ] 14.4 Preserve request and routing identity — [Architecture L1069–L1071](ARCHITECTURE.md#L1069-L1071)
  - [ ] 14.5 Handle all endpoints unavailable — [Architecture L1073–L1075](ARCHITECTURE.md#L1073-L1075)
  - [ ] 14.6 Qualify independent store failure — [Architecture L1077–L1079](ARCHITECTURE.md#L1077-L1079)
  - [ ] 14.7 Protect cluster failover across independent idempotency stores — [#94](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/94) — [Architecture L1081–L1099](ARCHITECTURE.md#L1081-L1099)
  - [ ] 14.8 Add cluster-wide request deadline and failover attempt budget — [#98](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/98) — [Architecture L1101–L1119](ARCHITECTURE.md#L1101-L1119)
  - [ ] 14.9 Expose structured cluster failure diagnostics — [#104](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/104) — [Architecture L1121–L1139](ARCHITECTURE.md#L1121-L1139)

### 15. Bulk scheduling cancellation and recovery (P0)

- [ ] 15.0 Bulk scheduling cancellation and recovery — [Architecture L1141–L1147](ARCHITECTURE.md#L1141-L1147)
  - [x] 15.1 Bound input and in-flight work — [Architecture L1149–L1155](ARCHITECTURE.md#L1149-L1155)
  - [ ] 15.2 Preserve ordered outcomes — [Architecture L1157–L1159](ARCHITECTURE.md#L1157-L1159)
  - [x] 15.3 Cancel and join owned async siblings — [Architecture L1161–L1165](ARCHITECTURE.md#L1161-L1165)
  - [ ] 15.4 Define sync cancellation limits — [Architecture L1167–L1169](ARCHITECTURE.md#L1167-L1169)
  - [ ] 15.5 Provide explicit failed-item resume — [Architecture L1171–L1173](ARCHITECTURE.md#L1171-L1173)
  - [ ] 15.6 Bound health probe concurrency — [Architecture L1175–L1177](ARCHITECTURE.md#L1175-L1177)
  - [ ] 15.7 Bound bulk scheduling queue memory — [#100](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/100) — [Architecture L1179–L1197](ARCHITECTURE.md#L1179-L1197)
  - [ ] 15.8 Define bulk partial-success recovery API — [#101](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/101) — [Architecture L1199–L1217](ARCHITECTURE.md#L1199-L1217)
  - [ ] 15.9 Prevent sequential health check head-of-line blocking — [#103](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/103) — [Architecture L1219–L1237](ARCHITECTURE.md#L1219-L1237)

### 16. Control plane transport and credentials (P0)

- [ ] 16.0 Control plane transport and credentials — [Architecture L1239–L1245](ARCHITECTURE.md#L1239-L1245)
  - [ ] 16.1 Preserve separate management namespace — [Architecture L1247–L1249](ARCHITECTURE.md#L1247-L1249)
  - [ ] 16.2 Validate exact token types — [Architecture L1251–L1253](ARCHITECTURE.md#L1251-L1253)
  - [ ] 16.3 Adopt auth response transactionally — [Architecture L1255–L1257](ARCHITECTURE.md#L1255-L1257)
  - [ ] 16.4 Guard session generations — [Architecture L1259–L1261](ARCHITECTURE.md#L1259-L1261)
  - [ ] 16.5 Handle expiry and reauthentication — [Architecture L1263–L1265](ARCHITECTURE.md#L1263-L1265)
  - [ ] 16.6 Qualify founder and worker flows — [Architecture L1267–L1269](ARCHITECTURE.md#L1267-L1269)
  - [ ] 16.7 Validate authentication response before replacing an existing session — [#130](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/130) — [Architecture L1271–L1289](ARCHITECTURE.md#L1271-L1289)
  - [ ] 16.8 Provide explicit expired-session handling — [#131](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/131) — [Architecture L1291–L1309](ARCHITECTURE.md#L1291-L1309)
  - [ ] 16.9 Add sync control-plane thread-safety contract — [#132](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/132) — [Architecture L1311–L1329](ARCHITECTURE.md#L1311-L1329)
  - [x] 16.10 Record control-plane token formats — baseline evidence only — [Architecture L1331–L1335](ARCHITECTURE.md#L1331-L1335)

### 17. Control-plane projects documents and capability preflight (P0)

- [ ] 17.0 Control-plane projects documents and capability preflight — [Architecture L1337–L1343](ARCHITECTURE.md#L1337-L1343)
  - [ ] 17.1 Qualify profile and capability reads — [Architecture L1345–L1347](ARCHITECTURE.md#L1345-L1347)
  - [ ] 17.2 Qualify project and document listing — [Architecture L1349–L1351](ARCHITECTURE.md#L1349-L1351)
  - [ ] 17.3 Preserve optimistic save contract — [Architecture L1353–L1355](ARCHITECTURE.md#L1353-L1355)
  - [ ] 17.4 Validate project command semantics — [Architecture L1357–L1359](ARCHITECTURE.md#L1357-L1359)
  - [ ] 17.5 Handle disabled features — [Architecture L1361–L1363](ARCHITECTURE.md#L1361-L1363)
  - [ ] 17.6 Test real server compatibility — [Architecture L1365–L1367](ARCHITECTURE.md#L1365-L1367)
  - [ ] 17.7 Expose conditional document save conflicts as typed errors — [#129](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/129) — [Architecture L1369–L1387](ARCHITECTURE.md#L1369-L1387)
  - [ ] 17.8 Add capability-aware control-plane operation preflight — [#134](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/134) — [Architecture L1389–L1407](ARCHITECTURE.md#L1389-L1407)

### 18. Control-plane identity roles membership and audit (P0)

- [ ] 18.0 Control-plane identity roles membership and audit — [Architecture L1409–L1415](ARCHITECTURE.md#L1409-L1415)
  - [ ] 18.1 Qualify profile updates — [Architecture L1417–L1419](ARCHITECTURE.md#L1417-L1419)
  - [ ] 18.2 Qualify roles and membership APIs — [Architecture L1421–L1423](ARCHITECTURE.md#L1421-L1423)
  - [ ] 18.3 Qualify invitation creation — [Architecture L1425–L1427](ARCHITECTURE.md#L1425-L1427)
  - [ ] 18.4 Qualify disabled member and revocation — [Architecture L1429–L1431](ARCHITECTURE.md#L1429-L1431)
  - [ ] 18.5 Qualify audit retrieval — [Architecture L1433–L1435](ARCHITECTURE.md#L1433-L1435)
  - [ ] 18.6 Maintain sync/async control-plane parity — [Architecture L1437–L1439](ARCHITECTURE.md#L1437-L1439)

### 19. Collaboration database browse and call integration (P1)

- [ ] 19.0 Collaboration database browse and call integration — [Architecture L1441–L1447](ARCHITECTURE.md#L1441-L1447)
  - [ ] 19.1 Qualify areas and messages — [Architecture L1449–L1451](ARCHITECTURE.md#L1449-L1451)
  - [ ] 19.2 Qualify notes and attachments listing — [Architecture L1453–L1455](ARCHITECTURE.md#L1453-L1455)
  - [ ] 19.3 Qualify read-only database browser — [Architecture L1457–L1459](ARCHITECTURE.md#L1457-L1459)
  - [ ] 19.4 Qualify call start/ticket — [Architecture L1461–L1463](ARCHITECTURE.md#L1461-L1463)
  - [ ] 19.5 Construct same-origin call URL — [Architecture L1465–L1467](ARCHITECTURE.md#L1465-L1467)
  - [ ] 19.6 Document signaling and client limits — [Architecture L1469–L1471](ARCHITECTURE.md#L1469-L1471)
  - [ ] 19.7 Provide message history traversal in control-plane SDK — [#133](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/133) — [Architecture L1473–L1491](ARCHITECTURE.md#L1473-L1491)

### 20. Attachment upload and source identity (P0)

- [ ] 20.0 Attachment upload and source identity — [Architecture L1493–L1499](ARCHITECTURE.md#L1493-L1499)
  - [ ] 20.1 Open only regular source files — [Architecture L1501–L1503](ARCHITECTURE.md#L1501-L1503)
  - [ ] 20.2 Bound attachment size — [Architecture L1505–L1507](ARCHITECTURE.md#L1505-L1507)
  - [ ] 20.3 Preserve immutable upload snapshot — [Architecture L1509–L1511](ARCHITECTURE.md#L1509-L1511)
  - [ ] 20.4 Offload blocking file I/O in async path — [Architecture L1513–L1515](ARCHITECTURE.md#L1513-L1515)
  - [ ] 20.5 Qualify failure and uncertain commit — [Architecture L1517–L1519](ARCHITECTURE.md#L1517-L1519)
  - [ ] 20.6 Test cross-platform source boundaries — [Architecture L1521–L1523](ARCHITECTURE.md#L1521-L1523)

### 21. Attachment downloads durability and destination policy (P0)

- [ ] 21.0 Attachment downloads durability and destination policy — [Architecture L1525–L1531](ARCHITECTURE.md#L1525-L1531)
  - [ ] 21.1 Stream to private temporary file — [Architecture L1533–L1535](ARCHITECTURE.md#L1533-L1535)
  - [ ] 21.2 Confine destination identity — [Architecture L1537–L1539](ARCHITECTURE.md#L1537-L1539)
  - [ ] 21.3 Make overwrite explicit — [Architecture L1541–L1543](ARCHITECTURE.md#L1541-L1543)
  - [ ] 21.4 Distinguish atomic visibility from durability — [Architecture L1545–L1547](ARCHITECTURE.md#L1545-L1547)
  - [ ] 21.5 Verify server integrity metadata — [Architecture L1549–L1551](ARCHITECTURE.md#L1549-L1551)
  - [ ] 21.6 Qualify async cancellation and cleanup — [Architecture L1553–L1555](ARCHITECTURE.md#L1553-L1555)
  - [ ] 21.7 Support memory-bounded streaming downloads — [#119](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/119) — [Architecture L1557–L1575](ARCHITECTURE.md#L1557-L1575)
  - [ ] 21.8 Make attachment overwrite policy explicit — [#125](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/125) — [Architecture L1577–L1595](ARCHITECTURE.md#L1577-L1595)
  - [ ] 21.9 Distinguish post-commit attachment durability failures — [#126](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/126) — [Architecture L1597–L1615](ARCHITECTURE.md#L1597-L1615)
  - [ ] 21.10 Support attachment destination identity confinement — [#127](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/127) — [Architecture L1617–L1635](ARCHITECTURE.md#L1617-L1635)
  - [ ] 21.11 Add attachment integrity contract for downloads — [#128](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/128) — [Architecture L1637–L1655](ARCHITECTURE.md#L1637-L1655)

### 22. DDM adapter type fidelity and conversion budgets (P1)

- [ ] 22.0 DDM adapter type fidelity and conversion budgets — [Architecture L1657–L1663](ARCHITECTURE.md#L1657-L1663)
  - [ ] 22.1 Keep DDM optional — [Architecture L1665–L1667](ARCHITECTURE.md#L1665-L1667)
  - [ ] 22.2 Define conversion domain — [Architecture L1669–L1671](ARCHITECTURE.md#L1669-L1671)
  - [ ] 22.3 Preserve JSON mapping keys — [Architecture L1673–L1675](ARCHITECTURE.md#L1673-L1675)
  - [ ] 22.4 Bound recursive conversion — [Architecture L1677–L1679](ARCHITECTURE.md#L1677-L1679)
  - [ ] 22.5 Preserve response root fidelity — [Architecture L1681–L1683](ARCHITECTURE.md#L1681-L1683)
  - [ ] 22.6 Align with DDM core evolution — [Architecture L1685–L1687](ARCHITECTURE.md#L1685-L1687)
  - [ ] 22.7 Qualify sync/async facades — [Architecture L1689–L1691](ARCHITECTURE.md#L1689-L1691)
  - [ ] 22.8 Bound recursive DDM conversion and detect cycles — [#135](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/135) — [Architecture L1693–L1711](ARCHITECTURE.md#L1693-L1711)
  - [ ] 22.9 Prevent DDM mapping key coercion collisions — [#136](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/136) — [Architecture L1713–L1731](ARCHITECTURE.md#L1713-L1731)
  - [ ] 22.10 Preserve DDM response root-type fidelity — [#137](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/137) — [Architecture L1733–L1751](ARCHITECTURE.md#L1733-L1751)
  - [x] 22.11 Record optional DDM extra — baseline evidence only — [Architecture L1753–L1757](ARCHITECTURE.md#L1753-L1757)

### 23. YoungLion integration and optional ecosystem (P1)

- [ ] 23.0 YoungLion integration and optional ecosystem — [Architecture L1759–L1765](ARCHITECTURE.md#L1759-L1765)
  - [ ] 23.1 Preserve YoungLion facade contract — [Architecture L1767–L1769](ARCHITECTURE.md#L1767-L1769)
  - [ ] 23.2 Add parity without duplicated semantics — [Architecture L1771–L1773](ARCHITECTURE.md#L1771-L1773)
  - [ ] 23.3 Qualify extras dependency boundaries — [Architecture L1775–L1777](ARCHITECTURE.md#L1775-L1777)
  - [ ] 23.4 Define future integration contract — [Architecture L1779–L1781](ARCHITECTURE.md#L1779-L1781)
  - [ ] 23.5 Keep examples secret-safe — [Architecture L1783–L1785](ARCHITECTURE.md#L1783-L1785)
  - [ ] 23.6 Document supported conversion limitations — [Architecture L1787–L1789](ARCHITECTURE.md#L1787-L1789)
  - [ ] 23.7 Provide async YoungLion facade parity — [#138](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/138) — [Architecture L1791–L1809](ARCHITECTURE.md#L1791-L1809)

### 24. Performance bounded memory and adaptive resource strategy (P1)

- [ ] 24.0 Performance bounded memory and adaptive resource strategy — [Architecture L1811–L1817](ARCHITECTURE.md#L1811-L1817)
  - [ ] 24.1 Measure real workload envelope — [Architecture L1819–L1821](ARCHITECTURE.md#L1819-L1821)
  - [ ] 24.2 Separate network I/O from CPU/file work — [Architecture L1823–L1825](ARCHITECTURE.md#L1823-L1825)
  - [ ] 24.3 Lazy fetch and unload response resources — [Architecture L1827–L1829](ARCHITECTURE.md#L1827-L1829)
  - [ ] 24.4 Bound global scheduling — [Architecture L1831–L1833](ARCHITECTURE.md#L1831-L1833)
  - [ ] 24.5 Choose automatic strategy by measured workload — [Architecture L1835–L1837](ARCHITECTURE.md#L1835-L1837)
  - [ ] 24.6 Benchmark sync vs async and bulk — [Architecture L1839–L1841](ARCHITECTURE.md#L1839-L1841)
  - [ ] 24.7 Keep dependency footprint minimal — [Architecture L1843–L1845](ARCHITECTURE.md#L1843-L1845)

### 25. Security privacy and failure injection (P0)

- [ ] 25.0 Security privacy and failure injection — [Architecture L1847–L1853](ARCHITECTURE.md#L1847-L1853)
  - [ ] 25.1 Maintain trust model — [Architecture L1855–L1857](ARCHITECTURE.md#L1855-L1857)
  - [ ] 25.2 Redact sensitive data consistently — [Architecture L1859–L1861](ARCHITECTURE.md#L1859-L1861)
  - [ ] 25.3 Test malicious/malformed inputs defensively — [Architecture L1863–L1865](ARCHITECTURE.md#L1863-L1865)
  - [ ] 25.4 Fault-inject lifecycle failures — [Architecture L1867–L1869](ARCHITECTURE.md#L1867-L1869)
  - [ ] 25.5 Keep transport verification strict — [Architecture L1871–L1873](ARCHITECTURE.md#L1871-L1873)
  - [ ] 25.6 Review dependencies and AI provenance — [Architecture L1875–L1877](ARCHITECTURE.md#L1875-L1877)

### 26. Typing documentation compatibility and installed package (P0)

- [ ] 26.0 Typing documentation compatibility and installed package — [Architecture L1879–L1885](ARCHITECTURE.md#L1879-L1885)
  - [ ] 26.1 Maintain public type surface — [Architecture L1887–L1889](ARCHITECTURE.md#L1887-L1889)
  - [ ] 26.2 Validate minimum and maximum dependencies — [Architecture L1891–L1893](ARCHITECTURE.md#L1891-L1893)
  - [ ] 26.3 Check installed wheel outside checkout — [Architecture L1895–L1897](ARCHITECTURE.md#L1895-L1897)
  - [ ] 26.4 Verify documentation examples — [Architecture L1899–L1901](ARCHITECTURE.md#L1899-L1901)
  - [ ] 26.5 Maintain compatibility matrix — [Architecture L1903–L1905](ARCHITECTURE.md#L1903-L1905)
  - [ ] 26.6 Keep package metadata truthful — [Architecture L1907–L1909](ARCHITECTURE.md#L1907-L1909)
  - [ ] 26.7 Validate minimum and maximum supported HTTPX versions — [#139](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/139) — [Architecture L1911–L1929](ARCHITECTURE.md#L1911-L1929)
  - [ ] 26.8 Add installed-wheel public typing and import contract gate — [#140](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/140) — [Architecture L1931–L1949](ARCHITECTURE.md#L1931-L1949)

### 27. Server contract tests cross-platform CI and coverage (P0)

- [ ] 27.0 Server contract tests cross-platform CI and coverage — [Architecture L1951–L1957](ARCHITECTURE.md#L1951-L1957)
  - [ ] 27.1 Keep pinned main integration separate — [Architecture L1959–L1961](ARCHITECTURE.md#L1959-L1961)
  - [ ] 27.2 Expand real contract coverage — [Architecture L1963–L1965](ARCHITECTURE.md#L1963-L1965)
  - [ ] 27.3 Maintain Python 3.10–3.14 matrix — [Architecture L1967–L1969](ARCHITECTURE.md#L1967-L1969)
  - [ ] 27.4 Resolve current SDK workflow gap — [Architecture L1971–L1973](ARCHITECTURE.md#L1971-L1973)
  - [ ] 27.5 Qualify distro PEP 517 install — [Architecture L1975–L1977](ARCHITECTURE.md#L1975-L1977)
  - [ ] 27.6 Maintain critical branch coverage — [Architecture L1979–L1981](ARCHITECTURE.md#L1979-L1981)
  - [ ] 27.7 Verify branch ownership manifest and CodeQL — [Architecture L1983–L1985](ARCHITECTURE.md#L1983-L1985)
  - [x] 27.8 Record historical workflow outcomes — baseline evidence only — [Architecture L1987–L1991](ARCHITECTURE.md#L1987-L1991)

### 28. Reproducible package artifacts license and suite release (P0)

- [ ] 28.0 Reproducible package artifacts license and suite release — [Architecture L1993–L1999](ARCHITECTURE.md#L1993-L1999)
  - [ ] 28.1 Record existing release baseline — [Architecture L2001–L2003](ARCHITECTURE.md#L2001-L2003)
  - [ ] 28.2 Qualify reproducible distributions — [Architecture L2005–L2007](ARCHITECTURE.md#L2005-L2007)
  - [ ] 28.3 Validate artifact provenance — [Architecture L2009–L2011](ARCHITECTURE.md#L2009-L2011)
  - [ ] 28.4 Preserve actual license terms — [Architecture L2013–L2015](ARCHITECTURE.md#L2013-L2015)
  - [ ] 28.5 Review license metadata mismatch — [Architecture L2017–L2019](ARCHITECTURE.md#L2017-L2019)
  - [ ] 28.6 Keep publication manual and authorized — [Architecture L2021–L2023](ARCHITECTURE.md#L2021-L2023)
  - [ ] 28.7 Coordinate GitHub-first distribution — [Architecture L2025–L2027](ARCHITECTURE.md#L2025-L2027)
  - [x] 28.8 Record published component and license — baseline evidence only — [Architecture L2029–L2033](ARCHITECTURE.md#L2029-L2033)

### 29. Long-term SDK direction and governance (P2)

- [ ] 29.0 Long-term SDK direction and governance — [Architecture L2035–L2041](ARCHITECTURE.md#L2035-L2041)
  - [ ] 29.1 Maintain stable numbered requirements — [Architecture L2043–L2045](ARCHITECTURE.md#L2043-L2045)
  - [ ] 29.2 Define compatible future client generation — [Architecture L2047–L2049](ARCHITECTURE.md#L2047-L2049)
  - [ ] 29.3 Evaluate advanced streaming and transport adapters — [Architecture L2051–L2053](ARCHITECTURE.md#L2051-L2053)
  - [ ] 29.4 Evaluate enterprise features safely — [Architecture L2055–L2057](ARCHITECTURE.md#L2055-L2057)
  - [ ] 29.5 Expand optional DDM integration carefully — [Architecture L2059–L2061](ARCHITECTURE.md#L2059-L2061)
  - [ ] 29.6 Define v1 acceptance without release promise — [Architecture L2063–L2065](ARCHITECTURE.md#L2063-L2065)
  - [ ] 29.7 Record human and AI review — [Architecture L2067–L2069](ARCHITECTURE.md#L2067-L2069)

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
