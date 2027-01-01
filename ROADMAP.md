# JSON API Forge — Server / main delivery roadmap

Baseline `48d4d3307e4a3fce4e0678657f830c45d16b24ac`; 42 open Main issues mapped. [Architecture](ARCHITECTURE.md) · [Agent instructions](AGENTS.md) · [Branch ownership](BRANCHES.md). No release or issue closure implied.

[Current server goal](Goal.md)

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
  - [x] 1.1 Resolve overlapping prefixes — [Architecture L49–L51](ARCHITECTURE.md#L49-L51)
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
  - [x] 2.2 Rollback second-service failure — [Architecture L125–L127](ARCHITECTURE.md#L125-L127)
  - [ ] 2.3 Separate process and project resources — [Architecture L129–L131](ARCHITECTURE.md#L129-L131)
  - [x] 2.4 Guard startup cancellation — [Architecture L133–L135](ARCHITECTURE.md#L133-L135)
  - [ ] 2.5 Define capability readiness — [Architecture L137–L139](ARCHITECTURE.md#L137-L139)
  - [ ] 2.6 Bound shutdown and disposal — [Architecture L141–L143](ARCHITECTURE.md#L141-L143)
  - [ ] 2.7 Qualify WSGI/ASGI behavior — [Architecture L145–L147](ARCHITECTURE.md#L145-L147)
  - [x] 2.8 Isolate project startup failure from cancellation cleanup — [#67](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/67) — [Architecture L149–L167](ARCHITECTURE.md#L149-L167)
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
  - [x] 4.7 Reload transient failures need bounded retry — [#39](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/39) — [Architecture L253–L271](ARCHITECTURE.md#L253-L271)
  - [x] 4.8 Bound retired-generation drain time — [#40](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/40) — [Architecture L273–L291](ARCHITECTURE.md#L273-L291)
  - [x] 4.9 Recover from retired-generation disposal errors — [#41](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/41) — [Architecture L293–L311](ARCHITECTURE.md#L293-L311)
  - [ ] 4.10 Coordinate configuration generations across workers — [#42](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/42) — [Architecture L313–L331](ARCHITECTURE.md#L313-L331)

### 5. SQL engine registry and pool lifecycle (P0)

- [ ] 5.0 SQL engine registry and pool lifecycle — [Architecture L333–L339](ARCHITECTURE.md#L333-L339)
  - [ ] 5.1 Validate database alias ownership — [Architecture L341–L343](ARCHITECTURE.md#L341-L343)
  - [ ] 5.2 Preserve transactional registry startup — [Architecture L345–L347](ARCHITECTURE.md#L345-L347)
  - [ ] 5.3 Qualify SQLite PostgreSQL and MySQL — [Architecture L349–L351](ARCHITECTURE.md#L349-L351)
  - [ ] 5.4 Bound pool and operation lifetime — [Architecture L353–L355](ARCHITECTURE.md#L353-L355)
  - [ ] 5.5 Keep credentials secret — [Architecture L357–L359](ARCHITECTURE.md#L357-L359)
  - [ ] 5.6 Validate identifiers and parameter binding — [Architecture L361–L363](ARCHITECTURE.md#L361-L363)
  - [x] 5.7 Validate reflected primary key and cursor semantics — [#44](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/44) — [Architecture L365–L385](ARCHITECTURE.md#L365-L385)
  - [x] 5.8 Reject conflicting declarations for shared SQL tables — [#45](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/45) — [Architecture L387–L407](ARCHITECTURE.md#L387-L407)
  - [ ] 5.9 Provide database pool saturation telemetry — [#85](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/85) — [Architecture L409–L427](ARCHITECTURE.md#L409-L427)

### 6. Schema lifecycle and migrations (P0)

- [ ] 6.0 Schema lifecycle and migrations — [Architecture L429–L435](ARCHITECTURE.md#L429-L435)
  - [ ] 6.1 Separate create validate and migration authority — [Architecture L437–L439](ARCHITECTURE.md#L437-L439)
  - [ ] 6.2 Reflect actual schema — [Architecture L441–L445](ARCHITECTURE.md#L441-L445)
  - [ ] 6.3 Plan migration before execution — [Architecture L447–L449](ARCHITECTURE.md#L447-L449)
  - [ ] 6.4 Verify internal metadata migrations — [Architecture L451–L453](ARCHITECTURE.md#L451-L453)
  - [ ] 6.5 Handle shared database schema drift — [Architecture L455–L457](ARCHITECTURE.md#L455-L457)
  - [ ] 6.6 Qualify deploy and rollback — [Architecture L459–L461](ARCHITECTURE.md#L459-L461)
  - [ ] 6.7 Plan and verify database schema drift — [#46](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/46) — [Architecture L463–L481](ARCHITECTURE.md#L463-L481)

### 7. CRUD resource and query semantics (P0)

- [ ] 7.0 CRUD resource and query semantics — [Architecture L483–L489](ARCHITECTURE.md#L483-L489)
  - [ ] 7.1 Bind resources to declared tables — [Architecture L491–L493](ARCHITECTURE.md#L491-L493)
  - [ ] 7.2 Validate create and patch payloads — [Architecture L495–L497](ARCHITECTURE.md#L495-L497)
  - [ ] 7.3 Enforce row ownership and tenant policy — [Architecture L499–L501](ARCHITECTURE.md#L499-L501)
  - [ ] 7.4 Define deterministic filter and sort — [Architecture L503–L505](ARCHITECTURE.md#L503-L505)
  - [ ] 7.5 Define offset and cursor pagination — [Architecture L507–L509](ARCHITECTURE.md#L507-L509)
  - [ ] 7.6 Qualify missing/conflict outcomes — [Architecture L511–L513](ARCHITECTURE.md#L511-L513)
  - [ ] 7.7 Verify bulk and read consistency — [Architecture L515–L517](ARCHITECTURE.md#L515-L517)

### 8. MongoDB resource contract (P0)

- [ ] 8.0 MongoDB resource contract — [Architecture L519–L525](ARCHITECTURE.md#L519-L525)
  - [ ] 8.1 Define configured collection scope — [Architecture L527–L529](ARCHITECTURE.md#L527-L529)
  - [ ] 8.2 Preserve BSON and JSON contract — [Architecture L531–L533](ARCHITECTURE.md#L531-L533)
  - [ ] 8.3 Validate Mongo CRUD authorization — [Architecture L535–L537](ARCHITECTURE.md#L535-L537)
  - [ ] 8.4 Verify Mongo lifecycle and cancellation — [Architecture L539–L541](ARCHITECTURE.md#L539-L541)
  - [ ] 8.5 Document transaction and consistency limits — [Architecture L543–L545](ARCHITECTURE.md#L543-L545)
  - [ ] 8.6 Validate Mongo resource indexes before serving traffic — [#54](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/54) — [Architecture L547–L565](ARCHITECTURE.md#L547-L565)
  - [ ] 8.7 Bound Mongo deep-offset query cost — [#55](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/55) — [Architecture L567–L585](ARCHITECTURE.md#L567-L585)
  - [ ] 8.8 Define Mongo BSON type fidelity — [#56](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/56) — [Architecture L587–L605](ARCHITECTURE.md#L587-L605)
  - [ ] 8.9 Verify Mongo identifier ambiguity — [#57](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/57) — [Architecture L607–L625](ARCHITECTURE.md#L607-L625)
  - [ ] 8.10 Enforce Mongo operation deadlines independently of request timeout — [#58](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/58) — [Architecture L627–L645](ARCHITECTURE.md#L627-L645)

### 9. Named operations RPC and domain packs (P0)

- [ ] 9.0 Named operations RPC and domain packs — [Architecture L647–L653](ARCHITECTURE.md#L647-L653)
  - [ ] 9.1 Validate named operation contract — [Architecture L655–L657](ARCHITECTURE.md#L655-L657)
  - [ ] 9.2 Separate read and write operation effects — [Architecture L659–L661](ARCHITECTURE.md#L659-L661)
  - [ ] 9.3 Qualify multi-statement SQL transaction — [Architecture L663–L665](ARCHITECTURE.md#L663-L665)
  - [ ] 9.4 Validate result shape and bytes — [Architecture L667–L669](ARCHITECTURE.md#L667-L669)
  - [ ] 9.5 Keep domain packs composable — [Architecture L671–L673](ARCHITECTURE.md#L671-L673)
  - [ ] 9.6 Test custom logic failure mapping — [Architecture L675–L677](ARCHITECTURE.md#L675-L677)

### 10. Authentication JWT JWKS and credential delegation (P0)

- [ ] 10.0 Authentication JWT JWKS and credential delegation — [Architecture L679–L685](ARCHITECTURE.md#L679-L685)
  - [ ] 10.1 Separate credential domains — [Architecture L687–L689](ARCHITECTURE.md#L687-L689)
  - [ ] 10.2 Verify API key issuance storage — [Architecture L691–L693](ARCHITECTURE.md#L691-L693)
  - [ ] 10.3 Validate JWT issuer audience and algorithms — [Architecture L695–L697](ARCHITECTURE.md#L695-L697)
  - [ ] 10.4 Bound external JWKS access — [Architecture L699–L701](ARCHITECTURE.md#L699-L701)
  - [ ] 10.5 Qualify Supabase integration — [Architecture L703–L705](ARCHITECTURE.md#L703-L705)
  - [ ] 10.6 Separate operator and readiness credentials — [Architecture L707–L709](ARCHITECTURE.md#L707-L709)
  - [ ] 10.7 Validate auth cache identity — [Architecture L711–L713](ARCHITECTURE.md#L711-L713)
  - [ ] 10.8 Propagate API-key revocation across workers — [#53](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/53) — [Architecture L715–L733](ARCHITECTURE.md#L715-L733)
  - [ ] 10.9 Define bounded JWKS refresh under key rotation — [#74](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/74) — [Architecture L735–L753](ARCHITECTURE.md#L735-L753)
  - [ ] 10.10 Define JWT clock skew and maximum token lifetime — [#75](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/75) — [Architecture L755–L773](ARCHITECTURE.md#L755-L773)
  - [x] 10.11 Bound API-key management listing — [#76](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/76) — [Architecture L775–L793](ARCHITECTURE.md#L775-L793)

### 11. Authorization RBAC row ownership and tenants (P0)

- [ ] 11.0 Authorization RBAC row ownership and tenants — [Architecture L795–L801](ARCHITECTURE.md#L795-L801)
  - [ ] 11.1 Enforce deny by default — [Architecture L803–L805](ARCHITECTURE.md#L803-L805)
  - [ ] 11.2 Qualify resource/operation permissions — [Architecture L807–L809](ARCHITECTURE.md#L807-L809)
  - [ ] 11.3 Validate role inheritance — [Architecture L811–L813](ARCHITECTURE.md#L811-L813)
  - [ ] 11.4 Isolate tenant and application data — [Architecture L815–L817](ARCHITECTURE.md#L815-L817)
  - [ ] 11.5 Apply delegated access bounds — [Architecture L819–L821](ARCHITECTURE.md#L819-L821)
  - [ ] 11.6 Verify authorization under concurrent changes — [Architecture L823–L825](ARCHITECTURE.md#L823-L825)

### 12. Rate limits concurrency and memory admission (P0)

- [ ] 12.0 Rate limits concurrency and memory admission — [Architecture L827–L833](ARCHITECTURE.md#L827-L833)
  - [ ] 12.1 Bound rate limiter cardinality — [Architecture L835–L837](ARCHITECTURE.md#L835-L837)
  - [ ] 12.2 Define distributed and local policy — [Architecture L839–L841](ARCHITECTURE.md#L839-L841)
  - [ ] 12.3 Bound pending admission queue — [Architecture L843–L845](ARCHITECTURE.md#L843-L845)
  - [ ] 12.4 Qualify request memory admission — [Architecture L847–L849](ARCHITECTURE.md#L847-L849)
  - [ ] 12.5 Expose overload semantics — [Architecture L851–L853](ARCHITECTURE.md#L851-L853)
  - [ ] 12.6 Benchmark high-RPS workloads — [Architecture L855–L857](ARCHITECTURE.md#L855-L857)
  - [ ] 12.7 Separate overflow limiter policy buckets — [#47](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/47) — [Architecture L859–L877](ARCHITECTURE.md#L859-L877)
  - [ ] 12.8 Ensure distributed rate limit behavior through Redis outages — [#49](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/49) — [Architecture L879–L897](ARCHITECTURE.md#L879-L897)

### 13. Cache invalidation and shared state (P0)

- [ ] 13.0 Cache invalidation and shared state — [Architecture L899–L905](ARCHITECTURE.md#L899-L905)
  - [ ] 13.1 Define cache ownership and keys — [Architecture L907–L909](ARCHITECTURE.md#L907-L909)
  - [ ] 13.2 Validate TTL and size budgets — [Architecture L911–L913](ARCHITECTURE.md#L911-L913)
  - [ ] 13.3 Invalidate after committed effects — [Architecture L915–L917](ARCHITECTURE.md#L915-L917)
  - [ ] 13.4 Qualify cache failure and reconnect — [Architecture L919–L921](ARCHITECTURE.md#L919-L921)
  - [ ] 13.5 Prevent stampede where justified — [Architecture L923–L925](ARCHITECTURE.md#L923-L925)
  - [ ] 13.6 Measure cache benefit — [Architecture L927–L929](ARCHITECTURE.md#L927-L929)

### 14. HTTP framing request and response contracts (P0)

- [ ] 14.0 HTTP framing request and response contracts — [Architecture L931–L937](ARCHITECTURE.md#L931-L937)
  - [ ] 14.1 Validate request framing — [Architecture L939–L941](ARCHITECTURE.md#L939-L941)
  - [ ] 14.2 Bound decoded request body — [Architecture L943–L945](ARCHITECTURE.md#L943-L945)
  - [ ] 14.3 Define response envelope — [Architecture L947–L949](ARCHITECTURE.md#L947-L949)
  - [ ] 14.4 Bound response bytes and rows — [Architecture L951–L953](ARCHITECTURE.md#L951-L953)
  - [ ] 14.5 Define deadline before headers — [Architecture L955–L957](ARCHITECTURE.md#L955-L957)
  - [ ] 14.6 Qualify error middleware — [Architecture L959–L961](ARCHITECTURE.md#L959-L961)
  - [ ] 14.7 Validate HTTP methods and semantics — [Architecture L963–L965](ARCHITECTURE.md#L963-L965)
  - [ ] 14.8 Harden timeout semantics after response headers — [#60](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/60) — [Architecture L967–L985](ARCHITECTURE.md#L967-L985)

### 15. Reverse proxy TLS hosts and network trust (P0)

- [ ] 15.0 Reverse proxy TLS hosts and network trust — [Architecture L987–L993](ARCHITECTURE.md#L987-L993)
  - [ ] 15.1 Honor forwarded headers only from trusted peer — [Architecture L995–L997](ARCHITECTURE.md#L995-L997)
  - [ ] 15.2 Validate host and TLS policy — [Architecture L999–L1001](ARCHITECTURE.md#L999-L1001)
  - [ ] 15.3 Constrain CORS origins — [Architecture L1003–L1005](ARCHITECTURE.md#L1003-L1005)
  - [ ] 15.4 Qualify reverse proxy deployment — [Architecture L1007–L1009](ARCHITECTURE.md#L1007-L1009)
  - [ ] 15.5 Keep production defaults safe — [Architecture L1011–L1013](ARCHITECTURE.md#L1011-L1013)
  - [ ] 15.6 Document TLS termination boundaries — [Architecture L1015–L1017](ARCHITECTURE.md#L1015-L1017)

### 16. Outbound HTTP gateway and data sources (P0)

- [ ] 16.0 Outbound HTTP gateway and data sources — [Architecture L1019–L1025](ARCHITECTURE.md#L1019-L1025)
  - [ ] 16.1 Validate configured outbound destinations — [Architecture L1027–L1029](ARCHITECTURE.md#L1027-L1029)
  - [ ] 16.2 Protect redirect and DNS rebinding boundaries — [Architecture L1031–L1033](ARCHITECTURE.md#L1031-L1033)
  - [ ] 16.3 Bound outbound pools and bodies — [Architecture L1035–L1037](ARCHITECTURE.md#L1035-L1037)
  - [ ] 16.4 Define credential delegation — [Architecture L1039–L1041](ARCHITECTURE.md#L1039-L1041)
  - [ ] 16.5 Classify dependency failure — [Architecture L1043–L1045](ARCHITECTURE.md#L1043-L1045)
  - [ ] 16.6 Validate datasource response mapping — [Architecture L1047–L1049](ARCHITECTURE.md#L1047-L1049)
  - [ ] 16.7 Qualify gateway integration — [Architecture L1051–L1053](ARCHITECTURE.md#L1051-L1053)

### 17. Realtime channels event hubs and backpressure (P0)

- [ ] 17.0 Realtime channels event hubs and backpressure — [Architecture L1055–L1061](ARCHITECTURE.md#L1055-L1061)
  - [ ] 17.1 Authorize subscriptions and publishes — [Architecture L1063–L1065](ARCHITECTURE.md#L1063-L1065)
  - [ ] 17.2 Bound subscriber queues — [Architecture L1067–L1069](ARCHITECTURE.md#L1067-L1069)
  - [ ] 17.3 Define delivery semantics — [Architecture L1071–L1073](ARCHITECTURE.md#L1071-L1073)
  - [ ] 17.4 Qualify WebSocket/SSE lifecycle — [Architecture L1075–L1077](ARCHITECTURE.md#L1075-L1077)
  - [ ] 17.5 Separate event from transaction commit — [Architecture L1079–L1081](ARCHITECTURE.md#L1079-L1081)
  - [ ] 17.6 Test fanout under load — [Architecture L1083–L1085](ARCHITECTURE.md#L1083-L1085)
  - [ ] 17.7 Expose realtime delivery gaps to clients — [#64](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/64) — [Architecture L1087–L1105](ARCHITECTURE.md#L1087-L1105)
  - [ ] 17.8 Retire unused Redis event listeners — [#65](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/65) — [Architecture L1107–L1125](ARCHITECTURE.md#L1107-L1125)
  - [ ] 17.9 Bound realtime transport send duration — [#66](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/66) — [Architecture L1127–L1145](ARCHITECTURE.md#L1127-L1145)

### 18. Media upload storage and consistency (P0)

- [ ] 18.0 Media upload storage and consistency — [Architecture L1147–L1153](ARCHITECTURE.md#L1147-L1153)
  - [ ] 18.1 Validate upload content and size — [Architecture L1155–L1157](ARCHITECTURE.md#L1155-L1157)
  - [ ] 18.2 Confine media paths — [Architecture L1159–L1161](ARCHITECTURE.md#L1159-L1161)
  - [ ] 18.3 Stage upload and metadata transaction — [Architecture L1163–L1165](ARCHITECTURE.md#L1163-L1165)
  - [ ] 18.4 Enforce access and quotas — [Architecture L1167–L1169](ARCHITECTURE.md#L1167-L1169)
  - [ ] 18.5 Bound download and range behavior — [Architecture L1171–L1173](ARCHITECTURE.md#L1171-L1173)
  - [ ] 18.6 Define deletion and orphan recovery — [Architecture L1175–L1177](ARCHITECTURE.md#L1175-L1177)
  - [ ] 18.7 Evaluate object storage adapters — [Architecture L1179–L1181](ARCHITECTURE.md#L1179-L1181)

### 19. Hooks plugins and custom code trust (P0)

- [ ] 19.0 Hooks plugins and custom code trust — [Architecture L1183–L1189](ARCHITECTURE.md#L1183-L1189)
  - [ ] 19.1 Keep hooks trusted and explicit — [Architecture L1191–L1193](ARCHITECTURE.md#L1191-L1193)
  - [ ] 19.2 Define hook lifecycle and context — [Architecture L1195–L1197](ARCHITECTURE.md#L1195-L1197)
  - [ ] 19.3 Separate hook restart from JSON reload — [Architecture L1199–L1201](ARCHITECTURE.md#L1199-L1201)
  - [ ] 19.4 Bound custom work and error handling — [Architecture L1203–L1205](ARCHITECTURE.md#L1203-L1205)
  - [ ] 19.5 Define plugin compatibility metadata — [Architecture L1207–L1209](ARCHITECTURE.md#L1207-L1209)
  - [ ] 19.6 Provide supported integration recipes — [Architecture L1211–L1213](ARCHITECTURE.md#L1211-L1213)

### 20. Editor control plane boundary and document API (P0)

- [ ] 20.0 Editor control plane boundary and document API — [Architecture L1215–L1221](ARCHITECTURE.md#L1215-L1221)
  - [ ] 20.1 Disable management surface by default — [Architecture L1223–L1225](ARCHITECTURE.md#L1223-L1225)
  - [ ] 20.2 Confine project and document access — [Architecture L1227–L1229](ARCHITECTURE.md#L1227-L1229)
  - [ ] 20.3 Validate conditional document writes — [Architecture L1231–L1235](ARCHITECTURE.md#L1231-L1235)
  - [ ] 20.4 Validate graph and hook gates — [Architecture L1237–L1239](ARCHITECTURE.md#L1237-L1239)
  - [ ] 20.5 Qualify read-only database browser — [Architecture L1241–L1243](ARCHITECTURE.md#L1241-L1243)
  - [ ] 20.6 Expose capability and error contract — [Architecture L1245–L1247](ARCHITECTURE.md#L1245-L1247)
  - [ ] 20.7 Preserve local project data on failure — [Architecture L1249–L1251](ARCHITECTURE.md#L1249-L1251)
  - [ ] 20.8 Cap Editor database browse response by bytes — [#68](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/68) — [Architecture L1253–L1271](ARCHITECTURE.md#L1253-L1271)
  - [x] 20.9 Document management prefix and opt-in — baseline evidence only — [Architecture L1273–L1277](ARCHITECTURE.md#L1273-L1277)

### 21. Editor account founder roles and sessions (P0)

- [ ] 21.0 Editor account founder roles and sessions — [Architecture L1279–L1285](ARCHITECTURE.md#L1279-L1285)
  - [ ] 21.1 Qualify one-time Founder setup — [Architecture L1287–L1289](ARCHITECTURE.md#L1287-L1289)
  - [ ] 21.2 Keep sessions separate and private — [Architecture L1291–L1293](ARCHITECTURE.md#L1291-L1293)
  - [ ] 21.3 Validate login and credential policy — [Architecture L1295–L1297](ARCHITECTURE.md#L1295-L1297)
  - [ ] 21.4 Enforce rank and delegation — [Architecture L1299–L1301](ARCHITECTURE.md#L1299-L1301)
  - [ ] 21.5 Revoke session on account disable — [Architecture L1303–L1305](ARCHITECTURE.md#L1303-L1305)
  - [ ] 21.6 Document operator recovery and auditing — [Architecture L1307–L1309](ARCHITECTURE.md#L1307-L1309)
  - [x] 21.7 Support Editor session inventory and revocation — [#77](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/77) — [Architecture L1311–L1329](ARCHITECTURE.md#L1311-L1329)
  - [ ] 21.8 Implement Editor credential recovery policy — [#78](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/78) — [Architecture L1331–L1349](ARCHITECTURE.md#L1331-L1349)
  - [ ] 21.9 Bound Editor collaboration login attempt retention — [#79](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/79) — [Architecture L1351–L1369](ARCHITECTURE.md#L1351-L1369)
  - [ ] 21.10 Make Editor membership updates concurrency-safe — [#80](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/80) — [Architecture L1371–L1389](ARCHITECTURE.md#L1371-L1389)

### 22. Collaboration messages notes attachments (P1)

- [ ] 22.0 Collaboration messages notes attachments — [Architecture L1391–L1397](ARCHITECTURE.md#L1391-L1397)
  - [ ] 22.1 Model workspace and membership scope — [Architecture L1399–L1401](ARCHITECTURE.md#L1399-L1401)
  - [ ] 22.2 Qualify message creation and edits — [Architecture L1403–L1405](ARCHITECTURE.md#L1403-L1405)
  - [ ] 22.3 Validate notes and attachment references — [Architecture L1407–L1409](ARCHITECTURE.md#L1407-L1409)
  - [ ] 22.4 Stage attachment upload and download — [Architecture L1411–L1413](ARCHITECTURE.md#L1411-L1413)
  - [ ] 22.5 Define invitation lifecycle — [Architecture L1415–L1417](ARCHITECTURE.md#L1415-L1417)
  - [ ] 22.6 Test concurrent membership and history — [Architecture L1419–L1421](ARCHITECTURE.md#L1419-L1421)
  - [ ] 22.7 Add stable collaboration message pagination — [#81](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/81) — [Architecture L1423–L1441](ARCHITECTURE.md#L1423-L1441)
  - [ ] 22.8 Enforce collaboration storage retention lifecycle — [#82](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/82) — [Architecture L1443–L1461](ARCHITECTURE.md#L1443-L1461)

### 23. Voice video call signaling and privacy (P1)

- [ ] 23.0 Voice video call signaling and privacy — [Architecture L1463–L1469](ARCHITECTURE.md#L1463-L1469)
  - [ ] 23.1 Define call and participant authorization — [Architecture L1471–L1473](ARCHITECTURE.md#L1471-L1473)
  - [ ] 23.2 Keep ticket handling private — [Architecture L1475–L1477](ARCHITECTURE.md#L1475-L1477)
  - [ ] 23.3 Bound signaling messages and state — [Architecture L1479–L1481](ARCHITECTURE.md#L1479-L1481)
  - [ ] 23.4 Validate ICE/TURN configuration — [Architecture L1483–L1485](ARCHITECTURE.md#L1483-L1485)
  - [ ] 23.5 Qualify actual browser contract — [Architecture L1487–L1489](ARCHITECTURE.md#L1487-L1489)
  - [ ] 23.6 Document transport and privacy limits — [Architecture L1491–L1493](ARCHITECTURE.md#L1491-L1493)
  - [ ] 23.7 Expire stale call participants and signaling state — [#83](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/83) — [Architecture L1495–L1513](ARCHITECTURE.md#L1495-L1513)

### 24. Audit observability metrics and readiness (P0)

- [ ] 24.0 Audit observability metrics and readiness — [Architecture L1515–L1521](ARCHITECTURE.md#L1515-L1521)
  - [ ] 24.1 Define liveness readiness and metrics access — [Architecture L1523–L1525](ARCHITECTURE.md#L1523-L1525)
  - [ ] 24.2 Correlate request lifecycle — [Architecture L1527–L1529](ARCHITECTURE.md#L1527-L1529)
  - [ ] 24.3 Bound audit queue and failure policy — [Architecture L1531–L1533](ARCHITECTURE.md#L1531-L1533)
  - [ ] 24.4 Expose latency and error metrics — [Architecture L1535–L1537](ARCHITECTURE.md#L1535-L1537)
  - [ ] 24.5 Qualify health probe isolation — [Architecture L1539–L1541](ARCHITECTURE.md#L1539-L1541)
  - [ ] 24.6 Document observability deployment — [Architecture L1543–L1545](ARCHITECTURE.md#L1543-L1545)
  - [ ] 24.7 Avoid readiness probe amplification — [#50](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/50) — [Architecture L1547–L1565](ARCHITECTURE.md#L1547-L1565)
  - [ ] 24.8 Expose dependency-level readiness policy — [#51](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/51) — [Architecture L1567–L1585](ARCHITECTURE.md#L1567-L1585)
  - [ ] 24.9 Add durable audit delivery mode — [#62](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/62) — [Architecture L1587–L1605](ARCHITECTURE.md#L1587-L1605)
  - [ ] 24.10 Implement audit retention and export controls — [#63](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/63) — [Architecture L1607–L1625](ARCHITECTURE.md#L1607-L1625)
  - [ ] 24.11 Bound Prometheus label growth across app generations — [#84](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/84) — [Architecture L1627–L1645](ARCHITECTURE.md#L1627-L1645)

### 25. CLI developer workflow and doctor (P1)

- [ ] 25.0 CLI developer workflow and doctor — [Architecture L1647–L1653](ARCHITECTURE.md#L1647-L1653)
  - [ ] 25.1 Qualify forge new/init/validate/schema — [Architecture L1655–L1657](ARCHITECTURE.md#L1655-L1657)
  - [ ] 25.2 Validate doctor production contract — [Architecture L1659–L1661](ARCHITECTURE.md#L1659-L1661)
  - [ ] 25.3 Qualify migrate and dev commands — [Architecture L1663–L1665](ARCHITECTURE.md#L1663-L1665)
  - [ ] 25.4 Maintain installed wheel CLI — [Architecture L1667–L1669](ARCHITECTURE.md#L1667-L1669)
  - [ ] 25.5 Provide deterministic templates and docs — [Architecture L1671–L1673](ARCHITECTURE.md#L1671-L1673)
  - [ ] 25.6 Qualify Windows Linux macOS command use — [Architecture L1675–L1677](ARCHITECTURE.md#L1675-L1677)

### 26. TypeScript reference client and shared wire contract (P0)

- [ ] 26.0 TypeScript reference client and shared wire contract — [Architecture L1679–L1685](ARCHITECTURE.md#L1679-L1685)
  - [ ] 26.1 Own canonical API contract on main — [Architecture L1687–L1689](ARCHITECTURE.md#L1687-L1689)
  - [ ] 26.2 Qualify TypeScript client paths/auth — [Architecture L1691–L1693](ARCHITECTURE.md#L1691-L1693)
  - [ ] 26.3 Qualify pagination and batch compatibility — [Architecture L1695–L1697](ARCHITECTURE.md#L1695-L1697)
  - [ ] 26.4 Qualify Editor and Python SDK pairing — [Architecture L1699–L1701](ARCHITECTURE.md#L1699-L1701)
  - [ ] 26.5 Maintain contract fixtures — [Architecture L1703–L1705](ARCHITECTURE.md#L1703-L1705)
  - [ ] 26.6 Document compatibility migration — [Architecture L1707–L1709](ARCHITECTURE.md#L1707-L1709)
  - [ ] 26.7 Verify rolling compatibility of server and clients — [#87](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/87) — [Architecture L1711–L1729](ARCHITECTURE.md#L1711-L1729)
  - [x] 26.8 Document branch contract — baseline evidence only — [Architecture L1731–L1735](ARCHITECTURE.md#L1731-L1735)

### 27. Performance and adaptive resource management (P1)

- [ ] 27.0 Performance and adaptive resource management — [Architecture L1737–L1743](ARCHITECTURE.md#L1737-L1743)
  - [ ] 27.1 Establish real benchmark baseline — [Architecture L1745–L1747](ARCHITECTURE.md#L1745-L1747)
  - [ ] 27.2 Separate I/O and CPU workload — [Architecture L1749–L1751](ARCHITECTURE.md#L1749-L1751)
  - [ ] 27.3 Define lazy project resource activation — [Architecture L1753–L1755](ARCHITECTURE.md#L1753-L1755)
  - [ ] 27.4 Evaluate inactive resource unloading — [Architecture L1757–L1759](ARCHITECTURE.md#L1757-L1759)
  - [ ] 27.5 Choose adaptive strategy by evidence — [Architecture L1761–L1763](ARCHITECTURE.md#L1761-L1763)
  - [ ] 27.6 Bound task and buffer memory — [Architecture L1765–L1767](ARCHITECTURE.md#L1765-L1767)
  - [ ] 27.7 Record regression budget — [Architecture L1769–L1771](ARCHITECTURE.md#L1769-L1771)

### 28. Deployment topology hosting and operations (P0)

- [ ] 28.0 Deployment topology hosting and operations — [Architecture L1773–L1779](ARCHITECTURE.md#L1773-L1779)
  - [ ] 28.1 Qualify native ASGI deployment — [Architecture L1781–L1783](ARCHITECTURE.md#L1781-L1783)
  - [ ] 28.2 Qualify cPanel Passenger WSGI — [Architecture L1785–L1787](ARCHITECTURE.md#L1785-L1787)
  - [ ] 28.3 Qualify OCI container and compose — [Architecture L1789–L1791](ARCHITECTURE.md#L1789-L1791)
  - [ ] 28.4 Qualify Windows service and systemd — [Architecture L1793–L1795](ARCHITECTURE.md#L1793-L1795)
  - [ ] 28.5 Plan multiworker and rolling deployment — [Architecture L1797–L1799](ARCHITECTURE.md#L1797-L1799)
  - [ ] 28.6 Document backup and recovery boundaries — [Architecture L1801–L1803](ARCHITECTURE.md#L1801-L1803)
  - [ ] 28.7 Define supported platform matrix — [Architecture L1805–L1807](ARCHITECTURE.md#L1805-L1807)
  - [x] 28.8 Publish and exercise backup/restore procedures — [#88](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/88) — [Architecture L1809–L1827](ARCHITECTURE.md#L1809-L1827)

### 29. Security threat model and dependency assurance (P0)

- [ ] 29.0 Security threat model and dependency assurance — [Architecture L1829–L1835](ARCHITECTURE.md#L1829-L1835)
  - [ ] 29.1 Maintain threat boundary inventory — [Architecture L1837–L1839](ARCHITECTURE.md#L1837-L1839)
  - [x] 29.2 Resolve current dependency audit failure — [Architecture L1841–L1845](ARCHITECTURE.md#L1841-L1845)
  - [ ] 29.3 Validate dependency provenance — [Architecture L1847–L1849](ARCHITECTURE.md#L1847-L1849)
  - [ ] 29.4 Qualify parser and filesystem hardening — [Architecture L1851–L1853](ARCHITECTURE.md#L1851-L1853)
  - [ ] 29.5 Protect secret lifecycle — [Architecture L1855–L1857](ARCHITECTURE.md#L1855-L1857)
  - [ ] 29.6 Maintain human review and AI disclosure — [Architecture L1859–L1861](ARCHITECTURE.md#L1859-L1861)

### 30. Cross-platform testing failure injection and CI (P0)

- [ ] 30.0 Cross-platform testing failure injection and CI — [Architecture L1863–L1869](ARCHITECTURE.md#L1863-L1869)
  - [ ] 30.1 Qualify Python support matrix — [Architecture L1871–L1873](ARCHITECTURE.md#L1871-L1873)
  - [ ] 30.2 Qualify real dependency integration — [Architecture L1875–L1877](ARCHITECTURE.md#L1875-L1877)
  - [ ] 30.3 Qualify browser calling contract — [Architecture L1879–L1881](ARCHITECTURE.md#L1879-L1881)
  - [ ] 30.4 Maintain critical coverage gates — [Architecture L1883–L1885](ARCHITECTURE.md#L1883-L1885)
  - [ ] 30.5 Verify source ownership and manifest — [Architecture L1887–L1889](ARCHITECTURE.md#L1887-L1889)
  - [ ] 30.6 Preserve current baseline distinctions — [Architecture L1891–L1893](ARCHITECTURE.md#L1891-L1893)
  - [ ] 30.7 Test regression branches without merging — [Architecture L1895–L1897](ARCHITECTURE.md#L1895-L1897)
  - [ ] 30.8 Add full dependency failure-injection release gate — [#89](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/89) — [Architecture L1899–L1917](ARCHITECTURE.md#L1899-L1917)
  - [x] 30.9 Record historical platform and CodeQL runs — baseline evidence only — [Architecture L1919–L1923](ARCHITECTURE.md#L1919-L1923)

### 31. Release provenance component suite and package storage (P0)

- [ ] 31.0 Release provenance component suite and package storage — [Architecture L1925–L1931](ARCHITECTURE.md#L1925-L1931)
  - [ ] 31.1 Document existing release suite — [Architecture L1933–L1935](ARCHITECTURE.md#L1933-L1935)
  - [ ] 31.2 Validate exact-candidate release gates — [Architecture L1937–L1939](ARCHITECTURE.md#L1937-L1939)
  - [ ] 31.3 Preserve component isolation — [Architecture L1941–L1943](ARCHITECTURE.md#L1941-L1943)
  - [ ] 31.4 Verify independent artifact inventory — [Architecture L1945–L1947](ARCHITECTURE.md#L1945-L1947)
  - [ ] 31.5 Qualify hybrid distribution proposal — [Architecture L1949–L1951](ARCHITECTURE.md#L1949-L1951)
  - [ ] 31.6 Optimize package hosting safely — [Architecture L1953–L1955](ARCHITECTURE.md#L1953-L1955)
  - [ ] 31.7 Preserve actual license terms — [Architecture L1957–L1959](ARCHITECTURE.md#L1957-L1959)
  - [ ] 31.8 Separate release and deployment — [Architecture L1961–L1963](ARCHITECTURE.md#L1961-L1963)
  - [ ] 31.9 Enforce release artifact provenance — [#86](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/86) — [Architecture L1965–L1983](ARCHITECTURE.md#L1965-L1983)
  - [x] 31.10 Record release and license metadata — baseline evidence only — [Architecture L1985–L1989](ARCHITECTURE.md#L1985-L1989)

### 32. Future primitives and architecture governance (P2)

- [ ] 32.0 Future primitives and architecture governance — [Architecture L1991–L1997](ARCHITECTURE.md#L1991-L1997)
  - [ ] 32.1 Maintain stable requirement IDs — [Architecture L1999–L2001](ARCHITECTURE.md#L1999-L2001)
  - [ ] 32.2 Keep product boundaries explicit — [Architecture L2003–L2005](ARCHITECTURE.md#L2003-L2005)
  - [ ] 32.3 Evaluate richer migration tooling — [Architecture L2007–L2009](ARCHITECTURE.md#L2007-L2009)
  - [ ] 32.4 Evaluate generated SDK and OpenAPI tooling — [Architecture L2011–L2013](ARCHITECTURE.md#L2011-L2013)
  - [ ] 32.5 Evaluate durable broker and object store — [Architecture L2015–L2017](ARCHITECTURE.md#L2015-L2017)
  - [ ] 32.6 Define v1 readiness without commitment — [Architecture L2019–L2021](ARCHITECTURE.md#L2019-L2021)
  - [ ] 32.7 Record evidence and decisions — [Architecture L2023–L2025](ARCHITECTURE.md#L2023-L2025)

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

## Integration history and dependencies

The shared-table and startup rollback work from #202 and #204 is tracked in 5.8 and 2.8. Dependency changes #207 and #208 landed through #210 (b774300). #206 updated the CodeQL pins again (7ad4255). #212 updated the TypeScript compiler (90a837f).

Review Docker support under 28 and 30 before adopting #33. Check the publisher and rollback requirements in 31.5 before adopting #211. SDK response limits belong to the python-library roadmap, section 6.7.

## Evidence maintenance

Update relevant specialized docs, contract fixtures and exact ranges, regenerate manifest. Record GPT-6.2 material documentation assistance; maintainer human review and actual tests pending. No issue/PR/release action implied.
