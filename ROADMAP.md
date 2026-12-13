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
  - [ ] 1.5 Bound configuration ingestion — [Architecture L65–L67](ARCHITECTURE.md#L65-L67)
  - [ ] 1.6 Validate names and route collisions — [Architecture L69–L71](ARCHITECTURE.md#L69-L71)
  - [ ] 1.7 Keep JSON declarative — [Architecture L73–L75](ARCHITECTURE.md#L73-L75)
  - [ ] 1.8 Maintain generated schemas — [Architecture L77–L79](ARCHITECTURE.md#L77-L79)
  - [ ] 1.9 Version and migrate configuration — [Architecture L81–L83](ARCHITECTURE.md#L81-L83)
  - [ ] 1.10 Provide configuration provenance for merged values — [#72](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/72) — [Architecture L85–L103](ARCHITECTURE.md#L85-L103)
  - [x] 1.11 Document current config limits — baseline evidence only — [Architecture L105–L109](ARCHITECTURE.md#L105-L109)

### 2. Runtime ownership and startup rollback (P0)

- [ ] 2.0 Runtime ownership and startup rollback — [Architecture L111–L117](ARCHITECTURE.md#L111-L117)
  - [ ] 2.1 Account for each allocated service — [Architecture L119–L121](ARCHITECTURE.md#L119-L121)
  - [ ] 2.2 Rollback second-service failure — [Architecture L123–L125](ARCHITECTURE.md#L123-L125)
  - [ ] 2.3 Separate process and project resources — [Architecture L127–L129](ARCHITECTURE.md#L127-L129)
  - [ ] 2.4 Guard startup cancellation — [Architecture L131–L133](ARCHITECTURE.md#L131-L133)
  - [ ] 2.5 Define capability readiness — [Architecture L135–L137](ARCHITECTURE.md#L135-L137)
  - [ ] 2.6 Bound shutdown and disposal — [Architecture L139–L141](ARCHITECTURE.md#L139-L141)
  - [ ] 2.7 Qualify WSGI/ASGI behavior — [Architecture L143–L145](ARCHITECTURE.md#L143-L145)
  - [ ] 2.8 Isolate project startup failure from cancellation cleanup — [#67](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/67) — [Architecture L147–L165](ARCHITECTURE.md#L147-L165)
  - [x] 2.9 Document service ownership — baseline evidence only — [Architecture L167–L171](ARCHITECTURE.md#L167-L171)

### 3. Write consistency and idempotency (P0)

- [ ] 3.0 Write consistency and idempotency — [Architecture L173–L179](ARCHITECTURE.md#L173-L179)
  - [ ] 3.1 Repeat protected operation once — [Architecture L181–L183](ARCHITECTURE.md#L181-L183)
  - [ ] 3.2 Rollback before commit — [Architecture L185–L187](ARCHITECTURE.md#L185-L187)
  - [ ] 3.3 Keep ledger in business transaction — [Architecture L189–L191](ARCHITECTURE.md#L189-L191)
  - [ ] 3.4 Reject mismatched key reuse — [Architecture L193–L195](ARCHITECTURE.md#L193-L195)
  - [ ] 3.5 Document replay eligibility per operation — [Architecture L197–L199](ARCHITECTURE.md#L197-L199)
  - [ ] 3.6 Define batch atomicity — [Architecture L201–L203](ARCHITECTURE.md#L201-L203)
  - [ ] 3.7 Define uncertainty after lost response — [Architecture L205–L207](ARCHITECTURE.md#L205-L207)
  - [ ] 3.8 Design durable outbox recipes — [Architecture L209–L211](ARCHITECTURE.md#L209-L211)
  - [x] 3.9 Document same-transaction ledger — baseline evidence only — [Architecture L213–L217](ARCHITECTURE.md#L213-L217)

### 4. Application generations and live reload (P0)

- [ ] 4.0 Application generations and live reload — [Architecture L219–L225](ARCHITECTURE.md#L219-L225)
  - [ ] 4.1 Document current live app boundary — [Architecture L227–L229](ARCHITECTURE.md#L227-L229)
  - [ ] 4.2 Build candidate before atomic switch — [Architecture L231–L233](ARCHITECTURE.md#L231-L233)
  - [ ] 4.3 Track requests by generation — [Architecture L235–L237](ARCHITECTURE.md#L235-L237)
  - [ ] 4.4 Separate reload triggers — [Architecture L239–L241](ARCHITECTURE.md#L239-L241)
  - [ ] 4.5 Qualify add disable remove and rollback — [Architecture L243–L245](ARCHITECTURE.md#L243-L245)
  - [ ] 4.6 Keep reload resource use bounded — [Architecture L247–L249](ARCHITECTURE.md#L247-L249)
  - [ ] 4.7 Reload transient failures need bounded retry — [#39](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/39) — [Architecture L251–L269](ARCHITECTURE.md#L251-L269)
  - [ ] 4.8 Bound retired-generation drain time — [#40](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/40) — [Architecture L271–L289](ARCHITECTURE.md#L271-L289)
  - [ ] 4.9 Recover from retired-generation disposal errors — [#41](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/41) — [Architecture L291–L309](ARCHITECTURE.md#L291-L309)
  - [ ] 4.10 Coordinate configuration generations across workers — [#42](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/42) — [Architecture L311–L329](ARCHITECTURE.md#L311-L329)

### 5. SQL engine registry and pool lifecycle (P0)

- [ ] 5.0 SQL engine registry and pool lifecycle — [Architecture L331–L337](ARCHITECTURE.md#L331-L337)
  - [ ] 5.1 Validate database alias ownership — [Architecture L339–L341](ARCHITECTURE.md#L339-L341)
  - [ ] 5.2 Preserve transactional registry startup — [Architecture L343–L345](ARCHITECTURE.md#L343-L345)
  - [ ] 5.3 Qualify SQLite PostgreSQL and MySQL — [Architecture L347–L349](ARCHITECTURE.md#L347-L349)
  - [ ] 5.4 Bound pool and operation lifetime — [Architecture L351–L353](ARCHITECTURE.md#L351-L353)
  - [ ] 5.5 Keep credentials secret — [Architecture L355–L357](ARCHITECTURE.md#L355-L357)
  - [ ] 5.6 Validate identifiers and parameter binding — [Architecture L359–L361](ARCHITECTURE.md#L359-L361)
  - [ ] 5.7 Validate reflected primary key and cursor semantics — [#44](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/44) — [Architecture L363–L381](ARCHITECTURE.md#L363-L381)
  - [ ] 5.8 Reject conflicting declarations for shared SQL tables — [#45](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/45) — [Architecture L383–L401](ARCHITECTURE.md#L383-L401)
  - [ ] 5.9 Provide database pool saturation telemetry — [#85](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/85) — [Architecture L403–L421](ARCHITECTURE.md#L403-L421)

### 6. Schema lifecycle and migrations (P0)

- [ ] 6.0 Schema lifecycle and migrations — [Architecture L423–L429](ARCHITECTURE.md#L423-L429)
  - [ ] 6.1 Separate create validate and migration authority — [Architecture L431–L433](ARCHITECTURE.md#L431-L433)
  - [ ] 6.2 Reflect actual schema — [Architecture L435–L437](ARCHITECTURE.md#L435-L437)
  - [ ] 6.3 Plan migration before execution — [Architecture L439–L441](ARCHITECTURE.md#L439-L441)
  - [ ] 6.4 Verify internal metadata migrations — [Architecture L443–L445](ARCHITECTURE.md#L443-L445)
  - [ ] 6.5 Handle shared database schema drift — [Architecture L447–L449](ARCHITECTURE.md#L447-L449)
  - [ ] 6.6 Qualify deploy and rollback — [Architecture L451–L453](ARCHITECTURE.md#L451-L453)
  - [ ] 6.7 Plan and verify database schema drift — [#46](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/46) — [Architecture L455–L473](ARCHITECTURE.md#L455-L473)

### 7. CRUD resource and query semantics (P0)

- [ ] 7.0 CRUD resource and query semantics — [Architecture L475–L481](ARCHITECTURE.md#L475-L481)
  - [ ] 7.1 Bind resources to declared tables — [Architecture L483–L485](ARCHITECTURE.md#L483-L485)
  - [ ] 7.2 Validate create and patch payloads — [Architecture L487–L489](ARCHITECTURE.md#L487-L489)
  - [ ] 7.3 Enforce row ownership and tenant policy — [Architecture L491–L493](ARCHITECTURE.md#L491-L493)
  - [ ] 7.4 Define deterministic filter and sort — [Architecture L495–L497](ARCHITECTURE.md#L495-L497)
  - [ ] 7.5 Define offset and cursor pagination — [Architecture L499–L501](ARCHITECTURE.md#L499-L501)
  - [ ] 7.6 Qualify missing/conflict outcomes — [Architecture L503–L505](ARCHITECTURE.md#L503-L505)
  - [ ] 7.7 Verify bulk and read consistency — [Architecture L507–L509](ARCHITECTURE.md#L507-L509)

### 8. MongoDB resource contract (P0)

- [ ] 8.0 MongoDB resource contract — [Architecture L511–L517](ARCHITECTURE.md#L511-L517)
  - [ ] 8.1 Define configured collection scope — [Architecture L519–L521](ARCHITECTURE.md#L519-L521)
  - [ ] 8.2 Preserve BSON and JSON contract — [Architecture L523–L525](ARCHITECTURE.md#L523-L525)
  - [ ] 8.3 Validate Mongo CRUD authorization — [Architecture L527–L529](ARCHITECTURE.md#L527-L529)
  - [ ] 8.4 Verify Mongo lifecycle and cancellation — [Architecture L531–L533](ARCHITECTURE.md#L531-L533)
  - [ ] 8.5 Document transaction and consistency limits — [Architecture L535–L537](ARCHITECTURE.md#L535-L537)
  - [ ] 8.6 Validate Mongo resource indexes before serving traffic — [#54](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/54) — [Architecture L539–L557](ARCHITECTURE.md#L539-L557)
  - [ ] 8.7 Bound Mongo deep-offset query cost — [#55](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/55) — [Architecture L559–L577](ARCHITECTURE.md#L559-L577)
  - [ ] 8.8 Define Mongo BSON type fidelity — [#56](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/56) — [Architecture L579–L597](ARCHITECTURE.md#L579-L597)
  - [ ] 8.9 Verify Mongo identifier ambiguity — [#57](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/57) — [Architecture L599–L617](ARCHITECTURE.md#L599-L617)
  - [ ] 8.10 Enforce Mongo operation deadlines independently of request timeout — [#58](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/58) — [Architecture L619–L637](ARCHITECTURE.md#L619-L637)

### 9. Named operations RPC and domain packs (P0)

- [ ] 9.0 Named operations RPC and domain packs — [Architecture L639–L645](ARCHITECTURE.md#L639-L645)
  - [ ] 9.1 Validate named operation contract — [Architecture L647–L649](ARCHITECTURE.md#L647-L649)
  - [ ] 9.2 Separate read and write operation effects — [Architecture L651–L653](ARCHITECTURE.md#L651-L653)
  - [ ] 9.3 Qualify multi-statement SQL transaction — [Architecture L655–L657](ARCHITECTURE.md#L655-L657)
  - [ ] 9.4 Validate result shape and bytes — [Architecture L659–L661](ARCHITECTURE.md#L659-L661)
  - [ ] 9.5 Keep domain packs composable — [Architecture L663–L665](ARCHITECTURE.md#L663-L665)
  - [ ] 9.6 Test custom logic failure mapping — [Architecture L667–L669](ARCHITECTURE.md#L667-L669)

### 10. Authentication JWT JWKS and credential delegation (P0)

- [ ] 10.0 Authentication JWT JWKS and credential delegation — [Architecture L671–L677](ARCHITECTURE.md#L671-L677)
  - [ ] 10.1 Separate credential domains — [Architecture L679–L681](ARCHITECTURE.md#L679-L681)
  - [ ] 10.2 Verify API key issuance storage — [Architecture L683–L685](ARCHITECTURE.md#L683-L685)
  - [ ] 10.3 Validate JWT issuer audience and algorithms — [Architecture L687–L689](ARCHITECTURE.md#L687-L689)
  - [ ] 10.4 Bound external JWKS access — [Architecture L691–L693](ARCHITECTURE.md#L691-L693)
  - [ ] 10.5 Qualify Supabase integration — [Architecture L695–L697](ARCHITECTURE.md#L695-L697)
  - [ ] 10.6 Separate operator and readiness credentials — [Architecture L699–L701](ARCHITECTURE.md#L699-L701)
  - [ ] 10.7 Validate auth cache identity — [Architecture L703–L705](ARCHITECTURE.md#L703-L705)
  - [ ] 10.8 Propagate API-key revocation across workers — [#53](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/53) — [Architecture L707–L725](ARCHITECTURE.md#L707-L725)
  - [ ] 10.9 Define bounded JWKS refresh under key rotation — [#74](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/74) — [Architecture L727–L745](ARCHITECTURE.md#L727-L745)
  - [ ] 10.10 Define JWT clock skew and maximum token lifetime — [#75](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/75) — [Architecture L747–L765](ARCHITECTURE.md#L747-L765)
  - [ ] 10.11 Bound API-key management listing — [#76](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/76) — [Architecture L767–L785](ARCHITECTURE.md#L767-L785)

### 11. Authorization RBAC row ownership and tenants (P0)

- [ ] 11.0 Authorization RBAC row ownership and tenants — [Architecture L787–L793](ARCHITECTURE.md#L787-L793)
  - [ ] 11.1 Enforce deny by default — [Architecture L795–L797](ARCHITECTURE.md#L795-L797)
  - [ ] 11.2 Qualify resource/operation permissions — [Architecture L799–L801](ARCHITECTURE.md#L799-L801)
  - [ ] 11.3 Validate role inheritance — [Architecture L803–L805](ARCHITECTURE.md#L803-L805)
  - [ ] 11.4 Isolate tenant and application data — [Architecture L807–L809](ARCHITECTURE.md#L807-L809)
  - [ ] 11.5 Apply delegated access bounds — [Architecture L811–L813](ARCHITECTURE.md#L811-L813)
  - [ ] 11.6 Verify authorization under concurrent changes — [Architecture L815–L817](ARCHITECTURE.md#L815-L817)

### 12. Rate limits concurrency and memory admission (P0)

- [ ] 12.0 Rate limits concurrency and memory admission — [Architecture L819–L825](ARCHITECTURE.md#L819-L825)
  - [ ] 12.1 Bound rate limiter cardinality — [Architecture L827–L829](ARCHITECTURE.md#L827-L829)
  - [ ] 12.2 Define distributed and local policy — [Architecture L831–L833](ARCHITECTURE.md#L831-L833)
  - [ ] 12.3 Bound pending admission queue — [Architecture L835–L837](ARCHITECTURE.md#L835-L837)
  - [ ] 12.4 Qualify request memory admission — [Architecture L839–L841](ARCHITECTURE.md#L839-L841)
  - [ ] 12.5 Expose overload semantics — [Architecture L843–L845](ARCHITECTURE.md#L843-L845)
  - [ ] 12.6 Benchmark high-RPS workloads — [Architecture L847–L849](ARCHITECTURE.md#L847-L849)
  - [ ] 12.7 Separate overflow limiter policy buckets — [#47](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/47) — [Architecture L851–L869](ARCHITECTURE.md#L851-L869)
  - [ ] 12.8 Ensure distributed rate limit behavior through Redis outages — [#49](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/49) — [Architecture L871–L889](ARCHITECTURE.md#L871-L889)

### 13. Cache invalidation and shared state (P0)

- [ ] 13.0 Cache invalidation and shared state — [Architecture L891–L897](ARCHITECTURE.md#L891-L897)
  - [ ] 13.1 Define cache ownership and keys — [Architecture L899–L901](ARCHITECTURE.md#L899-L901)
  - [ ] 13.2 Validate TTL and size budgets — [Architecture L903–L905](ARCHITECTURE.md#L903-L905)
  - [ ] 13.3 Invalidate after committed effects — [Architecture L907–L909](ARCHITECTURE.md#L907-L909)
  - [ ] 13.4 Qualify cache failure and reconnect — [Architecture L911–L913](ARCHITECTURE.md#L911-L913)
  - [ ] 13.5 Prevent stampede where justified — [Architecture L915–L917](ARCHITECTURE.md#L915-L917)
  - [ ] 13.6 Measure cache benefit — [Architecture L919–L921](ARCHITECTURE.md#L919-L921)

### 14. HTTP framing request and response contracts (P0)

- [ ] 14.0 HTTP framing request and response contracts — [Architecture L923–L929](ARCHITECTURE.md#L923-L929)
  - [ ] 14.1 Validate request framing — [Architecture L931–L933](ARCHITECTURE.md#L931-L933)
  - [ ] 14.2 Bound decoded request body — [Architecture L935–L937](ARCHITECTURE.md#L935-L937)
  - [ ] 14.3 Define response envelope — [Architecture L939–L941](ARCHITECTURE.md#L939-L941)
  - [ ] 14.4 Bound response bytes and rows — [Architecture L943–L945](ARCHITECTURE.md#L943-L945)
  - [ ] 14.5 Define deadline before headers — [Architecture L947–L949](ARCHITECTURE.md#L947-L949)
  - [ ] 14.6 Qualify error middleware — [Architecture L951–L953](ARCHITECTURE.md#L951-L953)
  - [ ] 14.7 Validate HTTP methods and semantics — [Architecture L955–L957](ARCHITECTURE.md#L955-L957)
  - [ ] 14.8 Harden timeout semantics after response headers — [#60](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/60) — [Architecture L959–L977](ARCHITECTURE.md#L959-L977)

### 15. Reverse proxy TLS hosts and network trust (P0)

- [ ] 15.0 Reverse proxy TLS hosts and network trust — [Architecture L979–L985](ARCHITECTURE.md#L979-L985)
  - [ ] 15.1 Honor forwarded headers only from trusted peer — [Architecture L987–L989](ARCHITECTURE.md#L987-L989)
  - [ ] 15.2 Validate host and TLS policy — [Architecture L991–L993](ARCHITECTURE.md#L991-L993)
  - [ ] 15.3 Constrain CORS origins — [Architecture L995–L997](ARCHITECTURE.md#L995-L997)
  - [ ] 15.4 Qualify reverse proxy deployment — [Architecture L999–L1001](ARCHITECTURE.md#L999-L1001)
  - [ ] 15.5 Keep production defaults safe — [Architecture L1003–L1005](ARCHITECTURE.md#L1003-L1005)
  - [ ] 15.6 Document TLS termination boundaries — [Architecture L1007–L1009](ARCHITECTURE.md#L1007-L1009)

### 16. Outbound HTTP gateway and data sources (P0)

- [ ] 16.0 Outbound HTTP gateway and data sources — [Architecture L1011–L1017](ARCHITECTURE.md#L1011-L1017)
  - [ ] 16.1 Validate configured outbound destinations — [Architecture L1019–L1021](ARCHITECTURE.md#L1019-L1021)
  - [ ] 16.2 Protect redirect and DNS rebinding boundaries — [Architecture L1023–L1025](ARCHITECTURE.md#L1023-L1025)
  - [ ] 16.3 Bound outbound pools and bodies — [Architecture L1027–L1029](ARCHITECTURE.md#L1027-L1029)
  - [ ] 16.4 Define credential delegation — [Architecture L1031–L1033](ARCHITECTURE.md#L1031-L1033)
  - [ ] 16.5 Classify dependency failure — [Architecture L1035–L1037](ARCHITECTURE.md#L1035-L1037)
  - [ ] 16.6 Validate datasource response mapping — [Architecture L1039–L1041](ARCHITECTURE.md#L1039-L1041)
  - [ ] 16.7 Qualify gateway integration — [Architecture L1043–L1045](ARCHITECTURE.md#L1043-L1045)

### 17. Realtime channels event hubs and backpressure (P0)

- [ ] 17.0 Realtime channels event hubs and backpressure — [Architecture L1047–L1053](ARCHITECTURE.md#L1047-L1053)
  - [ ] 17.1 Authorize subscriptions and publishes — [Architecture L1055–L1057](ARCHITECTURE.md#L1055-L1057)
  - [ ] 17.2 Bound subscriber queues — [Architecture L1059–L1061](ARCHITECTURE.md#L1059-L1061)
  - [ ] 17.3 Define delivery semantics — [Architecture L1063–L1065](ARCHITECTURE.md#L1063-L1065)
  - [ ] 17.4 Qualify WebSocket/SSE lifecycle — [Architecture L1067–L1069](ARCHITECTURE.md#L1067-L1069)
  - [ ] 17.5 Separate event from transaction commit — [Architecture L1071–L1073](ARCHITECTURE.md#L1071-L1073)
  - [ ] 17.6 Test fanout under load — [Architecture L1075–L1077](ARCHITECTURE.md#L1075-L1077)
  - [ ] 17.7 Expose realtime delivery gaps to clients — [#64](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/64) — [Architecture L1079–L1097](ARCHITECTURE.md#L1079-L1097)
  - [ ] 17.8 Retire unused Redis event listeners — [#65](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/65) — [Architecture L1099–L1117](ARCHITECTURE.md#L1099-L1117)
  - [ ] 17.9 Bound realtime transport send duration — [#66](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/66) — [Architecture L1119–L1137](ARCHITECTURE.md#L1119-L1137)

### 18. Media upload storage and consistency (P0)

- [ ] 18.0 Media upload storage and consistency — [Architecture L1139–L1145](ARCHITECTURE.md#L1139-L1145)
  - [ ] 18.1 Validate upload content and size — [Architecture L1147–L1149](ARCHITECTURE.md#L1147-L1149)
  - [ ] 18.2 Confine media paths — [Architecture L1151–L1153](ARCHITECTURE.md#L1151-L1153)
  - [ ] 18.3 Stage upload and metadata transaction — [Architecture L1155–L1157](ARCHITECTURE.md#L1155-L1157)
  - [ ] 18.4 Enforce access and quotas — [Architecture L1159–L1161](ARCHITECTURE.md#L1159-L1161)
  - [ ] 18.5 Bound download and range behavior — [Architecture L1163–L1165](ARCHITECTURE.md#L1163-L1165)
  - [ ] 18.6 Define deletion and orphan recovery — [Architecture L1167–L1169](ARCHITECTURE.md#L1167-L1169)
  - [ ] 18.7 Evaluate object storage adapters — [Architecture L1171–L1173](ARCHITECTURE.md#L1171-L1173)

### 19. Hooks plugins and custom code trust (P0)

- [ ] 19.0 Hooks plugins and custom code trust — [Architecture L1175–L1181](ARCHITECTURE.md#L1175-L1181)
  - [ ] 19.1 Keep hooks trusted and explicit — [Architecture L1183–L1185](ARCHITECTURE.md#L1183-L1185)
  - [ ] 19.2 Define hook lifecycle and context — [Architecture L1187–L1189](ARCHITECTURE.md#L1187-L1189)
  - [ ] 19.3 Separate hook restart from JSON reload — [Architecture L1191–L1193](ARCHITECTURE.md#L1191-L1193)
  - [ ] 19.4 Bound custom work and error handling — [Architecture L1195–L1197](ARCHITECTURE.md#L1195-L1197)
  - [ ] 19.5 Define plugin compatibility metadata — [Architecture L1199–L1201](ARCHITECTURE.md#L1199-L1201)
  - [ ] 19.6 Provide supported integration recipes — [Architecture L1203–L1205](ARCHITECTURE.md#L1203-L1205)

### 20. Editor control plane boundary and document API (P0)

- [ ] 20.0 Editor control plane boundary and document API — [Architecture L1207–L1213](ARCHITECTURE.md#L1207-L1213)
  - [ ] 20.1 Disable management surface by default — [Architecture L1215–L1217](ARCHITECTURE.md#L1215-L1217)
  - [ ] 20.2 Confine project and document access — [Architecture L1219–L1221](ARCHITECTURE.md#L1219-L1221)
  - [ ] 20.3 Validate conditional document writes — [Architecture L1223–L1225](ARCHITECTURE.md#L1223-L1225)
  - [ ] 20.4 Validate graph and hook gates — [Architecture L1227–L1229](ARCHITECTURE.md#L1227-L1229)
  - [ ] 20.5 Qualify read-only database browser — [Architecture L1231–L1233](ARCHITECTURE.md#L1231-L1233)
  - [ ] 20.6 Expose capability and error contract — [Architecture L1235–L1237](ARCHITECTURE.md#L1235-L1237)
  - [ ] 20.7 Preserve local project data on failure — [Architecture L1239–L1241](ARCHITECTURE.md#L1239-L1241)
  - [ ] 20.8 Cap Editor database browse response by bytes — [#68](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/68) — [Architecture L1243–L1261](ARCHITECTURE.md#L1243-L1261)
  - [x] 20.9 Document management prefix and opt-in — baseline evidence only — [Architecture L1263–L1267](ARCHITECTURE.md#L1263-L1267)

### 21. Editor account founder roles and sessions (P0)

- [ ] 21.0 Editor account founder roles and sessions — [Architecture L1269–L1275](ARCHITECTURE.md#L1269-L1275)
  - [ ] 21.1 Qualify one-time Founder setup — [Architecture L1277–L1279](ARCHITECTURE.md#L1277-L1279)
  - [ ] 21.2 Keep sessions separate and private — [Architecture L1281–L1283](ARCHITECTURE.md#L1281-L1283)
  - [ ] 21.3 Validate login and credential policy — [Architecture L1285–L1287](ARCHITECTURE.md#L1285-L1287)
  - [ ] 21.4 Enforce rank and delegation — [Architecture L1289–L1291](ARCHITECTURE.md#L1289-L1291)
  - [ ] 21.5 Revoke session on account disable — [Architecture L1293–L1295](ARCHITECTURE.md#L1293-L1295)
  - [ ] 21.6 Document operator recovery and auditing — [Architecture L1297–L1299](ARCHITECTURE.md#L1297-L1299)
  - [ ] 21.7 Support Editor session inventory and revocation — [#77](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/77) — [Architecture L1301–L1319](ARCHITECTURE.md#L1301-L1319)
  - [ ] 21.8 Implement Editor credential recovery policy — [#78](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/78) — [Architecture L1321–L1339](ARCHITECTURE.md#L1321-L1339)
  - [ ] 21.9 Bound Editor collaboration login attempt retention — [#79](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/79) — [Architecture L1341–L1359](ARCHITECTURE.md#L1341-L1359)
  - [ ] 21.10 Make Editor membership updates concurrency-safe — [#80](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/80) — [Architecture L1361–L1379](ARCHITECTURE.md#L1361-L1379)

### 22. Collaboration messages notes attachments (P1)

- [ ] 22.0 Collaboration messages notes attachments — [Architecture L1381–L1387](ARCHITECTURE.md#L1381-L1387)
  - [ ] 22.1 Model workspace and membership scope — [Architecture L1389–L1391](ARCHITECTURE.md#L1389-L1391)
  - [ ] 22.2 Qualify message creation and edits — [Architecture L1393–L1395](ARCHITECTURE.md#L1393-L1395)
  - [ ] 22.3 Validate notes and attachment references — [Architecture L1397–L1399](ARCHITECTURE.md#L1397-L1399)
  - [ ] 22.4 Stage attachment upload and download — [Architecture L1401–L1403](ARCHITECTURE.md#L1401-L1403)
  - [ ] 22.5 Define invitation lifecycle — [Architecture L1405–L1407](ARCHITECTURE.md#L1405-L1407)
  - [ ] 22.6 Test concurrent membership and history — [Architecture L1409–L1411](ARCHITECTURE.md#L1409-L1411)
  - [ ] 22.7 Add stable collaboration message pagination — [#81](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/81) — [Architecture L1413–L1431](ARCHITECTURE.md#L1413-L1431)
  - [ ] 22.8 Enforce collaboration storage retention lifecycle — [#82](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/82) — [Architecture L1433–L1451](ARCHITECTURE.md#L1433-L1451)

### 23. Voice video call signaling and privacy (P1)

- [ ] 23.0 Voice video call signaling and privacy — [Architecture L1453–L1459](ARCHITECTURE.md#L1453-L1459)
  - [ ] 23.1 Define call and participant authorization — [Architecture L1461–L1463](ARCHITECTURE.md#L1461-L1463)
  - [ ] 23.2 Keep ticket handling private — [Architecture L1465–L1467](ARCHITECTURE.md#L1465-L1467)
  - [ ] 23.3 Bound signaling messages and state — [Architecture L1469–L1471](ARCHITECTURE.md#L1469-L1471)
  - [ ] 23.4 Validate ICE/TURN configuration — [Architecture L1473–L1475](ARCHITECTURE.md#L1473-L1475)
  - [ ] 23.5 Qualify actual browser contract — [Architecture L1477–L1479](ARCHITECTURE.md#L1477-L1479)
  - [ ] 23.6 Document transport and privacy limits — [Architecture L1481–L1483](ARCHITECTURE.md#L1481-L1483)
  - [ ] 23.7 Expire stale call participants and signaling state — [#83](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/83) — [Architecture L1485–L1503](ARCHITECTURE.md#L1485-L1503)

### 24. Audit observability metrics and readiness (P0)

- [ ] 24.0 Audit observability metrics and readiness — [Architecture L1505–L1511](ARCHITECTURE.md#L1505-L1511)
  - [ ] 24.1 Define liveness readiness and metrics access — [Architecture L1513–L1515](ARCHITECTURE.md#L1513-L1515)
  - [ ] 24.2 Correlate request lifecycle — [Architecture L1517–L1519](ARCHITECTURE.md#L1517-L1519)
  - [ ] 24.3 Bound audit queue and failure policy — [Architecture L1521–L1523](ARCHITECTURE.md#L1521-L1523)
  - [ ] 24.4 Expose latency and error metrics — [Architecture L1525–L1527](ARCHITECTURE.md#L1525-L1527)
  - [ ] 24.5 Qualify health probe isolation — [Architecture L1529–L1531](ARCHITECTURE.md#L1529-L1531)
  - [ ] 24.6 Document observability deployment — [Architecture L1533–L1535](ARCHITECTURE.md#L1533-L1535)
  - [ ] 24.7 Avoid readiness probe amplification — [#50](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/50) — [Architecture L1537–L1555](ARCHITECTURE.md#L1537-L1555)
  - [ ] 24.8 Expose dependency-level readiness policy — [#51](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/51) — [Architecture L1557–L1575](ARCHITECTURE.md#L1557-L1575)
  - [ ] 24.9 Add durable audit delivery mode — [#62](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/62) — [Architecture L1577–L1595](ARCHITECTURE.md#L1577-L1595)
  - [ ] 24.10 Implement audit retention and export controls — [#63](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/63) — [Architecture L1597–L1615](ARCHITECTURE.md#L1597-L1615)
  - [ ] 24.11 Bound Prometheus label growth across app generations — [#84](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/84) — [Architecture L1617–L1635](ARCHITECTURE.md#L1617-L1635)

### 25. CLI developer workflow and doctor (P1)

- [ ] 25.0 CLI developer workflow and doctor — [Architecture L1637–L1643](ARCHITECTURE.md#L1637-L1643)
  - [ ] 25.1 Qualify forge new/init/validate/schema — [Architecture L1645–L1647](ARCHITECTURE.md#L1645-L1647)
  - [ ] 25.2 Validate doctor production contract — [Architecture L1649–L1651](ARCHITECTURE.md#L1649-L1651)
  - [ ] 25.3 Qualify migrate and dev commands — [Architecture L1653–L1655](ARCHITECTURE.md#L1653-L1655)
  - [ ] 25.4 Maintain installed wheel CLI — [Architecture L1657–L1659](ARCHITECTURE.md#L1657-L1659)
  - [ ] 25.5 Provide deterministic templates and docs — [Architecture L1661–L1663](ARCHITECTURE.md#L1661-L1663)
  - [ ] 25.6 Qualify Windows Linux macOS command use — [Architecture L1665–L1667](ARCHITECTURE.md#L1665-L1667)

### 26. TypeScript reference client and shared wire contract (P0)

- [ ] 26.0 TypeScript reference client and shared wire contract — [Architecture L1669–L1675](ARCHITECTURE.md#L1669-L1675)
  - [ ] 26.1 Own canonical API contract on main — [Architecture L1677–L1679](ARCHITECTURE.md#L1677-L1679)
  - [ ] 26.2 Qualify TypeScript client paths/auth — [Architecture L1681–L1683](ARCHITECTURE.md#L1681-L1683)
  - [ ] 26.3 Qualify pagination and batch compatibility — [Architecture L1685–L1687](ARCHITECTURE.md#L1685-L1687)
  - [ ] 26.4 Qualify Editor and Python SDK pairing — [Architecture L1689–L1691](ARCHITECTURE.md#L1689-L1691)
  - [ ] 26.5 Maintain contract fixtures — [Architecture L1693–L1695](ARCHITECTURE.md#L1693-L1695)
  - [ ] 26.6 Document compatibility migration — [Architecture L1697–L1699](ARCHITECTURE.md#L1697-L1699)
  - [ ] 26.7 Verify rolling compatibility of server and clients — [#87](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/87) — [Architecture L1701–L1719](ARCHITECTURE.md#L1701-L1719)
  - [x] 26.8 Document branch contract — baseline evidence only — [Architecture L1721–L1725](ARCHITECTURE.md#L1721-L1725)

### 27. Performance and adaptive resource management (P1)

- [ ] 27.0 Performance and adaptive resource management — [Architecture L1727–L1733](ARCHITECTURE.md#L1727-L1733)
  - [ ] 27.1 Establish real benchmark baseline — [Architecture L1735–L1737](ARCHITECTURE.md#L1735-L1737)
  - [ ] 27.2 Separate I/O and CPU workload — [Architecture L1739–L1741](ARCHITECTURE.md#L1739-L1741)
  - [ ] 27.3 Define lazy project resource activation — [Architecture L1743–L1745](ARCHITECTURE.md#L1743-L1745)
  - [ ] 27.4 Evaluate inactive resource unloading — [Architecture L1747–L1749](ARCHITECTURE.md#L1747-L1749)
  - [ ] 27.5 Choose adaptive strategy by evidence — [Architecture L1751–L1753](ARCHITECTURE.md#L1751-L1753)
  - [ ] 27.6 Bound task and buffer memory — [Architecture L1755–L1757](ARCHITECTURE.md#L1755-L1757)
  - [ ] 27.7 Record regression budget — [Architecture L1759–L1761](ARCHITECTURE.md#L1759-L1761)

### 28. Deployment topology hosting and operations (P0)

- [ ] 28.0 Deployment topology hosting and operations — [Architecture L1763–L1769](ARCHITECTURE.md#L1763-L1769)
  - [ ] 28.1 Qualify native ASGI deployment — [Architecture L1771–L1773](ARCHITECTURE.md#L1771-L1773)
  - [ ] 28.2 Qualify cPanel Passenger WSGI — [Architecture L1775–L1777](ARCHITECTURE.md#L1775-L1777)
  - [ ] 28.3 Qualify OCI container and compose — [Architecture L1779–L1781](ARCHITECTURE.md#L1779-L1781)
  - [ ] 28.4 Qualify Windows service and systemd — [Architecture L1783–L1785](ARCHITECTURE.md#L1783-L1785)
  - [ ] 28.5 Plan multiworker and rolling deployment — [Architecture L1787–L1789](ARCHITECTURE.md#L1787-L1789)
  - [ ] 28.6 Document backup and recovery boundaries — [Architecture L1791–L1793](ARCHITECTURE.md#L1791-L1793)
  - [ ] 28.7 Define supported platform matrix — [Architecture L1795–L1797](ARCHITECTURE.md#L1795-L1797)
  - [ ] 28.8 Publish and exercise backup/restore procedures — [#88](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/88) — [Architecture L1799–L1817](ARCHITECTURE.md#L1799-L1817)

### 29. Security threat model and dependency assurance (P0)

- [ ] 29.0 Security threat model and dependency assurance — [Architecture L1819–L1825](ARCHITECTURE.md#L1819-L1825)
  - [ ] 29.1 Maintain threat boundary inventory — [Architecture L1827–L1829](ARCHITECTURE.md#L1827-L1829)
  - [ ] 29.2 Resolve current dependency audit failure — [Architecture L1831–L1833](ARCHITECTURE.md#L1831-L1833)
  - [ ] 29.3 Validate dependency provenance — [Architecture L1835–L1837](ARCHITECTURE.md#L1835-L1837)
  - [ ] 29.4 Qualify parser and filesystem hardening — [Architecture L1839–L1841](ARCHITECTURE.md#L1839-L1841)
  - [ ] 29.5 Protect secret lifecycle — [Architecture L1843–L1845](ARCHITECTURE.md#L1843-L1845)
  - [ ] 29.6 Maintain human review and AI disclosure — [Architecture L1847–L1849](ARCHITECTURE.md#L1847-L1849)

### 30. Cross-platform testing failure injection and CI (P0)

- [ ] 30.0 Cross-platform testing failure injection and CI — [Architecture L1851–L1857](ARCHITECTURE.md#L1851-L1857)
  - [ ] 30.1 Qualify Python support matrix — [Architecture L1859–L1861](ARCHITECTURE.md#L1859-L1861)
  - [ ] 30.2 Qualify real dependency integration — [Architecture L1863–L1865](ARCHITECTURE.md#L1863-L1865)
  - [ ] 30.3 Qualify browser calling contract — [Architecture L1867–L1869](ARCHITECTURE.md#L1867-L1869)
  - [ ] 30.4 Maintain critical coverage gates — [Architecture L1871–L1873](ARCHITECTURE.md#L1871-L1873)
  - [ ] 30.5 Verify source ownership and manifest — [Architecture L1875–L1877](ARCHITECTURE.md#L1875-L1877)
  - [ ] 30.6 Preserve current baseline distinctions — [Architecture L1879–L1881](ARCHITECTURE.md#L1879-L1881)
  - [ ] 30.7 Test regression branches without merging — [Architecture L1883–L1885](ARCHITECTURE.md#L1883-L1885)
  - [ ] 30.8 Add full dependency failure-injection release gate — [#89](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/89) — [Architecture L1887–L1905](ARCHITECTURE.md#L1887-L1905)
  - [x] 30.9 Record historical platform and CodeQL runs — baseline evidence only — [Architecture L1907–L1911](ARCHITECTURE.md#L1907-L1911)

### 31. Release provenance component suite and package storage (P0)

- [ ] 31.0 Release provenance component suite and package storage — [Architecture L1913–L1919](ARCHITECTURE.md#L1913-L1919)
  - [ ] 31.1 Document existing release suite — [Architecture L1921–L1923](ARCHITECTURE.md#L1921-L1923)
  - [ ] 31.2 Validate exact-candidate release gates — [Architecture L1925–L1927](ARCHITECTURE.md#L1925-L1927)
  - [ ] 31.3 Preserve component isolation — [Architecture L1929–L1931](ARCHITECTURE.md#L1929-L1931)
  - [ ] 31.4 Verify independent artifact inventory — [Architecture L1933–L1935](ARCHITECTURE.md#L1933-L1935)
  - [ ] 31.5 Qualify hybrid distribution proposal — [Architecture L1937–L1939](ARCHITECTURE.md#L1937-L1939)
  - [ ] 31.6 Optimize package hosting safely — [Architecture L1941–L1943](ARCHITECTURE.md#L1941-L1943)
  - [ ] 31.7 Preserve actual license terms — [Architecture L1945–L1947](ARCHITECTURE.md#L1945-L1947)
  - [ ] 31.8 Separate release and deployment — [Architecture L1949–L1951](ARCHITECTURE.md#L1949-L1951)
  - [ ] 31.9 Enforce release artifact provenance — [#86](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/86) — [Architecture L1953–L1971](ARCHITECTURE.md#L1953-L1971)
  - [x] 31.10 Record release and license metadata — baseline evidence only — [Architecture L1973–L1977](ARCHITECTURE.md#L1973-L1977)

### 32. Future primitives and architecture governance (P2)

- [ ] 32.0 Future primitives and architecture governance — [Architecture L1979–L1985](ARCHITECTURE.md#L1979-L1985)
  - [ ] 32.1 Maintain stable requirement IDs — [Architecture L1987–L1989](ARCHITECTURE.md#L1987-L1989)
  - [ ] 32.2 Keep product boundaries explicit — [Architecture L1991–L1993](ARCHITECTURE.md#L1991-L1993)
  - [ ] 32.3 Evaluate richer migration tooling — [Architecture L1995–L1997](ARCHITECTURE.md#L1995-L1997)
  - [ ] 32.4 Evaluate generated SDK and OpenAPI tooling — [Architecture L1999–L2001](ARCHITECTURE.md#L1999-L2001)
  - [ ] 32.5 Evaluate durable broker and object store — [Architecture L2003–L2005](ARCHITECTURE.md#L2003-L2005)
  - [ ] 32.6 Define v1 readiness without commitment — [Architecture L2007–L2009](ARCHITECTURE.md#L2007-L2009)
  - [ ] 32.7 Record evidence and decisions — [Architecture L2011–L2013](ARCHITECTURE.md#L2011-L2013)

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
