# JSON API Forge — Server / main delivery roadmap

Baseline `48d4d3307e4a3fce4e0678657f830c45d16b24ac`; 42 open Main issues mapped. [Architecture](ARCHITECTURE.md) · [Agent instructions](AGENTS.md) · [Branch ownership](BRANCHES.md). No release or issue closure implied.

## Execution rules

- Read [the shared architecture preamble](ARCHITECTURE.md#L1-L40) once, then smallest relevant leaf, parent, prerequisites and source/tests at same SHA. Parent ranges cover only parent text.
- Stable hierarchical IDs; add children, never renumber. `[x]` only narrow explicitly named source/historical fact; `[ ]` unverified/pending/planned, not necessarily absent. Record exact evidence and reopen contradicted claims; parent complete only when every child checked.
- Run `python scripts/sync_roadmap_refs.py`, `python scripts/sync_roadmap_refs.py --check`, `python scripts/check_manifest.py --write`, `python scripts/check_manifest.py`; commit coupled files atomically. No blind reimplementation or ticket closure.
- P0 safety and current CI failure first; synthetic, real dependency, platform, release and production evidence separate. No unauthorized deployment or release.

## Delivery gates

| Gate | Brief groups | Exit criteria |
| --- | --- | --- |
| Runtime and safety | 1–4, 10–15, 20–21, 29 | Valid config, isolated startup/generation, auth, bounded input/overload and current audit failure understood |
| Business data | 5–9 | Real SQL/Mongo compatibility, schema/ownership, idempotency and batch correctness |
| Services and control plane | 16–19, 22–24 | Bounded egress/realtime/media/hooks, secure collaboration/observability |
| Client and operations | 25–28, 30 | CLI/TS/Editor/SDK wire compatibility, real dependency/platform test and measurable performance |
| Release and future | 31–32 | Exact candidate provenance and owner-approved future scope |

Dependencies: 1→2→4; 5/6/11→7/9; 3 before mutation replay; 10/11/14/15 before 20/21; 20/21 before 22/23; 12/16/17 before 24; 26 before client release; 29/30 before 31; 32 throughout.

## Verification plan

### 1. Configuration and route resolution (P0)

- [ ] 1.0 Configuration and route resolution — [Architecture L41–L47](ARCHITECTURE.md#L41-L47)
  - [ ] 1.1 Resolve overlapping prefixes — [Architecture L49–L51](ARCHITECTURE.md#L49-L51)
  - [ ] 1.2 Reject invalid config before route availability — [Architecture L53–L55](ARCHITECTURE.md#L53-L55)
  - [ ] 1.3 Define manifest and fragment ownership — [Architecture L57–L59](ARCHITECTURE.md#L57-L59)
  - [ ] 1.4 Validate merge rules and conflict semantics — [Architecture L61–L63](ARCHITECTURE.md#L61-L63)
  - [ ] 1.5 Bound configuration ingestion — [Architecture L65–L69](ARCHITECTURE.md#L65-L69)
  - [ ] 1.6 Validate names and route collisions — [Architecture L71–L73](ARCHITECTURE.md#L71-L73)
  - [ ] 1.7 Keep JSON declarative — [Architecture L75–L77](ARCHITECTURE.md#L75-L77)
  - [ ] 1.8 Maintain generated schemas — [Architecture L79–L81](ARCHITECTURE.md#L79-L81)
  - [ ] 1.9 Version and migrate configuration — [Architecture L83–L85](ARCHITECTURE.md#L83-L85)
  - [ ] 1.10 Provide configuration provenance for merged values — [#72](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/72) — [Architecture L87–L105](ARCHITECTURE.md#L87-L105)
  - [x] 1.11 Document current config limits — baseline evidence only — [Architecture L107–L111](ARCHITECTURE.md#L107-L111)

### 2. Runtime ownership and startup rollback (P0)

- [ ] 2.0 Runtime ownership and startup rollback — [Architecture L113–L119](ARCHITECTURE.md#L113-L119)
  - [ ] 2.1 Account for each allocated service — [Architecture L121–L123](ARCHITECTURE.md#L121-L123)
  - [ ] 2.2 Rollback second-service failure — [Architecture L125–L127](ARCHITECTURE.md#L125-L127)
  - [ ] 2.3 Separate process and project resources — [Architecture L129–L131](ARCHITECTURE.md#L129-L131)
  - [ ] 2.4 Guard startup cancellation — [Architecture L133–L135](ARCHITECTURE.md#L133-L135)
  - [ ] 2.5 Define capability readiness — [Architecture L137–L139](ARCHITECTURE.md#L137-L139)
  - [ ] 2.6 Bound shutdown and disposal — [Architecture L141–L143](ARCHITECTURE.md#L141-L143)
  - [ ] 2.7 Qualify WSGI/ASGI behavior — [Architecture L145–L147](ARCHITECTURE.md#L145-L147)
  - [ ] 2.8 Isolate project startup failure from cancellation cleanup — [#67](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/67) — [Architecture L149–L167](ARCHITECTURE.md#L149-L167)
  - [x] 2.9 Document service ownership — baseline evidence only — [Architecture L169–L173](ARCHITECTURE.md#L169-L173)

### 3. Write consistency and idempotency (P0)

- [ ] 3.0 Write consistency and idempotency — [Architecture L175–L181](ARCHITECTURE.md#L175-L181)
  - [ ] 3.1 Repeat protected operation once — [Architecture L183–L185](ARCHITECTURE.md#L183-L185)
  - [ ] 3.2 Rollback before commit — [Architecture L187–L189](ARCHITECTURE.md#L187-L189)
  - [ ] 3.3 Keep ledger in business transaction — [Architecture L191–L193](ARCHITECTURE.md#L191-L193)
  - [ ] 3.4 Reject mismatched key reuse — [Architecture L195–L197](ARCHITECTURE.md#L195-L197)
  - [ ] 3.5 Document replay eligibility per operation — [Architecture L199–L201](ARCHITECTURE.md#L199-L201)
  - [ ] 3.6 Define batch atomicity — [Architecture L203–L205](ARCHITECTURE.md#L203-L205)
  - [ ] 3.7 Define uncertainty after lost response — [Architecture L207–L209](ARCHITECTURE.md#L207-L209)
  - [ ] 3.8 Design durable outbox recipes — [Architecture L211–L213](ARCHITECTURE.md#L211-L213)
  - [x] 3.9 Document same-transaction ledger — baseline evidence only — [Architecture L215–L219](ARCHITECTURE.md#L215-L219)

### 4. Application generations and live reload (P0)

- [ ] 4.0 Application generations and live reload — [Architecture L221–L227](ARCHITECTURE.md#L221-L227)
  - [ ] 4.1 Document current live app boundary — [Architecture L229–L231](ARCHITECTURE.md#L229-L231)
  - [ ] 4.2 Build candidate before atomic switch — [Architecture L233–L235](ARCHITECTURE.md#L233-L235)
  - [ ] 4.3 Track requests by generation — [Architecture L237–L239](ARCHITECTURE.md#L237-L239)
  - [ ] 4.4 Separate reload triggers — [Architecture L241–L243](ARCHITECTURE.md#L241-L243)
  - [ ] 4.5 Qualify add disable remove and rollback — [Architecture L245–L247](ARCHITECTURE.md#L245-L247)
  - [ ] 4.6 Keep reload resource use bounded — [Architecture L249–L251](ARCHITECTURE.md#L249-L251)
  - [ ] 4.7 Reload transient failures need bounded retry — [#39](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/39) — [Architecture L253–L271](ARCHITECTURE.md#L253-L271)
  - [ ] 4.8 Bound retired-generation drain time — [#40](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/40) — [Architecture L273–L291](ARCHITECTURE.md#L273-L291)
  - [ ] 4.9 Recover from retired-generation disposal errors — [#41](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/41) — [Architecture L293–L311](ARCHITECTURE.md#L293-L311)
  - [ ] 4.10 Coordinate configuration generations across workers — [#42](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/42) — [Architecture L313–L331](ARCHITECTURE.md#L313-L331)

### 5. SQL engine registry and pool lifecycle (P0)

- [ ] 5.0 SQL engine registry and pool lifecycle — [Architecture L333–L339](ARCHITECTURE.md#L333-L339)
  - [ ] 5.1 Validate database alias ownership — [Architecture L341–L343](ARCHITECTURE.md#L341-L343)
  - [ ] 5.2 Preserve transactional registry startup — [Architecture L345–L347](ARCHITECTURE.md#L345-L347)
  - [ ] 5.3 Qualify SQLite PostgreSQL and MySQL — [Architecture L349–L351](ARCHITECTURE.md#L349-L351)
  - [ ] 5.4 Bound pool and operation lifetime — [Architecture L353–L355](ARCHITECTURE.md#L353-L355)
  - [ ] 5.5 Keep credentials secret — [Architecture L357–L359](ARCHITECTURE.md#L357-L359)
  - [ ] 5.6 Validate identifiers and parameter binding — [Architecture L361–L363](ARCHITECTURE.md#L361-L363)
  - [ ] 5.7 Validate reflected primary key and cursor semantics — [#44](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/44) — [Architecture L365–L383](ARCHITECTURE.md#L365-L383)
  - [ ] 5.8 Reject conflicting declarations for shared SQL tables — [#45](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/45) — [Architecture L385–L403](ARCHITECTURE.md#L385-L403)
  - [ ] 5.9 Provide database pool saturation telemetry — [#85](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/85) — [Architecture L405–L423](ARCHITECTURE.md#L405-L423)

### 6. Schema lifecycle and migrations (P0)

- [ ] 6.0 Schema lifecycle and migrations — [Architecture L425–L431](ARCHITECTURE.md#L425-L431)
  - [ ] 6.1 Separate create validate and migration authority — [Architecture L433–L435](ARCHITECTURE.md#L433-L435)
  - [ ] 6.2 Reflect actual schema — [Architecture L437–L439](ARCHITECTURE.md#L437-L439)
  - [ ] 6.3 Plan migration before execution — [Architecture L441–L443](ARCHITECTURE.md#L441-L443)
  - [ ] 6.4 Verify internal metadata migrations — [Architecture L445–L447](ARCHITECTURE.md#L445-L447)
  - [ ] 6.5 Handle shared database schema drift — [Architecture L449–L451](ARCHITECTURE.md#L449-L451)
  - [ ] 6.6 Qualify deploy and rollback — [Architecture L453–L455](ARCHITECTURE.md#L453-L455)
  - [ ] 6.7 Plan and verify database schema drift — [#46](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/46) — [Architecture L457–L475](ARCHITECTURE.md#L457-L475)

### 7. CRUD resource and query semantics (P0)

- [ ] 7.0 CRUD resource and query semantics — [Architecture L477–L483](ARCHITECTURE.md#L477-L483)
  - [ ] 7.1 Bind resources to declared tables — [Architecture L485–L487](ARCHITECTURE.md#L485-L487)
  - [ ] 7.2 Validate create and patch payloads — [Architecture L489–L491](ARCHITECTURE.md#L489-L491)
  - [ ] 7.3 Enforce row ownership and tenant policy — [Architecture L493–L495](ARCHITECTURE.md#L493-L495)
  - [ ] 7.4 Define deterministic filter and sort — [Architecture L497–L499](ARCHITECTURE.md#L497-L499)
  - [ ] 7.5 Define offset and cursor pagination — [Architecture L501–L503](ARCHITECTURE.md#L501-L503)
  - [ ] 7.6 Qualify missing/conflict outcomes — [Architecture L505–L507](ARCHITECTURE.md#L505-L507)
  - [ ] 7.7 Verify bulk and read consistency — [Architecture L509–L511](ARCHITECTURE.md#L509-L511)

### 8. MongoDB resource contract (P0)

- [ ] 8.0 MongoDB resource contract — [Architecture L513–L519](ARCHITECTURE.md#L513-L519)
  - [ ] 8.1 Define configured collection scope — [Architecture L521–L523](ARCHITECTURE.md#L521-L523)
  - [ ] 8.2 Preserve BSON and JSON contract — [Architecture L525–L527](ARCHITECTURE.md#L525-L527)
  - [ ] 8.3 Validate Mongo CRUD authorization — [Architecture L529–L531](ARCHITECTURE.md#L529-L531)
  - [ ] 8.4 Verify Mongo lifecycle and cancellation — [Architecture L533–L535](ARCHITECTURE.md#L533-L535)
  - [ ] 8.5 Document transaction and consistency limits — [Architecture L537–L539](ARCHITECTURE.md#L537-L539)
  - [ ] 8.6 Validate Mongo resource indexes before serving traffic — [#54](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/54) — [Architecture L541–L559](ARCHITECTURE.md#L541-L559)
  - [ ] 8.7 Bound Mongo deep-offset query cost — [#55](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/55) — [Architecture L561–L579](ARCHITECTURE.md#L561-L579)
  - [ ] 8.8 Define Mongo BSON type fidelity — [#56](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/56) — [Architecture L581–L599](ARCHITECTURE.md#L581-L599)
  - [ ] 8.9 Verify Mongo identifier ambiguity — [#57](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/57) — [Architecture L601–L619](ARCHITECTURE.md#L601-L619)
  - [ ] 8.10 Enforce Mongo operation deadlines independently of request timeout — [#58](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/58) — [Architecture L621–L639](ARCHITECTURE.md#L621-L639)

### 9. Named operations RPC and domain packs (P0)

- [ ] 9.0 Named operations RPC and domain packs — [Architecture L641–L647](ARCHITECTURE.md#L641-L647)
  - [ ] 9.1 Validate named operation contract — [Architecture L649–L651](ARCHITECTURE.md#L649-L651)
  - [ ] 9.2 Separate read and write operation effects — [Architecture L653–L655](ARCHITECTURE.md#L653-L655)
  - [ ] 9.3 Qualify multi-statement SQL transaction — [Architecture L657–L659](ARCHITECTURE.md#L657-L659)
  - [ ] 9.4 Validate result shape and bytes — [Architecture L661–L663](ARCHITECTURE.md#L661-L663)
  - [ ] 9.5 Keep domain packs composable — [Architecture L665–L667](ARCHITECTURE.md#L665-L667)
  - [ ] 9.6 Test custom logic failure mapping — [Architecture L669–L671](ARCHITECTURE.md#L669-L671)

### 10. Authentication JWT JWKS and credential delegation (P0)

- [ ] 10.0 Authentication JWT JWKS and credential delegation — [Architecture L673–L679](ARCHITECTURE.md#L673-L679)
  - [ ] 10.1 Separate credential domains — [Architecture L681–L683](ARCHITECTURE.md#L681-L683)
  - [ ] 10.2 Verify API key issuance storage — [Architecture L685–L687](ARCHITECTURE.md#L685-L687)
  - [ ] 10.3 Validate JWT issuer audience and algorithms — [Architecture L689–L691](ARCHITECTURE.md#L689-L691)
  - [ ] 10.4 Bound external JWKS access — [Architecture L693–L695](ARCHITECTURE.md#L693-L695)
  - [ ] 10.5 Qualify Supabase integration — [Architecture L697–L699](ARCHITECTURE.md#L697-L699)
  - [ ] 10.6 Separate operator and readiness credentials — [Architecture L701–L703](ARCHITECTURE.md#L701-L703)
  - [ ] 10.7 Validate auth cache identity — [Architecture L705–L707](ARCHITECTURE.md#L705-L707)
  - [ ] 10.8 Propagate API-key revocation across workers — [#53](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/53) — [Architecture L709–L727](ARCHITECTURE.md#L709-L727)
  - [ ] 10.9 Define bounded JWKS refresh under key rotation — [#74](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/74) — [Architecture L729–L747](ARCHITECTURE.md#L729-L747)
  - [ ] 10.10 Define JWT clock skew and maximum token lifetime — [#75](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/75) — [Architecture L749–L767](ARCHITECTURE.md#L749-L767)
  - [ ] 10.11 Bound API-key management listing — [#76](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/76) — [Architecture L769–L787](ARCHITECTURE.md#L769-L787)

### 11. Authorization RBAC row ownership and tenants (P0)

- [ ] 11.0 Authorization RBAC row ownership and tenants — [Architecture L789–L795](ARCHITECTURE.md#L789-L795)
  - [ ] 11.1 Enforce deny by default — [Architecture L797–L799](ARCHITECTURE.md#L797-L799)
  - [ ] 11.2 Qualify resource/operation permissions — [Architecture L801–L803](ARCHITECTURE.md#L801-L803)
  - [ ] 11.3 Validate role inheritance — [Architecture L805–L807](ARCHITECTURE.md#L805-L807)
  - [ ] 11.4 Isolate tenant and application data — [Architecture L809–L811](ARCHITECTURE.md#L809-L811)
  - [ ] 11.5 Apply delegated access bounds — [Architecture L813–L815](ARCHITECTURE.md#L813-L815)
  - [ ] 11.6 Verify authorization under concurrent changes — [Architecture L817–L819](ARCHITECTURE.md#L817-L819)

### 12. Rate limits concurrency and memory admission (P0)

- [ ] 12.0 Rate limits concurrency and memory admission — [Architecture L821–L827](ARCHITECTURE.md#L821-L827)
  - [ ] 12.1 Bound rate limiter cardinality — [Architecture L829–L831](ARCHITECTURE.md#L829-L831)
  - [ ] 12.2 Define distributed and local policy — [Architecture L833–L835](ARCHITECTURE.md#L833-L835)
  - [ ] 12.3 Bound pending admission queue — [Architecture L837–L839](ARCHITECTURE.md#L837-L839)
  - [ ] 12.4 Qualify request memory admission — [Architecture L841–L843](ARCHITECTURE.md#L841-L843)
  - [ ] 12.5 Expose overload semantics — [Architecture L845–L847](ARCHITECTURE.md#L845-L847)
  - [ ] 12.6 Benchmark high-RPS workloads — [Architecture L849–L851](ARCHITECTURE.md#L849-L851)
  - [ ] 12.7 Separate overflow limiter policy buckets — [#47](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/47) — [Architecture L853–L871](ARCHITECTURE.md#L853-L871)
  - [ ] 12.8 Ensure distributed rate limit behavior through Redis outages — [#49](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/49) — [Architecture L873–L891](ARCHITECTURE.md#L873-L891)

### 13. Cache invalidation and shared state (P0)

- [ ] 13.0 Cache invalidation and shared state — [Architecture L893–L899](ARCHITECTURE.md#L893-L899)
  - [ ] 13.1 Define cache ownership and keys — [Architecture L901–L903](ARCHITECTURE.md#L901-L903)
  - [ ] 13.2 Validate TTL and size budgets — [Architecture L905–L907](ARCHITECTURE.md#L905-L907)
  - [ ] 13.3 Invalidate after committed effects — [Architecture L909–L911](ARCHITECTURE.md#L909-L911)
  - [ ] 13.4 Qualify cache failure and reconnect — [Architecture L913–L915](ARCHITECTURE.md#L913-L915)
  - [ ] 13.5 Prevent stampede where justified — [Architecture L917–L919](ARCHITECTURE.md#L917-L919)
  - [ ] 13.6 Measure cache benefit — [Architecture L921–L923](ARCHITECTURE.md#L921-L923)

### 14. HTTP framing request and response contracts (P0)

- [ ] 14.0 HTTP framing request and response contracts — [Architecture L925–L931](ARCHITECTURE.md#L925-L931)
  - [ ] 14.1 Validate request framing — [Architecture L933–L935](ARCHITECTURE.md#L933-L935)
  - [ ] 14.2 Bound decoded request body — [Architecture L937–L939](ARCHITECTURE.md#L937-L939)
  - [ ] 14.3 Define response envelope — [Architecture L941–L943](ARCHITECTURE.md#L941-L943)
  - [ ] 14.4 Bound response bytes and rows — [Architecture L945–L947](ARCHITECTURE.md#L945-L947)
  - [ ] 14.5 Define deadline before headers — [Architecture L949–L951](ARCHITECTURE.md#L949-L951)
  - [ ] 14.6 Qualify error middleware — [Architecture L953–L955](ARCHITECTURE.md#L953-L955)
  - [ ] 14.7 Validate HTTP methods and semantics — [Architecture L957–L959](ARCHITECTURE.md#L957-L959)
  - [ ] 14.8 Harden timeout semantics after response headers — [#60](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/60) — [Architecture L961–L979](ARCHITECTURE.md#L961-L979)

### 15. Reverse proxy TLS hosts and network trust (P0)

- [ ] 15.0 Reverse proxy TLS hosts and network trust — [Architecture L981–L987](ARCHITECTURE.md#L981-L987)
  - [ ] 15.1 Honor forwarded headers only from trusted peer — [Architecture L989–L991](ARCHITECTURE.md#L989-L991)
  - [ ] 15.2 Validate host and TLS policy — [Architecture L993–L995](ARCHITECTURE.md#L993-L995)
  - [ ] 15.3 Constrain CORS origins — [Architecture L997–L999](ARCHITECTURE.md#L997-L999)
  - [ ] 15.4 Qualify reverse proxy deployment — [Architecture L1001–L1003](ARCHITECTURE.md#L1001-L1003)
  - [ ] 15.5 Keep production defaults safe — [Architecture L1005–L1007](ARCHITECTURE.md#L1005-L1007)
  - [ ] 15.6 Document TLS termination boundaries — [Architecture L1009–L1011](ARCHITECTURE.md#L1009-L1011)

### 16. Outbound HTTP gateway and data sources (P0)

- [ ] 16.0 Outbound HTTP gateway and data sources — [Architecture L1013–L1019](ARCHITECTURE.md#L1013-L1019)
  - [ ] 16.1 Validate configured outbound destinations — [Architecture L1021–L1023](ARCHITECTURE.md#L1021-L1023)
  - [ ] 16.2 Protect redirect and DNS rebinding boundaries — [Architecture L1025–L1027](ARCHITECTURE.md#L1025-L1027)
  - [ ] 16.3 Bound outbound pools and bodies — [Architecture L1029–L1031](ARCHITECTURE.md#L1029-L1031)
  - [ ] 16.4 Define credential delegation — [Architecture L1033–L1035](ARCHITECTURE.md#L1033-L1035)
  - [ ] 16.5 Classify dependency failure — [Architecture L1037–L1039](ARCHITECTURE.md#L1037-L1039)
  - [ ] 16.6 Validate datasource response mapping — [Architecture L1041–L1043](ARCHITECTURE.md#L1041-L1043)
  - [ ] 16.7 Qualify gateway integration — [Architecture L1045–L1047](ARCHITECTURE.md#L1045-L1047)

### 17. Realtime channels event hubs and backpressure (P0)

- [ ] 17.0 Realtime channels event hubs and backpressure — [Architecture L1049–L1055](ARCHITECTURE.md#L1049-L1055)
  - [ ] 17.1 Authorize subscriptions and publishes — [Architecture L1057–L1059](ARCHITECTURE.md#L1057-L1059)
  - [ ] 17.2 Bound subscriber queues — [Architecture L1061–L1063](ARCHITECTURE.md#L1061-L1063)
  - [ ] 17.3 Define delivery semantics — [Architecture L1065–L1067](ARCHITECTURE.md#L1065-L1067)
  - [ ] 17.4 Qualify WebSocket/SSE lifecycle — [Architecture L1069–L1071](ARCHITECTURE.md#L1069-L1071)
  - [ ] 17.5 Separate event from transaction commit — [Architecture L1073–L1075](ARCHITECTURE.md#L1073-L1075)
  - [ ] 17.6 Test fanout under load — [Architecture L1077–L1079](ARCHITECTURE.md#L1077-L1079)
  - [ ] 17.7 Expose realtime delivery gaps to clients — [#64](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/64) — [Architecture L1081–L1099](ARCHITECTURE.md#L1081-L1099)
  - [ ] 17.8 Retire unused Redis event listeners — [#65](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/65) — [Architecture L1101–L1119](ARCHITECTURE.md#L1101-L1119)
  - [ ] 17.9 Bound realtime transport send duration — [#66](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/66) — [Architecture L1121–L1139](ARCHITECTURE.md#L1121-L1139)

### 18. Media upload storage and consistency (P0)

- [ ] 18.0 Media upload storage and consistency — [Architecture L1141–L1147](ARCHITECTURE.md#L1141-L1147)
  - [ ] 18.1 Validate upload content and size — [Architecture L1149–L1151](ARCHITECTURE.md#L1149-L1151)
  - [ ] 18.2 Confine media paths — [Architecture L1153–L1155](ARCHITECTURE.md#L1153-L1155)
  - [ ] 18.3 Stage upload and metadata transaction — [Architecture L1157–L1159](ARCHITECTURE.md#L1157-L1159)
  - [ ] 18.4 Enforce access and quotas — [Architecture L1161–L1163](ARCHITECTURE.md#L1161-L1163)
  - [ ] 18.5 Bound download and range behavior — [Architecture L1165–L1167](ARCHITECTURE.md#L1165-L1167)
  - [ ] 18.6 Define deletion and orphan recovery — [Architecture L1169–L1171](ARCHITECTURE.md#L1169-L1171)
  - [ ] 18.7 Evaluate object storage adapters — [Architecture L1173–L1175](ARCHITECTURE.md#L1173-L1175)

### 19. Hooks plugins and custom code trust (P0)

- [ ] 19.0 Hooks plugins and custom code trust — [Architecture L1177–L1183](ARCHITECTURE.md#L1177-L1183)
  - [ ] 19.1 Keep hooks trusted and explicit — [Architecture L1185–L1187](ARCHITECTURE.md#L1185-L1187)
  - [ ] 19.2 Define hook lifecycle and context — [Architecture L1189–L1191](ARCHITECTURE.md#L1189-L1191)
  - [ ] 19.3 Separate hook restart from JSON reload — [Architecture L1193–L1195](ARCHITECTURE.md#L1193-L1195)
  - [ ] 19.4 Bound custom work and error handling — [Architecture L1197–L1199](ARCHITECTURE.md#L1197-L1199)
  - [ ] 19.5 Define plugin compatibility metadata — [Architecture L1201–L1203](ARCHITECTURE.md#L1201-L1203)
  - [ ] 19.6 Provide supported integration recipes — [Architecture L1205–L1207](ARCHITECTURE.md#L1205-L1207)

### 20. Editor control plane boundary and document API (P0)

- [ ] 20.0 Editor control plane boundary and document API — [Architecture L1209–L1215](ARCHITECTURE.md#L1209-L1215)
  - [ ] 20.1 Disable management surface by default — [Architecture L1217–L1219](ARCHITECTURE.md#L1217-L1219)
  - [ ] 20.2 Confine project and document access — [Architecture L1221–L1223](ARCHITECTURE.md#L1221-L1223)
  - [ ] 20.3 Validate conditional document writes — [Architecture L1225–L1229](ARCHITECTURE.md#L1225-L1229)
  - [ ] 20.4 Validate graph and hook gates — [Architecture L1231–L1233](ARCHITECTURE.md#L1231-L1233)
  - [ ] 20.5 Qualify read-only database browser — [Architecture L1235–L1237](ARCHITECTURE.md#L1235-L1237)
  - [ ] 20.6 Expose capability and error contract — [Architecture L1239–L1241](ARCHITECTURE.md#L1239-L1241)
  - [ ] 20.7 Preserve local project data on failure — [Architecture L1243–L1245](ARCHITECTURE.md#L1243-L1245)
  - [ ] 20.8 Cap Editor database browse response by bytes — [#68](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/68) — [Architecture L1247–L1265](ARCHITECTURE.md#L1247-L1265)
  - [x] 20.9 Document management prefix and opt-in — baseline evidence only — [Architecture L1267–L1271](ARCHITECTURE.md#L1267-L1271)

### 21. Editor account founder roles and sessions (P0)

- [ ] 21.0 Editor account founder roles and sessions — [Architecture L1273–L1279](ARCHITECTURE.md#L1273-L1279)
  - [ ] 21.1 Qualify one-time Founder setup — [Architecture L1281–L1283](ARCHITECTURE.md#L1281-L1283)
  - [ ] 21.2 Keep sessions separate and private — [Architecture L1285–L1287](ARCHITECTURE.md#L1285-L1287)
  - [ ] 21.3 Validate login and credential policy — [Architecture L1289–L1291](ARCHITECTURE.md#L1289-L1291)
  - [ ] 21.4 Enforce rank and delegation — [Architecture L1293–L1295](ARCHITECTURE.md#L1293-L1295)
  - [ ] 21.5 Revoke session on account disable — [Architecture L1297–L1299](ARCHITECTURE.md#L1297-L1299)
  - [ ] 21.6 Document operator recovery and auditing — [Architecture L1301–L1303](ARCHITECTURE.md#L1301-L1303)
  - [ ] 21.7 Support Editor session inventory and revocation — [#77](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/77) — [Architecture L1305–L1323](ARCHITECTURE.md#L1305-L1323)
  - [ ] 21.8 Implement Editor credential recovery policy — [#78](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/78) — [Architecture L1325–L1343](ARCHITECTURE.md#L1325-L1343)
  - [ ] 21.9 Bound Editor collaboration login attempt retention — [#79](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/79) — [Architecture L1345–L1363](ARCHITECTURE.md#L1345-L1363)
  - [ ] 21.10 Make Editor membership updates concurrency-safe — [#80](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/80) — [Architecture L1365–L1383](ARCHITECTURE.md#L1365-L1383)

### 22. Collaboration messages notes attachments (P1)

- [ ] 22.0 Collaboration messages notes attachments — [Architecture L1385–L1391](ARCHITECTURE.md#L1385-L1391)
  - [ ] 22.1 Model workspace and membership scope — [Architecture L1393–L1395](ARCHITECTURE.md#L1393-L1395)
  - [ ] 22.2 Qualify message creation and edits — [Architecture L1397–L1399](ARCHITECTURE.md#L1397-L1399)
  - [ ] 22.3 Validate notes and attachment references — [Architecture L1401–L1403](ARCHITECTURE.md#L1401-L1403)
  - [ ] 22.4 Stage attachment upload and download — [Architecture L1405–L1407](ARCHITECTURE.md#L1405-L1407)
  - [ ] 22.5 Define invitation lifecycle — [Architecture L1409–L1411](ARCHITECTURE.md#L1409-L1411)
  - [ ] 22.6 Test concurrent membership and history — [Architecture L1413–L1415](ARCHITECTURE.md#L1413-L1415)
  - [ ] 22.7 Add stable collaboration message pagination — [#81](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/81) — [Architecture L1417–L1435](ARCHITECTURE.md#L1417-L1435)
  - [ ] 22.8 Enforce collaboration storage retention lifecycle — [#82](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/82) — [Architecture L1437–L1455](ARCHITECTURE.md#L1437-L1455)

### 23. Voice video call signaling and privacy (P1)

- [ ] 23.0 Voice video call signaling and privacy — [Architecture L1457–L1463](ARCHITECTURE.md#L1457-L1463)
  - [ ] 23.1 Define call and participant authorization — [Architecture L1465–L1467](ARCHITECTURE.md#L1465-L1467)
  - [ ] 23.2 Keep ticket handling private — [Architecture L1469–L1471](ARCHITECTURE.md#L1469-L1471)
  - [ ] 23.3 Bound signaling messages and state — [Architecture L1473–L1475](ARCHITECTURE.md#L1473-L1475)
  - [ ] 23.4 Validate ICE/TURN configuration — [Architecture L1477–L1479](ARCHITECTURE.md#L1477-L1479)
  - [ ] 23.5 Qualify actual browser contract — [Architecture L1481–L1483](ARCHITECTURE.md#L1481-L1483)
  - [ ] 23.6 Document transport and privacy limits — [Architecture L1485–L1487](ARCHITECTURE.md#L1485-L1487)
  - [ ] 23.7 Expire stale call participants and signaling state — [#83](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/83) — [Architecture L1489–L1507](ARCHITECTURE.md#L1489-L1507)

### 24. Audit observability metrics and readiness (P0)

- [ ] 24.0 Audit observability metrics and readiness — [Architecture L1509–L1515](ARCHITECTURE.md#L1509-L1515)
  - [ ] 24.1 Define liveness readiness and metrics access — [Architecture L1517–L1519](ARCHITECTURE.md#L1517-L1519)
  - [ ] 24.2 Correlate request lifecycle — [Architecture L1521–L1523](ARCHITECTURE.md#L1521-L1523)
  - [ ] 24.3 Bound audit queue and failure policy — [Architecture L1525–L1527](ARCHITECTURE.md#L1525-L1527)
  - [ ] 24.4 Expose latency and error metrics — [Architecture L1529–L1531](ARCHITECTURE.md#L1529-L1531)
  - [ ] 24.5 Qualify health probe isolation — [Architecture L1533–L1535](ARCHITECTURE.md#L1533-L1535)
  - [ ] 24.6 Document observability deployment — [Architecture L1537–L1539](ARCHITECTURE.md#L1537-L1539)
  - [ ] 24.7 Avoid readiness probe amplification — [#50](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/50) — [Architecture L1541–L1559](ARCHITECTURE.md#L1541-L1559)
  - [ ] 24.8 Expose dependency-level readiness policy — [#51](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/51) — [Architecture L1561–L1579](ARCHITECTURE.md#L1561-L1579)
  - [ ] 24.9 Add durable audit delivery mode — [#62](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/62) — [Architecture L1581–L1599](ARCHITECTURE.md#L1581-L1599)
  - [ ] 24.10 Implement audit retention and export controls — [#63](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/63) — [Architecture L1601–L1619](ARCHITECTURE.md#L1601-L1619)
  - [ ] 24.11 Bound Prometheus label growth across app generations — [#84](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/84) — [Architecture L1621–L1639](ARCHITECTURE.md#L1621-L1639)

### 25. CLI developer workflow and doctor (P1)

- [ ] 25.0 CLI developer workflow and doctor — [Architecture L1641–L1647](ARCHITECTURE.md#L1641-L1647)
  - [ ] 25.1 Qualify forge new/init/validate/schema — [Architecture L1649–L1651](ARCHITECTURE.md#L1649-L1651)
  - [ ] 25.2 Validate doctor production contract — [Architecture L1653–L1655](ARCHITECTURE.md#L1653-L1655)
  - [ ] 25.3 Qualify migrate and dev commands — [Architecture L1657–L1659](ARCHITECTURE.md#L1657-L1659)
  - [ ] 25.4 Maintain installed wheel CLI — [Architecture L1661–L1663](ARCHITECTURE.md#L1661-L1663)
  - [ ] 25.5 Provide deterministic templates and docs — [Architecture L1665–L1667](ARCHITECTURE.md#L1665-L1667)
  - [ ] 25.6 Qualify Windows Linux macOS command use — [Architecture L1669–L1671](ARCHITECTURE.md#L1669-L1671)

### 26. TypeScript reference client and shared wire contract (P0)

- [ ] 26.0 TypeScript reference client and shared wire contract — [Architecture L1673–L1679](ARCHITECTURE.md#L1673-L1679)
  - [ ] 26.1 Own canonical API contract on main — [Architecture L1681–L1683](ARCHITECTURE.md#L1681-L1683)
  - [ ] 26.2 Qualify TypeScript client paths/auth — [Architecture L1685–L1687](ARCHITECTURE.md#L1685-L1687)
  - [ ] 26.3 Qualify pagination and batch compatibility — [Architecture L1689–L1691](ARCHITECTURE.md#L1689-L1691)
  - [ ] 26.4 Qualify Editor and Python SDK pairing — [Architecture L1693–L1695](ARCHITECTURE.md#L1693-L1695)
  - [ ] 26.5 Maintain contract fixtures — [Architecture L1697–L1699](ARCHITECTURE.md#L1697-L1699)
  - [ ] 26.6 Document compatibility migration — [Architecture L1701–L1703](ARCHITECTURE.md#L1701-L1703)
  - [ ] 26.7 Verify rolling compatibility of server and clients — [#87](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/87) — [Architecture L1705–L1723](ARCHITECTURE.md#L1705-L1723)
  - [x] 26.8 Document branch contract — baseline evidence only — [Architecture L1725–L1729](ARCHITECTURE.md#L1725-L1729)

### 27. Performance and adaptive resource management (P1)

- [ ] 27.0 Performance and adaptive resource management — [Architecture L1731–L1737](ARCHITECTURE.md#L1731-L1737)
  - [ ] 27.1 Establish real benchmark baseline — [Architecture L1739–L1741](ARCHITECTURE.md#L1739-L1741)
  - [ ] 27.2 Separate I/O and CPU workload — [Architecture L1743–L1745](ARCHITECTURE.md#L1743-L1745)
  - [ ] 27.3 Define lazy project resource activation — [Architecture L1747–L1749](ARCHITECTURE.md#L1747-L1749)
  - [ ] 27.4 Evaluate inactive resource unloading — [Architecture L1751–L1753](ARCHITECTURE.md#L1751-L1753)
  - [ ] 27.5 Choose adaptive strategy by evidence — [Architecture L1755–L1757](ARCHITECTURE.md#L1755-L1757)
  - [ ] 27.6 Bound task and buffer memory — [Architecture L1759–L1761](ARCHITECTURE.md#L1759-L1761)
  - [ ] 27.7 Record regression budget — [Architecture L1763–L1765](ARCHITECTURE.md#L1763-L1765)

### 28. Deployment topology hosting and operations (P0)

- [ ] 28.0 Deployment topology hosting and operations — [Architecture L1767–L1773](ARCHITECTURE.md#L1767-L1773)
  - [ ] 28.1 Qualify native ASGI deployment — [Architecture L1775–L1777](ARCHITECTURE.md#L1775-L1777)
  - [ ] 28.2 Qualify cPanel Passenger WSGI — [Architecture L1779–L1781](ARCHITECTURE.md#L1779-L1781)
  - [ ] 28.3 Qualify OCI container and compose — [Architecture L1783–L1785](ARCHITECTURE.md#L1783-L1785)
  - [ ] 28.4 Qualify Windows service and systemd — [Architecture L1787–L1789](ARCHITECTURE.md#L1787-L1789)
  - [ ] 28.5 Plan multiworker and rolling deployment — [Architecture L1791–L1793](ARCHITECTURE.md#L1791-L1793)
  - [ ] 28.6 Document backup and recovery boundaries — [Architecture L1795–L1797](ARCHITECTURE.md#L1795-L1797)
  - [ ] 28.7 Define supported platform matrix — [Architecture L1799–L1801](ARCHITECTURE.md#L1799-L1801)
  - [ ] 28.8 Publish and exercise backup/restore procedures — [#88](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/88) — [Architecture L1803–L1821](ARCHITECTURE.md#L1803-L1821)

### 29. Security threat model and dependency assurance (P0)

- [ ] 29.0 Security threat model and dependency assurance — [Architecture L1823–L1829](ARCHITECTURE.md#L1823-L1829)
  - [ ] 29.1 Maintain threat boundary inventory — [Architecture L1831–L1833](ARCHITECTURE.md#L1831-L1833)
  - [ ] 29.2 Resolve current dependency audit failure — [Architecture L1835–L1837](ARCHITECTURE.md#L1835-L1837)
  - [ ] 29.3 Validate dependency provenance — [Architecture L1839–L1841](ARCHITECTURE.md#L1839-L1841)
  - [ ] 29.4 Qualify parser and filesystem hardening — [Architecture L1843–L1845](ARCHITECTURE.md#L1843-L1845)
  - [ ] 29.5 Protect secret lifecycle — [Architecture L1847–L1849](ARCHITECTURE.md#L1847-L1849)
  - [ ] 29.6 Maintain human review and AI disclosure — [Architecture L1851–L1853](ARCHITECTURE.md#L1851-L1853)

### 30. Cross-platform testing failure injection and CI (P0)

- [ ] 30.0 Cross-platform testing failure injection and CI — [Architecture L1855–L1861](ARCHITECTURE.md#L1855-L1861)
  - [ ] 30.1 Qualify Python support matrix — [Architecture L1863–L1865](ARCHITECTURE.md#L1863-L1865)
  - [ ] 30.2 Qualify real dependency integration — [Architecture L1867–L1869](ARCHITECTURE.md#L1867-L1869)
  - [ ] 30.3 Qualify browser calling contract — [Architecture L1871–L1873](ARCHITECTURE.md#L1871-L1873)
  - [ ] 30.4 Maintain critical coverage gates — [Architecture L1875–L1877](ARCHITECTURE.md#L1875-L1877)
  - [ ] 30.5 Verify source ownership and manifest — [Architecture L1879–L1881](ARCHITECTURE.md#L1879-L1881)
  - [ ] 30.6 Preserve current baseline distinctions — [Architecture L1883–L1885](ARCHITECTURE.md#L1883-L1885)
  - [ ] 30.7 Test regression branches without merging — [Architecture L1887–L1889](ARCHITECTURE.md#L1887-L1889)
  - [ ] 30.8 Add full dependency failure-injection release gate — [#89](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/89) — [Architecture L1891–L1909](ARCHITECTURE.md#L1891-L1909)
  - [x] 30.9 Record historical platform and CodeQL runs — baseline evidence only — [Architecture L1911–L1915](ARCHITECTURE.md#L1911-L1915)

### 31. Release provenance component suite and package storage (P0)

- [ ] 31.0 Release provenance component suite and package storage — [Architecture L1917–L1923](ARCHITECTURE.md#L1917-L1923)
  - [ ] 31.1 Document existing release suite — [Architecture L1925–L1927](ARCHITECTURE.md#L1925-L1927)
  - [ ] 31.2 Validate exact-candidate release gates — [Architecture L1929–L1931](ARCHITECTURE.md#L1929-L1931)
  - [ ] 31.3 Preserve component isolation — [Architecture L1933–L1935](ARCHITECTURE.md#L1933-L1935)
  - [ ] 31.4 Verify independent artifact inventory — [Architecture L1937–L1939](ARCHITECTURE.md#L1937-L1939)
  - [ ] 31.5 Qualify hybrid distribution proposal — [Architecture L1941–L1943](ARCHITECTURE.md#L1941-L1943)
  - [ ] 31.6 Optimize package hosting safely — [Architecture L1945–L1947](ARCHITECTURE.md#L1945-L1947)
  - [ ] 31.7 Preserve actual license terms — [Architecture L1949–L1951](ARCHITECTURE.md#L1949-L1951)
  - [ ] 31.8 Separate release and deployment — [Architecture L1953–L1955](ARCHITECTURE.md#L1953-L1955)
  - [ ] 31.9 Enforce release artifact provenance — [#86](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/86) — [Architecture L1957–L1975](ARCHITECTURE.md#L1957-L1975)
  - [x] 31.10 Record release and license metadata — baseline evidence only — [Architecture L1977–L1981](ARCHITECTURE.md#L1977-L1981)

### 32. Future primitives and architecture governance (P2)

- [ ] 32.0 Future primitives and architecture governance — [Architecture L1983–L1989](ARCHITECTURE.md#L1983-L1989)
  - [ ] 32.1 Maintain stable requirement IDs — [Architecture L1991–L1993](ARCHITECTURE.md#L1991-L1993)
  - [ ] 32.2 Keep product boundaries explicit — [Architecture L1995–L1997](ARCHITECTURE.md#L1995-L1997)
  - [ ] 32.3 Evaluate richer migration tooling — [Architecture L1999–L2001](ARCHITECTURE.md#L1999-L2001)
  - [ ] 32.4 Evaluate generated SDK and OpenAPI tooling — [Architecture L2003–L2005](ARCHITECTURE.md#L2003-L2005)
  - [ ] 32.5 Evaluate durable broker and object store — [Architecture L2007–L2009](ARCHITECTURE.md#L2007-L2009)
  - [ ] 32.6 Define v1 readiness without commitment — [Architecture L2011–L2013](ARCHITECTURE.md#L2011-L2013)
  - [ ] 32.7 Record evidence and decisions — [Architecture L2015–L2017](ARCHITECTURE.md#L2015-L2017)

## Open issue coverage

| Issue | Primary brief |
| --- | --- |
| [#72](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/72) | 1.10 |
| [#67](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/67) | 2.8 |
| [#39](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/39) | 4.7 |
| [#40](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/40) | 4.8 |
| [#41](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/41) | 4.9 |
| [#42](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/42) | 4.10 |
| [#44](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/44) | 5.7 |
| [#45](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/45) | 5.8 |
| [#85](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/85) | 5.9 |
| [#46](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/46) | 6.7 |
| [#54](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/54) | 8.6 |
| [#55](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/55) | 8.7 |
| [#56](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/56) | 8.8 |
| [#57](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/57) | 8.9 |
| [#58](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/58) | 8.10 |
| [#53](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/53) | 10.8 |
| [#74](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/74) | 10.9 |
| [#75](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/75) | 10.10 |
| [#76](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/76) | 10.11 |
| [#47](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/47) | 12.7 |
| [#49](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/49) | 12.8 |
| [#60](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/60) | 14.8 |
| [#64](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/64) | 17.7 |
| [#65](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/65) | 17.8 |
| [#66](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/66) | 17.9 |
| [#68](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/68) | 20.8 |
| [#77](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/77) | 21.7 |
| [#78](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/78) | 21.8 |
| [#79](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/79) | 21.9 |
| [#80](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/80) | 21.10 |
| [#81](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/81) | 22.7 |
| [#82](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/82) | 22.8 |
| [#83](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/83) | 23.7 |
| [#50](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/50) | 24.7 |
| [#51](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/51) | 24.8 |
| [#62](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/62) | 24.9 |
| [#63](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/63) | 24.10 |
| [#84](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/84) | 24.11 |
| [#87](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/87) | 26.7 |
| [#88](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/88) | 28.8 |
| [#89](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/89) | 30.8 |
| [#86](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/86) | 31.9 |

## Existing PR dependencies (not merged)

#202 and #204: SQL shared-table preflight/runtime cleanup; #206/#207/#208/#210: dependency/CI changes; #211: hybrid distribution. #33: Docker base update. Inspect actual target and review before integration; no PR mutation. SDK #209 belongs to python-library.

## Evidence maintenance

Update relevant specialized docs, contract fixtures and exact ranges, regenerate manifest. Record GPT-6.2 material documentation assistance; maintainer human review and actual tests pending. No issue/PR/release action implied.
