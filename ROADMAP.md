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

- [ ] 1.0 Configuration and route resolution — [Architecture L41–L45](ARCHITECTURE.md#L41-L45)
  - [ ] 1.1 Resolve overlapping prefixes — [Architecture L47–L49](ARCHITECTURE.md#L47-L49)
  - [ ] 1.2 Reject invalid config before route availability — [Architecture L51–L53](ARCHITECTURE.md#L51-L53)
  - [ ] 1.3 Define manifest and fragment ownership — [Architecture L55–L57](ARCHITECTURE.md#L55-L57)
  - [ ] 1.4 Validate merge rules and conflict semantics — [Architecture L59–L61](ARCHITECTURE.md#L59-L61)
  - [ ] 1.5 Bound configuration ingestion — [Architecture L63–L65](ARCHITECTURE.md#L63-L65)
  - [ ] 1.6 Validate names and route collisions — [Architecture L67–L69](ARCHITECTURE.md#L67-L69)
  - [ ] 1.7 Keep JSON declarative — [Architecture L71–L73](ARCHITECTURE.md#L71-L73)
  - [ ] 1.8 Maintain generated schemas — [Architecture L75–L77](ARCHITECTURE.md#L75-L77)
  - [ ] 1.9 Version and migrate configuration — [Architecture L79–L81](ARCHITECTURE.md#L79-L81)
  - [ ] 1.10 Provide configuration provenance for merged values — [#72](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/72) — [Architecture L83–L89](ARCHITECTURE.md#L83-L89)
  - [x] 1.11 Document current config limits — baseline evidence only — [Architecture L91–L95](ARCHITECTURE.md#L91-L95)

### 2. Runtime ownership and startup rollback (P0)

- [ ] 2.0 Runtime ownership and startup rollback — [Architecture L97–L101](ARCHITECTURE.md#L97-L101)
  - [ ] 2.1 Account for each allocated service — [Architecture L103–L105](ARCHITECTURE.md#L103-L105)
  - [ ] 2.2 Rollback second-service failure — [Architecture L107–L109](ARCHITECTURE.md#L107-L109)
  - [ ] 2.3 Separate process and project resources — [Architecture L111–L113](ARCHITECTURE.md#L111-L113)
  - [ ] 2.4 Guard startup cancellation — [Architecture L115–L117](ARCHITECTURE.md#L115-L117)
  - [ ] 2.5 Define capability readiness — [Architecture L119–L121](ARCHITECTURE.md#L119-L121)
  - [ ] 2.6 Bound shutdown and disposal — [Architecture L123–L125](ARCHITECTURE.md#L123-L125)
  - [ ] 2.7 Qualify WSGI/ASGI behavior — [Architecture L127–L129](ARCHITECTURE.md#L127-L129)
  - [ ] 2.8 Isolate project startup failure from cancellation cleanup — [#67](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/67) — [Architecture L131–L137](ARCHITECTURE.md#L131-L137)
  - [x] 2.9 Document service ownership — baseline evidence only — [Architecture L139–L143](ARCHITECTURE.md#L139-L143)

### 3. Write consistency and idempotency (P0)

- [ ] 3.0 Write consistency and idempotency — [Architecture L145–L149](ARCHITECTURE.md#L145-L149)
  - [ ] 3.1 Repeat protected operation once — [Architecture L151–L153](ARCHITECTURE.md#L151-L153)
  - [ ] 3.2 Rollback before commit — [Architecture L155–L157](ARCHITECTURE.md#L155-L157)
  - [ ] 3.3 Keep ledger in business transaction — [Architecture L159–L161](ARCHITECTURE.md#L159-L161)
  - [ ] 3.4 Reject mismatched key reuse — [Architecture L163–L165](ARCHITECTURE.md#L163-L165)
  - [ ] 3.5 Document replay eligibility per operation — [Architecture L167–L169](ARCHITECTURE.md#L167-L169)
  - [ ] 3.6 Define batch atomicity — [Architecture L171–L173](ARCHITECTURE.md#L171-L173)
  - [ ] 3.7 Define uncertainty after lost response — [Architecture L175–L177](ARCHITECTURE.md#L175-L177)
  - [ ] 3.8 Design durable outbox recipes — [Architecture L179–L181](ARCHITECTURE.md#L179-L181)
  - [x] 3.9 Document same-transaction ledger — baseline evidence only — [Architecture L183–L187](ARCHITECTURE.md#L183-L187)

### 4. Application generations and live reload (P0)

- [ ] 4.0 Application generations and live reload — [Architecture L189–L193](ARCHITECTURE.md#L189-L193)
  - [ ] 4.1 Document current live app boundary — [Architecture L195–L197](ARCHITECTURE.md#L195-L197)
  - [ ] 4.2 Build candidate before atomic switch — [Architecture L199–L201](ARCHITECTURE.md#L199-L201)
  - [ ] 4.3 Track requests by generation — [Architecture L203–L205](ARCHITECTURE.md#L203-L205)
  - [ ] 4.4 Separate reload triggers — [Architecture L207–L209](ARCHITECTURE.md#L207-L209)
  - [ ] 4.5 Qualify add disable remove and rollback — [Architecture L211–L213](ARCHITECTURE.md#L211-L213)
  - [ ] 4.6 Keep reload resource use bounded — [Architecture L215–L217](ARCHITECTURE.md#L215-L217)
  - [ ] 4.7 Reload transient failures need bounded retry — [#39](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/39) — [Architecture L219–L225](ARCHITECTURE.md#L219-L225)
  - [ ] 4.8 Bound retired-generation drain time — [#40](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/40) — [Architecture L227–L233](ARCHITECTURE.md#L227-L233)
  - [ ] 4.9 Recover from retired-generation disposal errors — [#41](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/41) — [Architecture L235–L241](ARCHITECTURE.md#L235-L241)
  - [ ] 4.10 Coordinate configuration generations across workers — [#42](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/42) — [Architecture L243–L249](ARCHITECTURE.md#L243-L249)

### 5. SQL engine registry and pool lifecycle (P0)

- [ ] 5.0 SQL engine registry and pool lifecycle — [Architecture L251–L255](ARCHITECTURE.md#L251-L255)
  - [ ] 5.1 Validate database alias ownership — [Architecture L257–L259](ARCHITECTURE.md#L257-L259)
  - [ ] 5.2 Preserve transactional registry startup — [Architecture L261–L263](ARCHITECTURE.md#L261-L263)
  - [ ] 5.3 Qualify SQLite PostgreSQL and MySQL — [Architecture L265–L267](ARCHITECTURE.md#L265-L267)
  - [ ] 5.4 Bound pool and operation lifetime — [Architecture L269–L271](ARCHITECTURE.md#L269-L271)
  - [ ] 5.5 Keep credentials secret — [Architecture L273–L275](ARCHITECTURE.md#L273-L275)
  - [ ] 5.6 Validate identifiers and parameter binding — [Architecture L277–L279](ARCHITECTURE.md#L277-L279)
  - [ ] 5.7 Validate reflected primary key and cursor semantics — [#44](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/44) — [Architecture L281–L287](ARCHITECTURE.md#L281-L287)
  - [ ] 5.8 Reject conflicting declarations for shared SQL tables — [#45](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/45) — [Architecture L289–L295](ARCHITECTURE.md#L289-L295)
  - [ ] 5.9 Provide database pool saturation telemetry — [#85](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/85) — [Architecture L297–L303](ARCHITECTURE.md#L297-L303)

### 6. Schema lifecycle and migrations (P0)

- [ ] 6.0 Schema lifecycle and migrations — [Architecture L305–L309](ARCHITECTURE.md#L305-L309)
  - [ ] 6.1 Separate create validate and migration authority — [Architecture L311–L313](ARCHITECTURE.md#L311-L313)
  - [ ] 6.2 Reflect actual schema — [Architecture L315–L317](ARCHITECTURE.md#L315-L317)
  - [ ] 6.3 Plan migration before execution — [Architecture L319–L321](ARCHITECTURE.md#L319-L321)
  - [ ] 6.4 Verify internal metadata migrations — [Architecture L323–L325](ARCHITECTURE.md#L323-L325)
  - [ ] 6.5 Handle shared database schema drift — [Architecture L327–L329](ARCHITECTURE.md#L327-L329)
  - [ ] 6.6 Qualify deploy and rollback — [Architecture L331–L333](ARCHITECTURE.md#L331-L333)
  - [ ] 6.7 Plan and verify database schema drift — [#46](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/46) — [Architecture L335–L341](ARCHITECTURE.md#L335-L341)

### 7. CRUD resource and query semantics (P0)

- [ ] 7.0 CRUD resource and query semantics — [Architecture L343–L347](ARCHITECTURE.md#L343-L347)
  - [ ] 7.1 Bind resources to declared tables — [Architecture L349–L351](ARCHITECTURE.md#L349-L351)
  - [ ] 7.2 Validate create and patch payloads — [Architecture L353–L355](ARCHITECTURE.md#L353-L355)
  - [ ] 7.3 Enforce row ownership and tenant policy — [Architecture L357–L359](ARCHITECTURE.md#L357-L359)
  - [ ] 7.4 Define deterministic filter and sort — [Architecture L361–L363](ARCHITECTURE.md#L361-L363)
  - [ ] 7.5 Define offset and cursor pagination — [Architecture L365–L367](ARCHITECTURE.md#L365-L367)
  - [ ] 7.6 Qualify missing/conflict outcomes — [Architecture L369–L371](ARCHITECTURE.md#L369-L371)
  - [ ] 7.7 Verify bulk and read consistency — [Architecture L373–L375](ARCHITECTURE.md#L373-L375)

### 8. MongoDB resource contract (P0)

- [ ] 8.0 MongoDB resource contract — [Architecture L377–L381](ARCHITECTURE.md#L377-L381)
  - [ ] 8.1 Define configured collection scope — [Architecture L383–L385](ARCHITECTURE.md#L383-L385)
  - [ ] 8.2 Preserve BSON and JSON contract — [Architecture L387–L389](ARCHITECTURE.md#L387-L389)
  - [ ] 8.3 Validate Mongo CRUD authorization — [Architecture L391–L393](ARCHITECTURE.md#L391-L393)
  - [ ] 8.4 Verify Mongo lifecycle and cancellation — [Architecture L395–L397](ARCHITECTURE.md#L395-L397)
  - [ ] 8.5 Document transaction and consistency limits — [Architecture L399–L401](ARCHITECTURE.md#L399-L401)
  - [ ] 8.6 Validate Mongo resource indexes before serving traffic — [#54](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/54) — [Architecture L403–L409](ARCHITECTURE.md#L403-L409)
  - [ ] 8.7 Bound Mongo deep-offset query cost — [#55](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/55) — [Architecture L411–L417](ARCHITECTURE.md#L411-L417)
  - [ ] 8.8 Define Mongo BSON type fidelity — [#56](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/56) — [Architecture L419–L425](ARCHITECTURE.md#L419-L425)
  - [ ] 8.9 Verify Mongo identifier ambiguity — [#57](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/57) — [Architecture L427–L433](ARCHITECTURE.md#L427-L433)
  - [ ] 8.10 Enforce Mongo operation deadlines independently of request timeout — [#58](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/58) — [Architecture L435–L441](ARCHITECTURE.md#L435-L441)

### 9. Named operations RPC and domain packs (P0)

- [ ] 9.0 Named operations RPC and domain packs — [Architecture L443–L447](ARCHITECTURE.md#L443-L447)
  - [ ] 9.1 Validate named operation contract — [Architecture L449–L451](ARCHITECTURE.md#L449-L451)
  - [ ] 9.2 Separate read and write operation effects — [Architecture L453–L455](ARCHITECTURE.md#L453-L455)
  - [ ] 9.3 Qualify multi-statement SQL transaction — [Architecture L457–L459](ARCHITECTURE.md#L457-L459)
  - [ ] 9.4 Validate result shape and bytes — [Architecture L461–L463](ARCHITECTURE.md#L461-L463)
  - [ ] 9.5 Keep domain packs composable — [Architecture L465–L467](ARCHITECTURE.md#L465-L467)
  - [ ] 9.6 Test custom logic failure mapping — [Architecture L469–L471](ARCHITECTURE.md#L469-L471)

### 10. Authentication JWT JWKS and credential delegation (P0)

- [ ] 10.0 Authentication JWT JWKS and credential delegation — [Architecture L473–L477](ARCHITECTURE.md#L473-L477)
  - [ ] 10.1 Separate credential domains — [Architecture L479–L481](ARCHITECTURE.md#L479-L481)
  - [ ] 10.2 Verify API key issuance storage — [Architecture L483–L485](ARCHITECTURE.md#L483-L485)
  - [ ] 10.3 Validate JWT issuer audience and algorithms — [Architecture L487–L489](ARCHITECTURE.md#L487-L489)
  - [ ] 10.4 Bound external JWKS access — [Architecture L491–L493](ARCHITECTURE.md#L491-L493)
  - [ ] 10.5 Qualify Supabase integration — [Architecture L495–L497](ARCHITECTURE.md#L495-L497)
  - [ ] 10.6 Separate operator and readiness credentials — [Architecture L499–L501](ARCHITECTURE.md#L499-L501)
  - [ ] 10.7 Validate auth cache identity — [Architecture L503–L505](ARCHITECTURE.md#L503-L505)
  - [ ] 10.8 Propagate API-key revocation across workers — [#53](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/53) — [Architecture L507–L513](ARCHITECTURE.md#L507-L513)
  - [ ] 10.9 Define bounded JWKS refresh under key rotation — [#74](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/74) — [Architecture L515–L521](ARCHITECTURE.md#L515-L521)
  - [ ] 10.10 Define JWT clock skew and maximum token lifetime — [#75](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/75) — [Architecture L523–L529](ARCHITECTURE.md#L523-L529)
  - [ ] 10.11 Bound API-key management listing — [#76](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/76) — [Architecture L531–L537](ARCHITECTURE.md#L531-L537)

### 11. Authorization RBAC row ownership and tenants (P0)

- [ ] 11.0 Authorization RBAC row ownership and tenants — [Architecture L539–L543](ARCHITECTURE.md#L539-L543)
  - [ ] 11.1 Enforce deny by default — [Architecture L545–L547](ARCHITECTURE.md#L545-L547)
  - [ ] 11.2 Qualify resource/operation permissions — [Architecture L549–L551](ARCHITECTURE.md#L549-L551)
  - [ ] 11.3 Validate role inheritance — [Architecture L553–L555](ARCHITECTURE.md#L553-L555)
  - [ ] 11.4 Isolate tenant and application data — [Architecture L557–L559](ARCHITECTURE.md#L557-L559)
  - [ ] 11.5 Apply delegated access bounds — [Architecture L561–L563](ARCHITECTURE.md#L561-L563)
  - [ ] 11.6 Verify authorization under concurrent changes — [Architecture L565–L567](ARCHITECTURE.md#L565-L567)

### 12. Rate limits concurrency and memory admission (P0)

- [ ] 12.0 Rate limits concurrency and memory admission — [Architecture L569–L573](ARCHITECTURE.md#L569-L573)
  - [ ] 12.1 Bound rate limiter cardinality — [Architecture L575–L577](ARCHITECTURE.md#L575-L577)
  - [ ] 12.2 Define distributed and local policy — [Architecture L579–L581](ARCHITECTURE.md#L579-L581)
  - [ ] 12.3 Bound pending admission queue — [Architecture L583–L585](ARCHITECTURE.md#L583-L585)
  - [ ] 12.4 Qualify request memory admission — [Architecture L587–L589](ARCHITECTURE.md#L587-L589)
  - [ ] 12.5 Expose overload semantics — [Architecture L591–L593](ARCHITECTURE.md#L591-L593)
  - [ ] 12.6 Benchmark high-RPS workloads — [Architecture L595–L597](ARCHITECTURE.md#L595-L597)
  - [ ] 12.7 Separate overflow limiter policy buckets — [#47](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/47) — [Architecture L599–L605](ARCHITECTURE.md#L599-L605)
  - [ ] 12.8 Ensure distributed rate limit behavior through Redis outages — [#49](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/49) — [Architecture L607–L613](ARCHITECTURE.md#L607-L613)

### 13. Cache invalidation and shared state (P0)

- [ ] 13.0 Cache invalidation and shared state — [Architecture L615–L619](ARCHITECTURE.md#L615-L619)
  - [ ] 13.1 Define cache ownership and keys — [Architecture L621–L623](ARCHITECTURE.md#L621-L623)
  - [ ] 13.2 Validate TTL and size budgets — [Architecture L625–L627](ARCHITECTURE.md#L625-L627)
  - [ ] 13.3 Invalidate after committed effects — [Architecture L629–L631](ARCHITECTURE.md#L629-L631)
  - [ ] 13.4 Qualify cache failure and reconnect — [Architecture L633–L635](ARCHITECTURE.md#L633-L635)
  - [ ] 13.5 Prevent stampede where justified — [Architecture L637–L639](ARCHITECTURE.md#L637-L639)
  - [ ] 13.6 Measure cache benefit — [Architecture L641–L643](ARCHITECTURE.md#L641-L643)

### 14. HTTP framing request and response contracts (P0)

- [ ] 14.0 HTTP framing request and response contracts — [Architecture L645–L649](ARCHITECTURE.md#L645-L649)
  - [ ] 14.1 Validate request framing — [Architecture L651–L653](ARCHITECTURE.md#L651-L653)
  - [ ] 14.2 Bound decoded request body — [Architecture L655–L657](ARCHITECTURE.md#L655-L657)
  - [ ] 14.3 Define response envelope — [Architecture L659–L661](ARCHITECTURE.md#L659-L661)
  - [ ] 14.4 Bound response bytes and rows — [Architecture L663–L665](ARCHITECTURE.md#L663-L665)
  - [ ] 14.5 Define deadline before headers — [Architecture L667–L669](ARCHITECTURE.md#L667-L669)
  - [ ] 14.6 Qualify error middleware — [Architecture L671–L673](ARCHITECTURE.md#L671-L673)
  - [ ] 14.7 Validate HTTP methods and semantics — [Architecture L675–L677](ARCHITECTURE.md#L675-L677)
  - [ ] 14.8 Harden timeout semantics after response headers — [#60](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/60) — [Architecture L679–L685](ARCHITECTURE.md#L679-L685)

### 15. Reverse proxy TLS hosts and network trust (P0)

- [ ] 15.0 Reverse proxy TLS hosts and network trust — [Architecture L687–L691](ARCHITECTURE.md#L687-L691)
  - [ ] 15.1 Honor forwarded headers only from trusted peer — [Architecture L693–L695](ARCHITECTURE.md#L693-L695)
  - [ ] 15.2 Validate host and TLS policy — [Architecture L697–L699](ARCHITECTURE.md#L697-L699)
  - [ ] 15.3 Constrain CORS origins — [Architecture L701–L703](ARCHITECTURE.md#L701-L703)
  - [ ] 15.4 Qualify reverse proxy deployment — [Architecture L705–L707](ARCHITECTURE.md#L705-L707)
  - [ ] 15.5 Keep production defaults safe — [Architecture L709–L711](ARCHITECTURE.md#L709-L711)
  - [ ] 15.6 Document TLS termination boundaries — [Architecture L713–L715](ARCHITECTURE.md#L713-L715)

### 16. Outbound HTTP gateway and data sources (P0)

- [ ] 16.0 Outbound HTTP gateway and data sources — [Architecture L717–L721](ARCHITECTURE.md#L717-L721)
  - [ ] 16.1 Validate configured outbound destinations — [Architecture L723–L725](ARCHITECTURE.md#L723-L725)
  - [ ] 16.2 Protect redirect and DNS rebinding boundaries — [Architecture L727–L729](ARCHITECTURE.md#L727-L729)
  - [ ] 16.3 Bound outbound pools and bodies — [Architecture L731–L733](ARCHITECTURE.md#L731-L733)
  - [ ] 16.4 Define credential delegation — [Architecture L735–L737](ARCHITECTURE.md#L735-L737)
  - [ ] 16.5 Classify dependency failure — [Architecture L739–L741](ARCHITECTURE.md#L739-L741)
  - [ ] 16.6 Validate datasource response mapping — [Architecture L743–L745](ARCHITECTURE.md#L743-L745)
  - [ ] 16.7 Qualify gateway integration — [Architecture L747–L749](ARCHITECTURE.md#L747-L749)

### 17. Realtime channels event hubs and backpressure (P0)

- [ ] 17.0 Realtime channels event hubs and backpressure — [Architecture L751–L755](ARCHITECTURE.md#L751-L755)
  - [ ] 17.1 Authorize subscriptions and publishes — [Architecture L757–L759](ARCHITECTURE.md#L757-L759)
  - [ ] 17.2 Bound subscriber queues — [Architecture L761–L763](ARCHITECTURE.md#L761-L763)
  - [ ] 17.3 Define delivery semantics — [Architecture L765–L767](ARCHITECTURE.md#L765-L767)
  - [ ] 17.4 Qualify WebSocket/SSE lifecycle — [Architecture L769–L771](ARCHITECTURE.md#L769-L771)
  - [ ] 17.5 Separate event from transaction commit — [Architecture L773–L775](ARCHITECTURE.md#L773-L775)
  - [ ] 17.6 Test fanout under load — [Architecture L777–L779](ARCHITECTURE.md#L777-L779)
  - [ ] 17.7 Expose realtime delivery gaps to clients — [#64](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/64) — [Architecture L781–L787](ARCHITECTURE.md#L781-L787)
  - [ ] 17.8 Retire unused Redis event listeners — [#65](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/65) — [Architecture L789–L795](ARCHITECTURE.md#L789-L795)
  - [ ] 17.9 Bound realtime transport send duration — [#66](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/66) — [Architecture L797–L803](ARCHITECTURE.md#L797-L803)

### 18. Media upload storage and consistency (P0)

- [ ] 18.0 Media upload storage and consistency — [Architecture L805–L809](ARCHITECTURE.md#L805-L809)
  - [ ] 18.1 Validate upload content and size — [Architecture L811–L813](ARCHITECTURE.md#L811-L813)
  - [ ] 18.2 Confine media paths — [Architecture L815–L817](ARCHITECTURE.md#L815-L817)
  - [ ] 18.3 Stage upload and metadata transaction — [Architecture L819–L821](ARCHITECTURE.md#L819-L821)
  - [ ] 18.4 Enforce access and quotas — [Architecture L823–L825](ARCHITECTURE.md#L823-L825)
  - [ ] 18.5 Bound download and range behavior — [Architecture L827–L829](ARCHITECTURE.md#L827-L829)
  - [ ] 18.6 Define deletion and orphan recovery — [Architecture L831–L833](ARCHITECTURE.md#L831-L833)
  - [ ] 18.7 Evaluate object storage adapters — [Architecture L835–L837](ARCHITECTURE.md#L835-L837)

### 19. Hooks plugins and custom code trust (P0)

- [ ] 19.0 Hooks plugins and custom code trust — [Architecture L839–L843](ARCHITECTURE.md#L839-L843)
  - [ ] 19.1 Keep hooks trusted and explicit — [Architecture L845–L847](ARCHITECTURE.md#L845-L847)
  - [ ] 19.2 Define hook lifecycle and context — [Architecture L849–L851](ARCHITECTURE.md#L849-L851)
  - [ ] 19.3 Separate hook restart from JSON reload — [Architecture L853–L855](ARCHITECTURE.md#L853-L855)
  - [ ] 19.4 Bound custom work and error handling — [Architecture L857–L859](ARCHITECTURE.md#L857-L859)
  - [ ] 19.5 Define plugin compatibility metadata — [Architecture L861–L863](ARCHITECTURE.md#L861-L863)
  - [ ] 19.6 Provide supported integration recipes — [Architecture L865–L867](ARCHITECTURE.md#L865-L867)

### 20. Editor control plane boundary and document API (P0)

- [ ] 20.0 Editor control plane boundary and document API — [Architecture L869–L873](ARCHITECTURE.md#L869-L873)
  - [ ] 20.1 Disable management surface by default — [Architecture L875–L877](ARCHITECTURE.md#L875-L877)
  - [ ] 20.2 Confine project and document access — [Architecture L879–L881](ARCHITECTURE.md#L879-L881)
  - [ ] 20.3 Validate conditional document writes — [Architecture L883–L885](ARCHITECTURE.md#L883-L885)
  - [ ] 20.4 Validate graph and hook gates — [Architecture L887–L889](ARCHITECTURE.md#L887-L889)
  - [ ] 20.5 Qualify read-only database browser — [Architecture L891–L893](ARCHITECTURE.md#L891-L893)
  - [ ] 20.6 Expose capability and error contract — [Architecture L895–L897](ARCHITECTURE.md#L895-L897)
  - [ ] 20.7 Preserve local project data on failure — [Architecture L899–L901](ARCHITECTURE.md#L899-L901)
  - [ ] 20.8 Cap Editor database browse response by bytes — [#68](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/68) — [Architecture L903–L909](ARCHITECTURE.md#L903-L909)
  - [x] 20.9 Document management prefix and opt-in — baseline evidence only — [Architecture L911–L915](ARCHITECTURE.md#L911-L915)

### 21. Editor account founder roles and sessions (P0)

- [ ] 21.0 Editor account founder roles and sessions — [Architecture L917–L921](ARCHITECTURE.md#L917-L921)
  - [ ] 21.1 Qualify one-time Founder setup — [Architecture L923–L925](ARCHITECTURE.md#L923-L925)
  - [ ] 21.2 Keep sessions separate and private — [Architecture L927–L929](ARCHITECTURE.md#L927-L929)
  - [ ] 21.3 Validate login and credential policy — [Architecture L931–L933](ARCHITECTURE.md#L931-L933)
  - [ ] 21.4 Enforce rank and delegation — [Architecture L935–L937](ARCHITECTURE.md#L935-L937)
  - [ ] 21.5 Revoke session on account disable — [Architecture L939–L941](ARCHITECTURE.md#L939-L941)
  - [ ] 21.6 Document operator recovery and auditing — [Architecture L943–L945](ARCHITECTURE.md#L943-L945)
  - [ ] 21.7 Support Editor session inventory and revocation — [#77](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/77) — [Architecture L947–L953](ARCHITECTURE.md#L947-L953)
  - [ ] 21.8 Implement Editor credential recovery policy — [#78](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/78) — [Architecture L955–L961](ARCHITECTURE.md#L955-L961)
  - [ ] 21.9 Bound Editor collaboration login attempt retention — [#79](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/79) — [Architecture L963–L969](ARCHITECTURE.md#L963-L969)
  - [ ] 21.10 Make Editor membership updates concurrency-safe — [#80](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/80) — [Architecture L971–L977](ARCHITECTURE.md#L971-L977)

### 22. Collaboration messages notes attachments (P1)

- [ ] 22.0 Collaboration messages notes attachments — [Architecture L979–L983](ARCHITECTURE.md#L979-L983)
  - [ ] 22.1 Model workspace and membership scope — [Architecture L985–L987](ARCHITECTURE.md#L985-L987)
  - [ ] 22.2 Qualify message creation and edits — [Architecture L989–L991](ARCHITECTURE.md#L989-L991)
  - [ ] 22.3 Validate notes and attachment references — [Architecture L993–L995](ARCHITECTURE.md#L993-L995)
  - [ ] 22.4 Stage attachment upload and download — [Architecture L997–L999](ARCHITECTURE.md#L997-L999)
  - [ ] 22.5 Define invitation lifecycle — [Architecture L1001–L1003](ARCHITECTURE.md#L1001-L1003)
  - [ ] 22.6 Test concurrent membership and history — [Architecture L1005–L1007](ARCHITECTURE.md#L1005-L1007)
  - [ ] 22.7 Add stable collaboration message pagination — [#81](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/81) — [Architecture L1009–L1015](ARCHITECTURE.md#L1009-L1015)
  - [ ] 22.8 Enforce collaboration storage retention lifecycle — [#82](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/82) — [Architecture L1017–L1023](ARCHITECTURE.md#L1017-L1023)

### 23. Voice video call signaling and privacy (P1)

- [ ] 23.0 Voice video call signaling and privacy — [Architecture L1025–L1029](ARCHITECTURE.md#L1025-L1029)
  - [ ] 23.1 Define call and participant authorization — [Architecture L1031–L1033](ARCHITECTURE.md#L1031-L1033)
  - [ ] 23.2 Keep ticket handling private — [Architecture L1035–L1037](ARCHITECTURE.md#L1035-L1037)
  - [ ] 23.3 Bound signaling messages and state — [Architecture L1039–L1041](ARCHITECTURE.md#L1039-L1041)
  - [ ] 23.4 Validate ICE/TURN configuration — [Architecture L1043–L1045](ARCHITECTURE.md#L1043-L1045)
  - [ ] 23.5 Qualify actual browser contract — [Architecture L1047–L1049](ARCHITECTURE.md#L1047-L1049)
  - [ ] 23.6 Document transport and privacy limits — [Architecture L1051–L1053](ARCHITECTURE.md#L1051-L1053)
  - [ ] 23.7 Expire stale call participants and signaling state — [#83](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/83) — [Architecture L1055–L1061](ARCHITECTURE.md#L1055-L1061)

### 24. Audit observability metrics and readiness (P0)

- [ ] 24.0 Audit observability metrics and readiness — [Architecture L1063–L1067](ARCHITECTURE.md#L1063-L1067)
  - [ ] 24.1 Define liveness readiness and metrics access — [Architecture L1069–L1071](ARCHITECTURE.md#L1069-L1071)
  - [ ] 24.2 Correlate request lifecycle — [Architecture L1073–L1075](ARCHITECTURE.md#L1073-L1075)
  - [ ] 24.3 Bound audit queue and failure policy — [Architecture L1077–L1079](ARCHITECTURE.md#L1077-L1079)
  - [ ] 24.4 Expose latency and error metrics — [Architecture L1081–L1083](ARCHITECTURE.md#L1081-L1083)
  - [ ] 24.5 Qualify health probe isolation — [Architecture L1085–L1087](ARCHITECTURE.md#L1085-L1087)
  - [ ] 24.6 Document observability deployment — [Architecture L1089–L1091](ARCHITECTURE.md#L1089-L1091)
  - [ ] 24.7 Avoid readiness probe amplification — [#50](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/50) — [Architecture L1093–L1099](ARCHITECTURE.md#L1093-L1099)
  - [ ] 24.8 Expose dependency-level readiness policy — [#51](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/51) — [Architecture L1101–L1107](ARCHITECTURE.md#L1101-L1107)
  - [ ] 24.9 Add durable audit delivery mode — [#62](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/62) — [Architecture L1109–L1115](ARCHITECTURE.md#L1109-L1115)
  - [ ] 24.10 Implement audit retention and export controls — [#63](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/63) — [Architecture L1117–L1123](ARCHITECTURE.md#L1117-L1123)
  - [ ] 24.11 Bound Prometheus label growth across app generations — [#84](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/84) — [Architecture L1125–L1131](ARCHITECTURE.md#L1125-L1131)

### 25. CLI developer workflow and doctor (P1)

- [ ] 25.0 CLI developer workflow and doctor — [Architecture L1133–L1137](ARCHITECTURE.md#L1133-L1137)
  - [ ] 25.1 Qualify forge new/init/validate/schema — [Architecture L1139–L1141](ARCHITECTURE.md#L1139-L1141)
  - [ ] 25.2 Validate doctor production contract — [Architecture L1143–L1145](ARCHITECTURE.md#L1143-L1145)
  - [ ] 25.3 Qualify migrate and dev commands — [Architecture L1147–L1149](ARCHITECTURE.md#L1147-L1149)
  - [ ] 25.4 Maintain installed wheel CLI — [Architecture L1151–L1153](ARCHITECTURE.md#L1151-L1153)
  - [ ] 25.5 Provide deterministic templates and docs — [Architecture L1155–L1157](ARCHITECTURE.md#L1155-L1157)
  - [ ] 25.6 Qualify Windows Linux macOS command use — [Architecture L1159–L1161](ARCHITECTURE.md#L1159-L1161)

### 26. TypeScript reference client and shared wire contract (P0)

- [ ] 26.0 TypeScript reference client and shared wire contract — [Architecture L1163–L1167](ARCHITECTURE.md#L1163-L1167)
  - [ ] 26.1 Own canonical API contract on main — [Architecture L1169–L1171](ARCHITECTURE.md#L1169-L1171)
  - [ ] 26.2 Qualify TypeScript client paths/auth — [Architecture L1173–L1175](ARCHITECTURE.md#L1173-L1175)
  - [ ] 26.3 Qualify pagination and batch compatibility — [Architecture L1177–L1179](ARCHITECTURE.md#L1177-L1179)
  - [ ] 26.4 Qualify Editor and Python SDK pairing — [Architecture L1181–L1183](ARCHITECTURE.md#L1181-L1183)
  - [ ] 26.5 Maintain contract fixtures — [Architecture L1185–L1187](ARCHITECTURE.md#L1185-L1187)
  - [ ] 26.6 Document compatibility migration — [Architecture L1189–L1191](ARCHITECTURE.md#L1189-L1191)
  - [ ] 26.7 Verify rolling compatibility of server and clients — [#87](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/87) — [Architecture L1193–L1199](ARCHITECTURE.md#L1193-L1199)
  - [x] 26.8 Document branch contract — baseline evidence only — [Architecture L1201–L1205](ARCHITECTURE.md#L1201-L1205)

### 27. Performance and adaptive resource management (P1)

- [ ] 27.0 Performance and adaptive resource management — [Architecture L1207–L1211](ARCHITECTURE.md#L1207-L1211)
  - [ ] 27.1 Establish real benchmark baseline — [Architecture L1213–L1215](ARCHITECTURE.md#L1213-L1215)
  - [ ] 27.2 Separate I/O and CPU workload — [Architecture L1217–L1219](ARCHITECTURE.md#L1217-L1219)
  - [ ] 27.3 Define lazy project resource activation — [Architecture L1221–L1223](ARCHITECTURE.md#L1221-L1223)
  - [ ] 27.4 Evaluate inactive resource unloading — [Architecture L1225–L1227](ARCHITECTURE.md#L1225-L1227)
  - [ ] 27.5 Choose adaptive strategy by evidence — [Architecture L1229–L1231](ARCHITECTURE.md#L1229-L1231)
  - [ ] 27.6 Bound task and buffer memory — [Architecture L1233–L1235](ARCHITECTURE.md#L1233-L1235)
  - [ ] 27.7 Record regression budget — [Architecture L1237–L1239](ARCHITECTURE.md#L1237-L1239)

### 28. Deployment topology hosting and operations (P0)

- [ ] 28.0 Deployment topology hosting and operations — [Architecture L1241–L1245](ARCHITECTURE.md#L1241-L1245)
  - [ ] 28.1 Qualify native ASGI deployment — [Architecture L1247–L1249](ARCHITECTURE.md#L1247-L1249)
  - [ ] 28.2 Qualify cPanel Passenger WSGI — [Architecture L1251–L1253](ARCHITECTURE.md#L1251-L1253)
  - [ ] 28.3 Qualify OCI container and compose — [Architecture L1255–L1257](ARCHITECTURE.md#L1255-L1257)
  - [ ] 28.4 Qualify Windows service and systemd — [Architecture L1259–L1261](ARCHITECTURE.md#L1259-L1261)
  - [ ] 28.5 Plan multiworker and rolling deployment — [Architecture L1263–L1265](ARCHITECTURE.md#L1263-L1265)
  - [ ] 28.6 Document backup and recovery boundaries — [Architecture L1267–L1269](ARCHITECTURE.md#L1267-L1269)
  - [ ] 28.7 Define supported platform matrix — [Architecture L1271–L1273](ARCHITECTURE.md#L1271-L1273)
  - [ ] 28.8 Publish and exercise backup/restore procedures — [#88](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/88) — [Architecture L1275–L1281](ARCHITECTURE.md#L1275-L1281)

### 29. Security threat model and dependency assurance (P0)

- [ ] 29.0 Security threat model and dependency assurance — [Architecture L1283–L1287](ARCHITECTURE.md#L1283-L1287)
  - [ ] 29.1 Maintain threat boundary inventory — [Architecture L1289–L1291](ARCHITECTURE.md#L1289-L1291)
  - [ ] 29.2 Resolve current dependency audit failure — [Architecture L1293–L1295](ARCHITECTURE.md#L1293-L1295)
  - [ ] 29.3 Validate dependency provenance — [Architecture L1297–L1299](ARCHITECTURE.md#L1297-L1299)
  - [ ] 29.4 Qualify parser and filesystem hardening — [Architecture L1301–L1303](ARCHITECTURE.md#L1301-L1303)
  - [ ] 29.5 Protect secret lifecycle — [Architecture L1305–L1307](ARCHITECTURE.md#L1305-L1307)
  - [ ] 29.6 Maintain human review and AI disclosure — [Architecture L1309–L1311](ARCHITECTURE.md#L1309-L1311)

### 30. Cross-platform testing failure injection and CI (P0)

- [ ] 30.0 Cross-platform testing failure injection and CI — [Architecture L1313–L1317](ARCHITECTURE.md#L1313-L1317)
  - [ ] 30.1 Qualify Python support matrix — [Architecture L1319–L1321](ARCHITECTURE.md#L1319-L1321)
  - [ ] 30.2 Qualify real dependency integration — [Architecture L1323–L1325](ARCHITECTURE.md#L1323-L1325)
  - [ ] 30.3 Qualify browser calling contract — [Architecture L1327–L1329](ARCHITECTURE.md#L1327-L1329)
  - [ ] 30.4 Maintain critical coverage gates — [Architecture L1331–L1333](ARCHITECTURE.md#L1331-L1333)
  - [ ] 30.5 Verify source ownership and manifest — [Architecture L1335–L1337](ARCHITECTURE.md#L1335-L1337)
  - [ ] 30.6 Preserve current baseline distinctions — [Architecture L1339–L1341](ARCHITECTURE.md#L1339-L1341)
  - [ ] 30.7 Test regression branches without merging — [Architecture L1343–L1345](ARCHITECTURE.md#L1343-L1345)
  - [ ] 30.8 Add full dependency failure-injection release gate — [#89](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/89) — [Architecture L1347–L1353](ARCHITECTURE.md#L1347-L1353)
  - [x] 30.9 Record historical platform and CodeQL runs — baseline evidence only — [Architecture L1355–L1359](ARCHITECTURE.md#L1355-L1359)

### 31. Release provenance component suite and package storage (P0)

- [ ] 31.0 Release provenance component suite and package storage — [Architecture L1361–L1365](ARCHITECTURE.md#L1361-L1365)
  - [ ] 31.1 Document existing release suite — [Architecture L1367–L1369](ARCHITECTURE.md#L1367-L1369)
  - [ ] 31.2 Validate exact-candidate release gates — [Architecture L1371–L1373](ARCHITECTURE.md#L1371-L1373)
  - [ ] 31.3 Preserve component isolation — [Architecture L1375–L1377](ARCHITECTURE.md#L1375-L1377)
  - [ ] 31.4 Verify independent artifact inventory — [Architecture L1379–L1381](ARCHITECTURE.md#L1379-L1381)
  - [ ] 31.5 Qualify hybrid distribution proposal — [Architecture L1383–L1385](ARCHITECTURE.md#L1383-L1385)
  - [ ] 31.6 Optimize package hosting safely — [Architecture L1387–L1389](ARCHITECTURE.md#L1387-L1389)
  - [ ] 31.7 Preserve actual license terms — [Architecture L1391–L1393](ARCHITECTURE.md#L1391-L1393)
  - [ ] 31.8 Separate release and deployment — [Architecture L1395–L1397](ARCHITECTURE.md#L1395-L1397)
  - [ ] 31.9 Enforce release artifact provenance — [#86](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/86) — [Architecture L1399–L1405](ARCHITECTURE.md#L1399-L1405)
  - [x] 31.10 Record release and license metadata — baseline evidence only — [Architecture L1407–L1411](ARCHITECTURE.md#L1407-L1411)

### 32. Future primitives and architecture governance (P2)

- [ ] 32.0 Future primitives and architecture governance — [Architecture L1413–L1417](ARCHITECTURE.md#L1413-L1417)
  - [ ] 32.1 Maintain stable requirement IDs — [Architecture L1419–L1421](ARCHITECTURE.md#L1419-L1421)
  - [ ] 32.2 Keep product boundaries explicit — [Architecture L1423–L1425](ARCHITECTURE.md#L1423-L1425)
  - [ ] 32.3 Evaluate richer migration tooling — [Architecture L1427–L1429](ARCHITECTURE.md#L1427-L1429)
  - [ ] 32.4 Evaluate generated SDK and OpenAPI tooling — [Architecture L1431–L1433](ARCHITECTURE.md#L1431-L1433)
  - [ ] 32.5 Evaluate durable broker and object store — [Architecture L1435–L1437](ARCHITECTURE.md#L1435-L1437)
  - [ ] 32.6 Define v1 readiness without commitment — [Architecture L1439–L1441](ARCHITECTURE.md#L1439-L1441)
  - [ ] 32.7 Record evidence and decisions — [Architecture L1443–L1445](ARCHITECTURE.md#L1443-L1445)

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
