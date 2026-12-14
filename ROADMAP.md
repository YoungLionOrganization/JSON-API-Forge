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
  - [ ] 5.7 Validate reflected primary key and cursor semantics — [#44](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/44) — [Architecture L365–L385](ARCHITECTURE.md#L365-L385)
  - [ ] 5.8 Reject conflicting declarations for shared SQL tables — [#45](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/45) — [Architecture L387–L405](ARCHITECTURE.md#L387-L405)
  - [ ] 5.9 Provide database pool saturation telemetry — [#85](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/85) — [Architecture L407–L425](ARCHITECTURE.md#L407-L425)

### 6. Schema lifecycle and migrations (P0)

- [ ] 6.0 Schema lifecycle and migrations — [Architecture L427–L433](ARCHITECTURE.md#L427-L433)
  - [ ] 6.1 Separate create validate and migration authority — [Architecture L435–L437](ARCHITECTURE.md#L435-L437)
  - [ ] 6.2 Reflect actual schema — [Architecture L439–L441](ARCHITECTURE.md#L439-L441)
  - [ ] 6.3 Plan migration before execution — [Architecture L443–L445](ARCHITECTURE.md#L443-L445)
  - [ ] 6.4 Verify internal metadata migrations — [Architecture L447–L449](ARCHITECTURE.md#L447-L449)
  - [ ] 6.5 Handle shared database schema drift — [Architecture L451–L453](ARCHITECTURE.md#L451-L453)
  - [ ] 6.6 Qualify deploy and rollback — [Architecture L455–L457](ARCHITECTURE.md#L455-L457)
  - [ ] 6.7 Plan and verify database schema drift — [#46](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/46) — [Architecture L459–L477](ARCHITECTURE.md#L459-L477)

### 7. CRUD resource and query semantics (P0)

- [ ] 7.0 CRUD resource and query semantics — [Architecture L479–L485](ARCHITECTURE.md#L479-L485)
  - [ ] 7.1 Bind resources to declared tables — [Architecture L487–L489](ARCHITECTURE.md#L487-L489)
  - [ ] 7.2 Validate create and patch payloads — [Architecture L491–L493](ARCHITECTURE.md#L491-L493)
  - [ ] 7.3 Enforce row ownership and tenant policy — [Architecture L495–L497](ARCHITECTURE.md#L495-L497)
  - [ ] 7.4 Define deterministic filter and sort — [Architecture L499–L501](ARCHITECTURE.md#L499-L501)
  - [ ] 7.5 Define offset and cursor pagination — [Architecture L503–L505](ARCHITECTURE.md#L503-L505)
  - [ ] 7.6 Qualify missing/conflict outcomes — [Architecture L507–L509](ARCHITECTURE.md#L507-L509)
  - [ ] 7.7 Verify bulk and read consistency — [Architecture L511–L513](ARCHITECTURE.md#L511-L513)

### 8. MongoDB resource contract (P0)

- [ ] 8.0 MongoDB resource contract — [Architecture L515–L521](ARCHITECTURE.md#L515-L521)
  - [ ] 8.1 Define configured collection scope — [Architecture L523–L525](ARCHITECTURE.md#L523-L525)
  - [ ] 8.2 Preserve BSON and JSON contract — [Architecture L527–L529](ARCHITECTURE.md#L527-L529)
  - [ ] 8.3 Validate Mongo CRUD authorization — [Architecture L531–L533](ARCHITECTURE.md#L531-L533)
  - [ ] 8.4 Verify Mongo lifecycle and cancellation — [Architecture L535–L537](ARCHITECTURE.md#L535-L537)
  - [ ] 8.5 Document transaction and consistency limits — [Architecture L539–L541](ARCHITECTURE.md#L539-L541)
  - [ ] 8.6 Validate Mongo resource indexes before serving traffic — [#54](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/54) — [Architecture L543–L561](ARCHITECTURE.md#L543-L561)
  - [ ] 8.7 Bound Mongo deep-offset query cost — [#55](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/55) — [Architecture L563–L581](ARCHITECTURE.md#L563-L581)
  - [ ] 8.8 Define Mongo BSON type fidelity — [#56](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/56) — [Architecture L583–L601](ARCHITECTURE.md#L583-L601)
  - [ ] 8.9 Verify Mongo identifier ambiguity — [#57](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/57) — [Architecture L603–L621](ARCHITECTURE.md#L603-L621)
  - [ ] 8.10 Enforce Mongo operation deadlines independently of request timeout — [#58](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/58) — [Architecture L623–L641](ARCHITECTURE.md#L623-L641)

### 9. Named operations RPC and domain packs (P0)

- [ ] 9.0 Named operations RPC and domain packs — [Architecture L643–L649](ARCHITECTURE.md#L643-L649)
  - [ ] 9.1 Validate named operation contract — [Architecture L651–L653](ARCHITECTURE.md#L651-L653)
  - [ ] 9.2 Separate read and write operation effects — [Architecture L655–L657](ARCHITECTURE.md#L655-L657)
  - [ ] 9.3 Qualify multi-statement SQL transaction — [Architecture L659–L661](ARCHITECTURE.md#L659-L661)
  - [ ] 9.4 Validate result shape and bytes — [Architecture L663–L665](ARCHITECTURE.md#L663-L665)
  - [ ] 9.5 Keep domain packs composable — [Architecture L667–L669](ARCHITECTURE.md#L667-L669)
  - [ ] 9.6 Test custom logic failure mapping — [Architecture L671–L673](ARCHITECTURE.md#L671-L673)

### 10. Authentication JWT JWKS and credential delegation (P0)

- [ ] 10.0 Authentication JWT JWKS and credential delegation — [Architecture L675–L681](ARCHITECTURE.md#L675-L681)
  - [ ] 10.1 Separate credential domains — [Architecture L683–L685](ARCHITECTURE.md#L683-L685)
  - [ ] 10.2 Verify API key issuance storage — [Architecture L687–L689](ARCHITECTURE.md#L687-L689)
  - [ ] 10.3 Validate JWT issuer audience and algorithms — [Architecture L691–L693](ARCHITECTURE.md#L691-L693)
  - [ ] 10.4 Bound external JWKS access — [Architecture L695–L697](ARCHITECTURE.md#L695-L697)
  - [ ] 10.5 Qualify Supabase integration — [Architecture L699–L701](ARCHITECTURE.md#L699-L701)
  - [ ] 10.6 Separate operator and readiness credentials — [Architecture L703–L705](ARCHITECTURE.md#L703-L705)
  - [ ] 10.7 Validate auth cache identity — [Architecture L707–L709](ARCHITECTURE.md#L707-L709)
  - [ ] 10.8 Propagate API-key revocation across workers — [#53](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/53) — [Architecture L711–L729](ARCHITECTURE.md#L711-L729)
  - [ ] 10.9 Define bounded JWKS refresh under key rotation — [#74](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/74) — [Architecture L731–L749](ARCHITECTURE.md#L731-L749)
  - [ ] 10.10 Define JWT clock skew and maximum token lifetime — [#75](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/75) — [Architecture L751–L769](ARCHITECTURE.md#L751-L769)
  - [ ] 10.11 Bound API-key management listing — [#76](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/76) — [Architecture L771–L789](ARCHITECTURE.md#L771-L789)

### 11. Authorization RBAC row ownership and tenants (P0)

- [ ] 11.0 Authorization RBAC row ownership and tenants — [Architecture L791–L797](ARCHITECTURE.md#L791-L797)
  - [ ] 11.1 Enforce deny by default — [Architecture L799–L801](ARCHITECTURE.md#L799-L801)
  - [ ] 11.2 Qualify resource/operation permissions — [Architecture L803–L805](ARCHITECTURE.md#L803-L805)
  - [ ] 11.3 Validate role inheritance — [Architecture L807–L809](ARCHITECTURE.md#L807-L809)
  - [ ] 11.4 Isolate tenant and application data — [Architecture L811–L813](ARCHITECTURE.md#L811-L813)
  - [ ] 11.5 Apply delegated access bounds — [Architecture L815–L817](ARCHITECTURE.md#L815-L817)
  - [ ] 11.6 Verify authorization under concurrent changes — [Architecture L819–L821](ARCHITECTURE.md#L819-L821)

### 12. Rate limits concurrency and memory admission (P0)

- [ ] 12.0 Rate limits concurrency and memory admission — [Architecture L823–L829](ARCHITECTURE.md#L823-L829)
  - [ ] 12.1 Bound rate limiter cardinality — [Architecture L831–L833](ARCHITECTURE.md#L831-L833)
  - [ ] 12.2 Define distributed and local policy — [Architecture L835–L837](ARCHITECTURE.md#L835-L837)
  - [ ] 12.3 Bound pending admission queue — [Architecture L839–L841](ARCHITECTURE.md#L839-L841)
  - [ ] 12.4 Qualify request memory admission — [Architecture L843–L845](ARCHITECTURE.md#L843-L845)
  - [ ] 12.5 Expose overload semantics — [Architecture L847–L849](ARCHITECTURE.md#L847-L849)
  - [ ] 12.6 Benchmark high-RPS workloads — [Architecture L851–L853](ARCHITECTURE.md#L851-L853)
  - [ ] 12.7 Separate overflow limiter policy buckets — [#47](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/47) — [Architecture L855–L873](ARCHITECTURE.md#L855-L873)
  - [ ] 12.8 Ensure distributed rate limit behavior through Redis outages — [#49](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/49) — [Architecture L875–L893](ARCHITECTURE.md#L875-L893)

### 13. Cache invalidation and shared state (P0)

- [ ] 13.0 Cache invalidation and shared state — [Architecture L895–L901](ARCHITECTURE.md#L895-L901)
  - [ ] 13.1 Define cache ownership and keys — [Architecture L903–L905](ARCHITECTURE.md#L903-L905)
  - [ ] 13.2 Validate TTL and size budgets — [Architecture L907–L909](ARCHITECTURE.md#L907-L909)
  - [ ] 13.3 Invalidate after committed effects — [Architecture L911–L913](ARCHITECTURE.md#L911-L913)
  - [ ] 13.4 Qualify cache failure and reconnect — [Architecture L915–L917](ARCHITECTURE.md#L915-L917)
  - [ ] 13.5 Prevent stampede where justified — [Architecture L919–L921](ARCHITECTURE.md#L919-L921)
  - [ ] 13.6 Measure cache benefit — [Architecture L923–L925](ARCHITECTURE.md#L923-L925)

### 14. HTTP framing request and response contracts (P0)

- [ ] 14.0 HTTP framing request and response contracts — [Architecture L927–L933](ARCHITECTURE.md#L927-L933)
  - [ ] 14.1 Validate request framing — [Architecture L935–L937](ARCHITECTURE.md#L935-L937)
  - [ ] 14.2 Bound decoded request body — [Architecture L939–L941](ARCHITECTURE.md#L939-L941)
  - [ ] 14.3 Define response envelope — [Architecture L943–L945](ARCHITECTURE.md#L943-L945)
  - [ ] 14.4 Bound response bytes and rows — [Architecture L947–L949](ARCHITECTURE.md#L947-L949)
  - [ ] 14.5 Define deadline before headers — [Architecture L951–L953](ARCHITECTURE.md#L951-L953)
  - [ ] 14.6 Qualify error middleware — [Architecture L955–L957](ARCHITECTURE.md#L955-L957)
  - [ ] 14.7 Validate HTTP methods and semantics — [Architecture L959–L961](ARCHITECTURE.md#L959-L961)
  - [ ] 14.8 Harden timeout semantics after response headers — [#60](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/60) — [Architecture L963–L981](ARCHITECTURE.md#L963-L981)

### 15. Reverse proxy TLS hosts and network trust (P0)

- [ ] 15.0 Reverse proxy TLS hosts and network trust — [Architecture L983–L989](ARCHITECTURE.md#L983-L989)
  - [ ] 15.1 Honor forwarded headers only from trusted peer — [Architecture L991–L993](ARCHITECTURE.md#L991-L993)
  - [ ] 15.2 Validate host and TLS policy — [Architecture L995–L997](ARCHITECTURE.md#L995-L997)
  - [ ] 15.3 Constrain CORS origins — [Architecture L999–L1001](ARCHITECTURE.md#L999-L1001)
  - [ ] 15.4 Qualify reverse proxy deployment — [Architecture L1003–L1005](ARCHITECTURE.md#L1003-L1005)
  - [ ] 15.5 Keep production defaults safe — [Architecture L1007–L1009](ARCHITECTURE.md#L1007-L1009)
  - [ ] 15.6 Document TLS termination boundaries — [Architecture L1011–L1013](ARCHITECTURE.md#L1011-L1013)

### 16. Outbound HTTP gateway and data sources (P0)

- [ ] 16.0 Outbound HTTP gateway and data sources — [Architecture L1015–L1021](ARCHITECTURE.md#L1015-L1021)
  - [ ] 16.1 Validate configured outbound destinations — [Architecture L1023–L1025](ARCHITECTURE.md#L1023-L1025)
  - [ ] 16.2 Protect redirect and DNS rebinding boundaries — [Architecture L1027–L1029](ARCHITECTURE.md#L1027-L1029)
  - [ ] 16.3 Bound outbound pools and bodies — [Architecture L1031–L1033](ARCHITECTURE.md#L1031-L1033)
  - [ ] 16.4 Define credential delegation — [Architecture L1035–L1037](ARCHITECTURE.md#L1035-L1037)
  - [ ] 16.5 Classify dependency failure — [Architecture L1039–L1041](ARCHITECTURE.md#L1039-L1041)
  - [ ] 16.6 Validate datasource response mapping — [Architecture L1043–L1045](ARCHITECTURE.md#L1043-L1045)
  - [ ] 16.7 Qualify gateway integration — [Architecture L1047–L1049](ARCHITECTURE.md#L1047-L1049)

### 17. Realtime channels event hubs and backpressure (P0)

- [ ] 17.0 Realtime channels event hubs and backpressure — [Architecture L1051–L1057](ARCHITECTURE.md#L1051-L1057)
  - [ ] 17.1 Authorize subscriptions and publishes — [Architecture L1059–L1061](ARCHITECTURE.md#L1059-L1061)
  - [ ] 17.2 Bound subscriber queues — [Architecture L1063–L1065](ARCHITECTURE.md#L1063-L1065)
  - [ ] 17.3 Define delivery semantics — [Architecture L1067–L1069](ARCHITECTURE.md#L1067-L1069)
  - [ ] 17.4 Qualify WebSocket/SSE lifecycle — [Architecture L1071–L1073](ARCHITECTURE.md#L1071-L1073)
  - [ ] 17.5 Separate event from transaction commit — [Architecture L1075–L1077](ARCHITECTURE.md#L1075-L1077)
  - [ ] 17.6 Test fanout under load — [Architecture L1079–L1081](ARCHITECTURE.md#L1079-L1081)
  - [ ] 17.7 Expose realtime delivery gaps to clients — [#64](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/64) — [Architecture L1083–L1101](ARCHITECTURE.md#L1083-L1101)
  - [ ] 17.8 Retire unused Redis event listeners — [#65](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/65) — [Architecture L1103–L1121](ARCHITECTURE.md#L1103-L1121)
  - [ ] 17.9 Bound realtime transport send duration — [#66](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/66) — [Architecture L1123–L1141](ARCHITECTURE.md#L1123-L1141)

### 18. Media upload storage and consistency (P0)

- [ ] 18.0 Media upload storage and consistency — [Architecture L1143–L1149](ARCHITECTURE.md#L1143-L1149)
  - [ ] 18.1 Validate upload content and size — [Architecture L1151–L1153](ARCHITECTURE.md#L1151-L1153)
  - [ ] 18.2 Confine media paths — [Architecture L1155–L1157](ARCHITECTURE.md#L1155-L1157)
  - [ ] 18.3 Stage upload and metadata transaction — [Architecture L1159–L1161](ARCHITECTURE.md#L1159-L1161)
  - [ ] 18.4 Enforce access and quotas — [Architecture L1163–L1165](ARCHITECTURE.md#L1163-L1165)
  - [ ] 18.5 Bound download and range behavior — [Architecture L1167–L1169](ARCHITECTURE.md#L1167-L1169)
  - [ ] 18.6 Define deletion and orphan recovery — [Architecture L1171–L1173](ARCHITECTURE.md#L1171-L1173)
  - [ ] 18.7 Evaluate object storage adapters — [Architecture L1175–L1177](ARCHITECTURE.md#L1175-L1177)

### 19. Hooks plugins and custom code trust (P0)

- [ ] 19.0 Hooks plugins and custom code trust — [Architecture L1179–L1185](ARCHITECTURE.md#L1179-L1185)
  - [ ] 19.1 Keep hooks trusted and explicit — [Architecture L1187–L1189](ARCHITECTURE.md#L1187-L1189)
  - [ ] 19.2 Define hook lifecycle and context — [Architecture L1191–L1193](ARCHITECTURE.md#L1191-L1193)
  - [ ] 19.3 Separate hook restart from JSON reload — [Architecture L1195–L1197](ARCHITECTURE.md#L1195-L1197)
  - [ ] 19.4 Bound custom work and error handling — [Architecture L1199–L1201](ARCHITECTURE.md#L1199-L1201)
  - [ ] 19.5 Define plugin compatibility metadata — [Architecture L1203–L1205](ARCHITECTURE.md#L1203-L1205)
  - [ ] 19.6 Provide supported integration recipes — [Architecture L1207–L1209](ARCHITECTURE.md#L1207-L1209)

### 20. Editor control plane boundary and document API (P0)

- [ ] 20.0 Editor control plane boundary and document API — [Architecture L1211–L1217](ARCHITECTURE.md#L1211-L1217)
  - [ ] 20.1 Disable management surface by default — [Architecture L1219–L1221](ARCHITECTURE.md#L1219-L1221)
  - [ ] 20.2 Confine project and document access — [Architecture L1223–L1225](ARCHITECTURE.md#L1223-L1225)
  - [ ] 20.3 Validate conditional document writes — [Architecture L1227–L1231](ARCHITECTURE.md#L1227-L1231)
  - [ ] 20.4 Validate graph and hook gates — [Architecture L1233–L1235](ARCHITECTURE.md#L1233-L1235)
  - [ ] 20.5 Qualify read-only database browser — [Architecture L1237–L1239](ARCHITECTURE.md#L1237-L1239)
  - [ ] 20.6 Expose capability and error contract — [Architecture L1241–L1243](ARCHITECTURE.md#L1241-L1243)
  - [ ] 20.7 Preserve local project data on failure — [Architecture L1245–L1247](ARCHITECTURE.md#L1245-L1247)
  - [ ] 20.8 Cap Editor database browse response by bytes — [#68](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/68) — [Architecture L1249–L1267](ARCHITECTURE.md#L1249-L1267)
  - [x] 20.9 Document management prefix and opt-in — baseline evidence only — [Architecture L1269–L1273](ARCHITECTURE.md#L1269-L1273)

### 21. Editor account founder roles and sessions (P0)

- [ ] 21.0 Editor account founder roles and sessions — [Architecture L1275–L1281](ARCHITECTURE.md#L1275-L1281)
  - [ ] 21.1 Qualify one-time Founder setup — [Architecture L1283–L1285](ARCHITECTURE.md#L1283-L1285)
  - [ ] 21.2 Keep sessions separate and private — [Architecture L1287–L1289](ARCHITECTURE.md#L1287-L1289)
  - [ ] 21.3 Validate login and credential policy — [Architecture L1291–L1293](ARCHITECTURE.md#L1291-L1293)
  - [ ] 21.4 Enforce rank and delegation — [Architecture L1295–L1297](ARCHITECTURE.md#L1295-L1297)
  - [ ] 21.5 Revoke session on account disable — [Architecture L1299–L1301](ARCHITECTURE.md#L1299-L1301)
  - [ ] 21.6 Document operator recovery and auditing — [Architecture L1303–L1305](ARCHITECTURE.md#L1303-L1305)
  - [ ] 21.7 Support Editor session inventory and revocation — [#77](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/77) — [Architecture L1307–L1325](ARCHITECTURE.md#L1307-L1325)
  - [ ] 21.8 Implement Editor credential recovery policy — [#78](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/78) — [Architecture L1327–L1345](ARCHITECTURE.md#L1327-L1345)
  - [ ] 21.9 Bound Editor collaboration login attempt retention — [#79](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/79) — [Architecture L1347–L1365](ARCHITECTURE.md#L1347-L1365)
  - [ ] 21.10 Make Editor membership updates concurrency-safe — [#80](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/80) — [Architecture L1367–L1385](ARCHITECTURE.md#L1367-L1385)

### 22. Collaboration messages notes attachments (P1)

- [ ] 22.0 Collaboration messages notes attachments — [Architecture L1387–L1393](ARCHITECTURE.md#L1387-L1393)
  - [ ] 22.1 Model workspace and membership scope — [Architecture L1395–L1397](ARCHITECTURE.md#L1395-L1397)
  - [ ] 22.2 Qualify message creation and edits — [Architecture L1399–L1401](ARCHITECTURE.md#L1399-L1401)
  - [ ] 22.3 Validate notes and attachment references — [Architecture L1403–L1405](ARCHITECTURE.md#L1403-L1405)
  - [ ] 22.4 Stage attachment upload and download — [Architecture L1407–L1409](ARCHITECTURE.md#L1407-L1409)
  - [ ] 22.5 Define invitation lifecycle — [Architecture L1411–L1413](ARCHITECTURE.md#L1411-L1413)
  - [ ] 22.6 Test concurrent membership and history — [Architecture L1415–L1417](ARCHITECTURE.md#L1415-L1417)
  - [ ] 22.7 Add stable collaboration message pagination — [#81](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/81) — [Architecture L1419–L1437](ARCHITECTURE.md#L1419-L1437)
  - [ ] 22.8 Enforce collaboration storage retention lifecycle — [#82](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/82) — [Architecture L1439–L1457](ARCHITECTURE.md#L1439-L1457)

### 23. Voice video call signaling and privacy (P1)

- [ ] 23.0 Voice video call signaling and privacy — [Architecture L1459–L1465](ARCHITECTURE.md#L1459-L1465)
  - [ ] 23.1 Define call and participant authorization — [Architecture L1467–L1469](ARCHITECTURE.md#L1467-L1469)
  - [ ] 23.2 Keep ticket handling private — [Architecture L1471–L1473](ARCHITECTURE.md#L1471-L1473)
  - [ ] 23.3 Bound signaling messages and state — [Architecture L1475–L1477](ARCHITECTURE.md#L1475-L1477)
  - [ ] 23.4 Validate ICE/TURN configuration — [Architecture L1479–L1481](ARCHITECTURE.md#L1479-L1481)
  - [ ] 23.5 Qualify actual browser contract — [Architecture L1483–L1485](ARCHITECTURE.md#L1483-L1485)
  - [ ] 23.6 Document transport and privacy limits — [Architecture L1487–L1489](ARCHITECTURE.md#L1487-L1489)
  - [ ] 23.7 Expire stale call participants and signaling state — [#83](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/83) — [Architecture L1491–L1509](ARCHITECTURE.md#L1491-L1509)

### 24. Audit observability metrics and readiness (P0)

- [ ] 24.0 Audit observability metrics and readiness — [Architecture L1511–L1517](ARCHITECTURE.md#L1511-L1517)
  - [ ] 24.1 Define liveness readiness and metrics access — [Architecture L1519–L1521](ARCHITECTURE.md#L1519-L1521)
  - [ ] 24.2 Correlate request lifecycle — [Architecture L1523–L1525](ARCHITECTURE.md#L1523-L1525)
  - [ ] 24.3 Bound audit queue and failure policy — [Architecture L1527–L1529](ARCHITECTURE.md#L1527-L1529)
  - [ ] 24.4 Expose latency and error metrics — [Architecture L1531–L1533](ARCHITECTURE.md#L1531-L1533)
  - [ ] 24.5 Qualify health probe isolation — [Architecture L1535–L1537](ARCHITECTURE.md#L1535-L1537)
  - [ ] 24.6 Document observability deployment — [Architecture L1539–L1541](ARCHITECTURE.md#L1539-L1541)
  - [ ] 24.7 Avoid readiness probe amplification — [#50](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/50) — [Architecture L1543–L1561](ARCHITECTURE.md#L1543-L1561)
  - [ ] 24.8 Expose dependency-level readiness policy — [#51](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/51) — [Architecture L1563–L1581](ARCHITECTURE.md#L1563-L1581)
  - [ ] 24.9 Add durable audit delivery mode — [#62](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/62) — [Architecture L1583–L1601](ARCHITECTURE.md#L1583-L1601)
  - [ ] 24.10 Implement audit retention and export controls — [#63](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/63) — [Architecture L1603–L1621](ARCHITECTURE.md#L1603-L1621)
  - [ ] 24.11 Bound Prometheus label growth across app generations — [#84](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/84) — [Architecture L1623–L1641](ARCHITECTURE.md#L1623-L1641)

### 25. CLI developer workflow and doctor (P1)

- [ ] 25.0 CLI developer workflow and doctor — [Architecture L1643–L1649](ARCHITECTURE.md#L1643-L1649)
  - [ ] 25.1 Qualify forge new/init/validate/schema — [Architecture L1651–L1653](ARCHITECTURE.md#L1651-L1653)
  - [ ] 25.2 Validate doctor production contract — [Architecture L1655–L1657](ARCHITECTURE.md#L1655-L1657)
  - [ ] 25.3 Qualify migrate and dev commands — [Architecture L1659–L1661](ARCHITECTURE.md#L1659-L1661)
  - [ ] 25.4 Maintain installed wheel CLI — [Architecture L1663–L1665](ARCHITECTURE.md#L1663-L1665)
  - [ ] 25.5 Provide deterministic templates and docs — [Architecture L1667–L1669](ARCHITECTURE.md#L1667-L1669)
  - [ ] 25.6 Qualify Windows Linux macOS command use — [Architecture L1671–L1673](ARCHITECTURE.md#L1671-L1673)

### 26. TypeScript reference client and shared wire contract (P0)

- [ ] 26.0 TypeScript reference client and shared wire contract — [Architecture L1675–L1681](ARCHITECTURE.md#L1675-L1681)
  - [ ] 26.1 Own canonical API contract on main — [Architecture L1683–L1685](ARCHITECTURE.md#L1683-L1685)
  - [ ] 26.2 Qualify TypeScript client paths/auth — [Architecture L1687–L1689](ARCHITECTURE.md#L1687-L1689)
  - [ ] 26.3 Qualify pagination and batch compatibility — [Architecture L1691–L1693](ARCHITECTURE.md#L1691-L1693)
  - [ ] 26.4 Qualify Editor and Python SDK pairing — [Architecture L1695–L1697](ARCHITECTURE.md#L1695-L1697)
  - [ ] 26.5 Maintain contract fixtures — [Architecture L1699–L1701](ARCHITECTURE.md#L1699-L1701)
  - [ ] 26.6 Document compatibility migration — [Architecture L1703–L1705](ARCHITECTURE.md#L1703-L1705)
  - [ ] 26.7 Verify rolling compatibility of server and clients — [#87](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/87) — [Architecture L1707–L1725](ARCHITECTURE.md#L1707-L1725)
  - [x] 26.8 Document branch contract — baseline evidence only — [Architecture L1727–L1731](ARCHITECTURE.md#L1727-L1731)

### 27. Performance and adaptive resource management (P1)

- [ ] 27.0 Performance and adaptive resource management — [Architecture L1733–L1739](ARCHITECTURE.md#L1733-L1739)
  - [ ] 27.1 Establish real benchmark baseline — [Architecture L1741–L1743](ARCHITECTURE.md#L1741-L1743)
  - [ ] 27.2 Separate I/O and CPU workload — [Architecture L1745–L1747](ARCHITECTURE.md#L1745-L1747)
  - [ ] 27.3 Define lazy project resource activation — [Architecture L1749–L1751](ARCHITECTURE.md#L1749-L1751)
  - [ ] 27.4 Evaluate inactive resource unloading — [Architecture L1753–L1755](ARCHITECTURE.md#L1753-L1755)
  - [ ] 27.5 Choose adaptive strategy by evidence — [Architecture L1757–L1759](ARCHITECTURE.md#L1757-L1759)
  - [ ] 27.6 Bound task and buffer memory — [Architecture L1761–L1763](ARCHITECTURE.md#L1761-L1763)
  - [ ] 27.7 Record regression budget — [Architecture L1765–L1767](ARCHITECTURE.md#L1765-L1767)

### 28. Deployment topology hosting and operations (P0)

- [ ] 28.0 Deployment topology hosting and operations — [Architecture L1769–L1775](ARCHITECTURE.md#L1769-L1775)
  - [ ] 28.1 Qualify native ASGI deployment — [Architecture L1777–L1779](ARCHITECTURE.md#L1777-L1779)
  - [ ] 28.2 Qualify cPanel Passenger WSGI — [Architecture L1781–L1783](ARCHITECTURE.md#L1781-L1783)
  - [ ] 28.3 Qualify OCI container and compose — [Architecture L1785–L1787](ARCHITECTURE.md#L1785-L1787)
  - [ ] 28.4 Qualify Windows service and systemd — [Architecture L1789–L1791](ARCHITECTURE.md#L1789-L1791)
  - [ ] 28.5 Plan multiworker and rolling deployment — [Architecture L1793–L1795](ARCHITECTURE.md#L1793-L1795)
  - [ ] 28.6 Document backup and recovery boundaries — [Architecture L1797–L1799](ARCHITECTURE.md#L1797-L1799)
  - [ ] 28.7 Define supported platform matrix — [Architecture L1801–L1803](ARCHITECTURE.md#L1801-L1803)
  - [ ] 28.8 Publish and exercise backup/restore procedures — [#88](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/88) — [Architecture L1805–L1823](ARCHITECTURE.md#L1805-L1823)

### 29. Security threat model and dependency assurance (P0)

- [ ] 29.0 Security threat model and dependency assurance — [Architecture L1825–L1831](ARCHITECTURE.md#L1825-L1831)
  - [ ] 29.1 Maintain threat boundary inventory — [Architecture L1833–L1835](ARCHITECTURE.md#L1833-L1835)
  - [ ] 29.2 Resolve current dependency audit failure — [Architecture L1837–L1839](ARCHITECTURE.md#L1837-L1839)
  - [ ] 29.3 Validate dependency provenance — [Architecture L1841–L1843](ARCHITECTURE.md#L1841-L1843)
  - [ ] 29.4 Qualify parser and filesystem hardening — [Architecture L1845–L1847](ARCHITECTURE.md#L1845-L1847)
  - [ ] 29.5 Protect secret lifecycle — [Architecture L1849–L1851](ARCHITECTURE.md#L1849-L1851)
  - [ ] 29.6 Maintain human review and AI disclosure — [Architecture L1853–L1855](ARCHITECTURE.md#L1853-L1855)

### 30. Cross-platform testing failure injection and CI (P0)

- [ ] 30.0 Cross-platform testing failure injection and CI — [Architecture L1857–L1863](ARCHITECTURE.md#L1857-L1863)
  - [ ] 30.1 Qualify Python support matrix — [Architecture L1865–L1867](ARCHITECTURE.md#L1865-L1867)
  - [ ] 30.2 Qualify real dependency integration — [Architecture L1869–L1871](ARCHITECTURE.md#L1869-L1871)
  - [ ] 30.3 Qualify browser calling contract — [Architecture L1873–L1875](ARCHITECTURE.md#L1873-L1875)
  - [ ] 30.4 Maintain critical coverage gates — [Architecture L1877–L1879](ARCHITECTURE.md#L1877-L1879)
  - [ ] 30.5 Verify source ownership and manifest — [Architecture L1881–L1883](ARCHITECTURE.md#L1881-L1883)
  - [ ] 30.6 Preserve current baseline distinctions — [Architecture L1885–L1887](ARCHITECTURE.md#L1885-L1887)
  - [ ] 30.7 Test regression branches without merging — [Architecture L1889–L1891](ARCHITECTURE.md#L1889-L1891)
  - [ ] 30.8 Add full dependency failure-injection release gate — [#89](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/89) — [Architecture L1893–L1911](ARCHITECTURE.md#L1893-L1911)
  - [x] 30.9 Record historical platform and CodeQL runs — baseline evidence only — [Architecture L1913–L1917](ARCHITECTURE.md#L1913-L1917)

### 31. Release provenance component suite and package storage (P0)

- [ ] 31.0 Release provenance component suite and package storage — [Architecture L1919–L1925](ARCHITECTURE.md#L1919-L1925)
  - [ ] 31.1 Document existing release suite — [Architecture L1927–L1929](ARCHITECTURE.md#L1927-L1929)
  - [ ] 31.2 Validate exact-candidate release gates — [Architecture L1931–L1933](ARCHITECTURE.md#L1931-L1933)
  - [ ] 31.3 Preserve component isolation — [Architecture L1935–L1937](ARCHITECTURE.md#L1935-L1937)
  - [ ] 31.4 Verify independent artifact inventory — [Architecture L1939–L1941](ARCHITECTURE.md#L1939-L1941)
  - [ ] 31.5 Qualify hybrid distribution proposal — [Architecture L1943–L1945](ARCHITECTURE.md#L1943-L1945)
  - [ ] 31.6 Optimize package hosting safely — [Architecture L1947–L1949](ARCHITECTURE.md#L1947-L1949)
  - [ ] 31.7 Preserve actual license terms — [Architecture L1951–L1953](ARCHITECTURE.md#L1951-L1953)
  - [ ] 31.8 Separate release and deployment — [Architecture L1955–L1957](ARCHITECTURE.md#L1955-L1957)
  - [ ] 31.9 Enforce release artifact provenance — [#86](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/86) — [Architecture L1959–L1977](ARCHITECTURE.md#L1959-L1977)
  - [x] 31.10 Record release and license metadata — baseline evidence only — [Architecture L1979–L1983](ARCHITECTURE.md#L1979-L1983)

### 32. Future primitives and architecture governance (P2)

- [ ] 32.0 Future primitives and architecture governance — [Architecture L1985–L1991](ARCHITECTURE.md#L1985-L1991)
  - [ ] 32.1 Maintain stable requirement IDs — [Architecture L1993–L1995](ARCHITECTURE.md#L1993-L1995)
  - [ ] 32.2 Keep product boundaries explicit — [Architecture L1997–L1999](ARCHITECTURE.md#L1997-L1999)
  - [ ] 32.3 Evaluate richer migration tooling — [Architecture L2001–L2003](ARCHITECTURE.md#L2001-L2003)
  - [ ] 32.4 Evaluate generated SDK and OpenAPI tooling — [Architecture L2005–L2007](ARCHITECTURE.md#L2005-L2007)
  - [ ] 32.5 Evaluate durable broker and object store — [Architecture L2009–L2011](ARCHITECTURE.md#L2009-L2011)
  - [ ] 32.6 Define v1 readiness without commitment — [Architecture L2013–L2015](ARCHITECTURE.md#L2013-L2015)
  - [ ] 32.7 Record evidence and decisions — [Architecture L2017–L2019](ARCHITECTURE.md#L2017-L2019)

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
