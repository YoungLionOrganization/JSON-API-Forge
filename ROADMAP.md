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
| Remote trust and data | 10–17, 29 | Secure endpoint/session, bounded requests, scoped collaboration/read-only data and safe transfers |
| UX, templates and extensions | 5–6, 9, 18–25 | Typed editor, templates verified against server, trusted plugin activation, responsive and accessible UI |
| Build and delivery | 26–28 | Six targets, exact-source contract, real clean install/upgrade and artifact provenance |
| Future product | 30 | Owner-approved direction only; governance applies everywhere |

Dependencies: 2/3→4; 3/7→8/9; 10/11→12→13–17; 19/20→21/22; 18→server fixtures; 26→27→28; 24/25/29/30 throughout.

## Verification plan

### 1. Native application shell and component boundaries (P0)

- [ ] 1.0 Native application shell and component boundaries — [Architecture L39–L43](ARCHITECTURE.md#L39-L43)
  - [ ] 1.1 Own desktop session in MainWindow — [Architecture L45–L47](ARCHITECTURE.md#L45-L47)
  - [ ] 1.2 Separate local and remote workspace — [Architecture L49–L51](ARCHITECTURE.md#L49-L51)
  - [ ] 1.3 Preserve unsaved document on navigation — [Architecture L53–L55](ARCHITECTURE.md#L53-L55)
  - [ ] 1.4 Define application startup and shutdown — [Architecture L57–L59](ARCHITECTURE.md#L57-L59)
  - [ ] 1.5 Qualify optional Qt modules — [Architecture L61–L63](ARCHITECTURE.md#L61-L63)
  - [ ] 1.6 Preserve component ownership — [Architecture L65–L67](ARCHITECTURE.md#L65-L67)
  - [ ] 1.7 Document native build baseline — [Architecture L69–L71](ARCHITECTURE.md#L69-L71)
  - [x] 1.8 Record native build configuration — baseline evidence only — [Architecture L73–L77](ARCHITECTURE.md#L73-L77)

### 2. Local workspace filesystem and project creation (P0)

- [ ] 2.0 Local workspace filesystem and project creation — [Architecture L79–L83](ARCHITECTURE.md#L79-L83)
  - [ ] 2.1 Resolve selected workspace root safely — [Architecture L85–L87](ARCHITECTURE.md#L85-L87)
  - [ ] 2.2 Allow only declared document categories — [Architecture L89–L91](ARCHITECTURE.md#L89-L91)
  - [ ] 2.3 Stage local saves atomically — [Architecture L93–L95](ARCHITECTURE.md#L93-L95)
  - [ ] 2.4 Detect inaccessible or changed files — [Architecture L97–L99](ARCHITECTURE.md#L97-L99)
  - [ ] 2.5 Scope local project actions — [Architecture L101–L103](ARCHITECTURE.md#L101-L103)
  - [ ] 2.6 Qualify cross-platform paths — [Architecture L105–L107](ARCHITECTURE.md#L105-L107)
  - [ ] 2.7 Prevent external local document changes from being overwritten — [#141](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/141) — [Architecture L109–L115](ARCHITECTURE.md#L109-L115)
  - [ ] 2.8 Bound local document loading before allocating buffers — [#142](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/142) — [Architecture L117–L123](ARCHITECTURE.md#L117-L123)
  - [ ] 2.9 Enforce local workspace filesystem confinement — [#143](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/143) — [Architecture L125–L131](ARCHITECTURE.md#L125-L131)
  - [ ] 2.10 Make local project creation transactional — [#147](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/147) — [Architecture L133–L139](ARCHITECTURE.md#L133-L139)

### 3. Document codec JSON and authoritative validation (P0)

- [ ] 3.0 Document codec JSON and authoritative validation — [Architecture L141–L145](ARCHITECTURE.md#L141-L145)
  - [ ] 3.1 Keep document bytes and revision consistent — [Architecture L147–L149](ARCHITECTURE.md#L147-L149)
  - [ ] 3.2 Bound parser resources — [Architecture L151–L153](ARCHITECTURE.md#L151-L153)
  - [ ] 3.3 Preserve JSON type fidelity — [Architecture L155–L157](ARCHITECTURE.md#L155-L157)
  - [ ] 3.4 Separate structural and semantic validation — [Architecture L159–L161](ARCHITECTURE.md#L159-L161)
  - [ ] 3.5 Pin schema compatibility — [Architecture L163–L165](ARCHITECTURE.md#L163-L165)
  - [ ] 3.6 Retain source and error identity — [Architecture L167–L169](ARCHITECTURE.md#L167-L169)
  - [ ] 3.7 Reject ambiguous duplicate JSON object members before editing — [#144](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/144) — [Architecture L171–L177](ARCHITECTURE.md#L171-L177)
  - [ ] 3.8 Validate UTF-8 before converting local documents to editor text — [#145](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/145) — [Architecture L179–L185](ARCHITECTURE.md#L179-L185)
  - [ ] 3.9 Validate local projects against authoritative server schemas — [#148](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/148) — [Architecture L187–L193](ARCHITECTURE.md#L187-L193)

### 4. Document transactions revisions and recovery (P0)

- [ ] 4.0 Document transactions revisions and recovery — [Architecture L195–L199](ARCHITECTURE.md#L195-L199)
  - [ ] 4.1 Model base working and remote revisions — [Architecture L201–L203](ARCHITECTURE.md#L201-L203)
  - [ ] 4.2 Serialize save ownership — [Architecture L205–L207](ARCHITECTURE.md#L205-L207)
  - [ ] 4.3 Guard local and remote conflict handling — [Architecture L209–L211](ARCHITECTURE.md#L209-L211)
  - [ ] 4.4 Preserve mode-specific undo contract — [Architecture L213–L215](ARCHITECTURE.md#L213-L215)
  - [ ] 4.5 Define recovery journal policy — [Architecture L217–L219](ARCHITECTURE.md#L217-L219)
  - [ ] 4.6 Test failure after commit — [Architecture L221–L223](ARCHITECTURE.md#L221-L223)
  - [ ] 4.7 Add crash-recovery journal for unsaved documents — [#146](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/146) — [Architecture L225–L231](ARCHITECTURE.md#L225-L231)
  - [ ] 4.8 Provide explicit three-way merge for remote revision conflicts — [#149](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/149) — [Architecture L233–L239](ARCHITECTURE.md#L233-L239)
  - [ ] 4.9 Verify cross-mode undo and redo semantics — [#150](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/150) — [Architecture L241–L247](ARCHITECTURE.md#L241-L247)

### 5. Code editor and diagnostics (P1)

- [ ] 5.0 Code editor and diagnostics — [Architecture L249–L253](ARCHITECTURE.md#L249-L253)
  - [ ] 5.1 Preserve native code editing — [Architecture L255–L257](ARCHITECTURE.md#L255-L257)
  - [ ] 5.2 Map validation to source positions — [Architecture L259–L261](ARCHITECTURE.md#L259-L261)
  - [ ] 5.3 Support bounded large-document experience — [Architecture L263–L265](ARCHITECTURE.md#L263-L265)
  - [ ] 5.4 Keep editing and validation distinct — [Architecture L267–L269](ARCHITECTURE.md#L267-L269)
  - [ ] 5.5 Provide search and navigation direction — [Architecture L271–L273](ARCHITECTURE.md#L271-L273)
  - [ ] 5.6 Qualify accessibility and editor shortcuts — [Architecture L275–L277](ARCHITECTURE.md#L275-L277)
  - [ ] 5.7 Expose validation errors inline in the code editor — [#161](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/161) — [Architecture L279–L285](ARCHITECTURE.md#L279-L285)

### 6. Visual designer typed form and document tree (P1)

- [ ] 6.0 Visual designer typed form and document tree — [Architecture L287–L291](ARCHITECTURE.md#L287-L291)
  - [ ] 6.1 Preserve searchable component palette — [Architecture L293–L295](ARCHITECTURE.md#L293-L295)
  - [ ] 6.2 Keep recursive outline identity — [Architecture L297–L299](ARCHITECTURE.md#L297-L299)
  - [ ] 6.3 Validate typed property editor — [Architecture L301–L303](ARCHITECTURE.md#L301-L303)
  - [ ] 6.4 Qualify duplicate and array operations — [Architecture L305–L307](ARCHITECTURE.md#L305-L307)
  - [ ] 6.5 Maintain shared code/visual document — [Architecture L309–L311](ARCHITECTURE.md#L309-L311)
  - [ ] 6.6 Bound designer history and rendering — [Architecture L313–L315](ARCHITECTURE.md#L313-L315)
  - [ ] 6.7 Verify drag/drop and keyboard alternatives — [Architecture L317–L319](ARCHITECTURE.md#L317-L319)
  - [ ] 6.8 Bound visual designer undo history by bytes — [#151](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/151) — [Architecture L321–L327](ARCHITECTURE.md#L321-L327)
  - [ ] 6.9 Virtualize or incrementally update the visual document tree — [#152](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/152) — [Architecture L329–L335](ARCHITECTURE.md#L329-L335)
  - [ ] 6.10 Support safe structural renaming in the visual designer — [#160](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/160) — [Architecture L337–L343](ARCHITECTURE.md#L337-L343)

### 7. Graph document schema and model invariants (P0)

- [ ] 7.0 Graph document schema and model invariants — [Architecture L345–L349](ARCHITECTURE.md#L345-L349)
  - [ ] 7.1 Preserve graph storage contract — [Architecture L351–L353](ARCHITECTURE.md#L351-L353)
  - [ ] 7.2 Validate node and edge identity — [Architecture L355–L357](ARCHITECTURE.md#L355-L357)
  - [ ] 7.3 Reject cycles and invalid fan-in — [Architecture L359–L361](ARCHITECTURE.md#L359-L361)
  - [ ] 7.4 Separate executable and design nodes — [Architecture L363–L365](ARCHITECTURE.md#L363-L365)
  - [ ] 7.5 Qualify graph import and recovery — [Architecture L367–L369](ARCHITECTURE.md#L367-L369)
  - [ ] 7.6 Maintain canonical graph schema parity — [Architecture L371–L373](ARCHITECTURE.md#L371-L373)
  - [ ] 7.7 Validate graph property schemas before compilation — [#154](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/154) — [Architecture L375–L381](ARCHITECTURE.md#L375-L381)
  - [ ] 7.8 Add graph schema version migration and recovery — [#155](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/155) — [Architecture L383–L389](ARCHITECTURE.md#L383-L389)
  - [ ] 7.9 Validate graph port compatibility in the connection UI — [#156](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/156) — [Architecture L391–L397](ARCHITECTURE.md#L391-L397)
  - [x] 7.10 Record graph design boundary — baseline evidence only — [Architecture L399–L403](ARCHITECTURE.md#L399-L403)

### 8. Graph compiler and operation preview (P0)

- [ ] 8.0 Graph compiler and operation preview — [Architecture L405–L409](ARCHITECTURE.md#L405-L409)
  - [ ] 8.1 Compile deterministic config fragment — [Architecture L411–L413](ARCHITECTURE.md#L411-L413)
  - [ ] 8.2 Reject unsupported graph semantics — [Architecture L415–L417](ARCHITECTURE.md#L415-L417)
  - [ ] 8.3 Validate authorization and effect intent — [Architecture L419–L421](ARCHITECTURE.md#L419-L421)
  - [ ] 8.4 Separate preview and apply — [Architecture L423–L425](ARCHITECTURE.md#L423-L425)
  - [ ] 8.5 Qualify compile server contract — [Architecture L427–L429](ARCHITECTURE.md#L427-L429)
  - [ ] 8.6 Define compiler extension policy — [Architecture L431–L433](ARCHITECTURE.md#L431-L433)
  - [ ] 8.7 Make graph compilation diagnostics traceable to source nodes — [#157](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/157) — [Architecture L435–L441](ARCHITECTURE.md#L435-L441)

### 9. Graph interaction undo and layout (P1)

- [ ] 9.0 Graph interaction undo and layout — [Architecture L443–L447](ARCHITECTURE.md#L443-L447)
  - [ ] 9.1 Preserve native canvas navigation — [Architecture L449–L451](ARCHITECTURE.md#L449-L451)
  - [ ] 9.2 Define editing transaction boundaries — [Architecture L453–L455](ARCHITECTURE.md#L453-L455)
  - [ ] 9.3 Qualify wire interaction — [Architecture L457–L459](ARCHITECTURE.md#L457-L459)
  - [ ] 9.4 Preserve graph selection and viewport — [Architecture L461–L463](ARCHITECTURE.md#L461-L463)
  - [ ] 9.5 Bound scene resources — [Architecture L465–L467](ARCHITECTURE.md#L465-L467)
  - [ ] 9.6 Qualify deterministic auto layout — [Architecture L469–L471](ARCHITECTURE.md#L469-L471)
  - [ ] 9.7 Qualify clipboard as untrusted graph fragment — [Architecture L473–L475](ARCHITECTURE.md#L473-L475)
  - [ ] 9.8 Add graph editor undo and redo transactions — [#153](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/153) — [Architecture L477–L483](ARCHITECTURE.md#L477-L483)
  - [ ] 9.9 Make graph auto-layout deterministic and collision-aware — [#158](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/158) — [Architecture L485–L491](ARCHITECTURE.md#L485-L491)
  - [ ] 9.10 Add graph clipboard copy and paste with identity remapping — [#159](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/159) — [Architecture L493–L499](ARCHITECTURE.md#L493-L499)

### 10. Remote connection profiles and TLS trust (P0)

- [ ] 10.0 Remote connection profiles and TLS trust — [Architecture L501–L505](ARCHITECTURE.md#L501-L505)
  - [ ] 10.1 Validate endpoint canonical identity — [Architecture L507–L509](ARCHITECTURE.md#L507-L509)
  - [ ] 10.2 Separate saved preferences from secrets — [Architecture L511–L513](ARCHITECTURE.md#L511-L513)
  - [ ] 10.3 Reject insecure transport downgrade — [Architecture L515–L517](ARCHITECTURE.md#L515-L517)
  - [ ] 10.4 Handle cPanel cold start honestly — [Architecture L519–L521](ARCHITECTURE.md#L519-L521)
  - [ ] 10.5 Freeze origin and session generation — [Architecture L523–L525](ARCHITECTURE.md#L523-L525)
  - [ ] 10.6 Qualify connection diagnostics — [Architecture L527–L529](ARCHITECTURE.md#L527-L529)
  - [ ] 10.7 Add typed connection profile and secret storage policy — [#163](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/163) — [Architecture L531–L537](ARCHITECTURE.md#L531-L537)
  - [ ] 10.8 Allow explicit trusted enterprise CA configuration — [#164](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/164) — [Architecture L539–L545](ARCHITECTURE.md#L539-L545)

### 11. ApiClient transport scheduling and response contract (P0)

- [ ] 11.0 ApiClient transport scheduling and response contract — [Architecture L547–L551](ARCHITECTURE.md#L547-L551)
  - [ ] 11.1 Encode route segments safely — [Architecture L553–L555](ARCHITECTURE.md#L553-L555)
  - [ ] 11.2 Separate safe retry from mutation — [Architecture L557–L559](ARCHITECTURE.md#L557-L559)
  - [ ] 11.3 Apply generation-aware request ownership — [Architecture L561–L563](ARCHITECTURE.md#L561-L563)
  - [ ] 11.4 Bound network input and aggregate buffers — [Architecture L565–L567](ARCHITECTURE.md#L565-L567)
  - [ ] 11.5 Validate response before state changes — [Architecture L569–L571](ARCHITECTURE.md#L569-L571)
  - [ ] 11.6 Qualify timeout and retry preferences — [Architecture L573–L575](ARCHITECTURE.md#L573-L575)
  - [ ] 11.7 Propagate request correlation — [Architecture L577–L579](ARCHITECTURE.md#L577-L579)
  - [ ] 11.8 Honor server throttling hints for safe GET retries — [#165](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/165) — [Architecture L581–L587](ARCHITECTURE.md#L581-L587)
  - [ ] 11.9 Enforce total API request deadline across retries — [#166](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/166) — [Architecture L589–L595](ARCHITECTURE.md#L589-L595)
  - [ ] 11.10 Bound aggregate concurrent response buffers — [#167](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/167) — [Architecture L597–L603](ARCHITECTURE.md#L597-L603)
  - [ ] 11.11 Validate response shape per API operation — [#168](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/168) — [Architecture L605–L611](ARCHITECTURE.md#L605-L611)
  - [ ] 11.12 Add operation-level request correlation diagnostics — [#170](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/170) — [Architecture L613–L619](ARCHITECTURE.md#L613-L619)
  - [x] 11.13 Record transport preference defaults — baseline evidence only — [Architecture L621–L625](ARCHITECTURE.md#L621-L625)

### 12. Authentication sessions founder and recovery (P0)

- [ ] 12.0 Authentication sessions founder and recovery — [Architecture L627–L631](ARCHITECTURE.md#L627-L631)
  - [ ] 12.1 Keep Founder setup one time — [Architecture L633–L635](ARCHITECTURE.md#L633-L635)
  - [ ] 12.2 Qualify worker login and invitation — [Architecture L637–L639](ARCHITECTURE.md#L637-L639)
  - [ ] 12.3 Adopt validated session only — [Architecture L641–L643](ARCHITECTURE.md#L641-L643)
  - [ ] 12.4 Handle 401 and expired credentials — [Architecture L645–L647](ARCHITECTURE.md#L645-L647)
  - [ ] 12.5 Qualify logout and disconnect — [Architecture L649–L651](ARCHITECTURE.md#L649-L651)
  - [ ] 12.6 Keep UI permission hints nonauthoritative — [Architecture L653–L655](ARCHITECTURE.md#L653-L655)
  - [ ] 12.7 Make authentication expiry recovery preserve unsaved work — [#169](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/169) — [Architecture L657–L663](ARCHITECTURE.md#L657-L663)

### 13. Project browser navigation and remote validation (P1)

- [ ] 13.0 Project browser navigation and remote validation — [Architecture L665–L669](ARCHITECTURE.md#L665-L669)
  - [ ] 13.1 Preserve project/document selection — [Architecture L671–L673](ARCHITECTURE.md#L671-L673)
  - [ ] 13.2 Validate project and document listing — [Architecture L675–L677](ARCHITECTURE.md#L675-L677)
  - [ ] 13.3 Qualify remote document save lifecycle — [Architecture L679–L681](ARCHITECTURE.md#L679-L681)
  - [ ] 13.4 Handle server-disabled features — [Architecture L683–L685](ARCHITECTURE.md#L683-L685)
  - [ ] 13.5 Provide scoped remote project creation — [Architecture L687–L689](ARCHITECTURE.md#L687-L689)
  - [ ] 13.6 Qualify workspace switching and cancel — [Architecture L691–L693](ARCHITECTURE.md#L691-L693)
  - [ ] 13.7 Preserve editor navigation state when refreshing document lists — [#162](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/162) — [Architecture L695–L701](ARCHITECTURE.md#L695-L701)

### 14. Team roles member administration and invitations (P0)

- [ ] 14.0 Team roles member administration and invitations — [Architecture L703–L707](ARCHITECTURE.md#L703-L707)
  - [ ] 14.1 Display member profile and effective scope — [Architecture L709–L711](ARCHITECTURE.md#L709-L711)
  - [ ] 14.2 Create delegated roles within bounds — [Architecture L713–L715](ARCHITECTURE.md#L713-L715)
  - [ ] 14.3 Update memberships transactionally — [Architecture L717–L719](ARCHITECTURE.md#L717-L719)
  - [ ] 14.4 Protect invitation lifecycle — [Architecture L721–L723](ARCHITECTURE.md#L721-L723)
  - [ ] 14.5 Qualify Founder restrictions — [Architecture L725–L727](ARCHITECTURE.md#L725-L727)
  - [ ] 14.6 Expose safe audit review — [Architecture L729–L731](ARCHITECTURE.md#L729-L731)
  - [ ] 14.7 Protect invitation tokens copied to clipboard — [#187](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/187) — [Architecture L733–L739](ARCHITECTURE.md#L733-L739)

### 15. Spaces chat notes and collaboration (P1)

- [ ] 15.0 Spaces chat notes and collaboration — [Architecture L741–L745](ARCHITECTURE.md#L741-L745)
  - [ ] 15.1 Qualify spaces availability — [Architecture L747–L749](ARCHITECTURE.md#L747-L749)
  - [ ] 15.2 Preserve room identity — [Architecture L751–L753](ARCHITECTURE.md#L751-L753)
  - [ ] 15.3 Keep composer pinned and responsive — [Architecture L755–L757](ARCHITECTURE.md#L755-L757)
  - [ ] 15.4 Qualify notes editing — [Architecture L759–L761](ARCHITECTURE.md#L759-L761)
  - [ ] 15.5 Validate rich message display — [Architecture L763–L765](ARCHITECTURE.md#L763-L765)
  - [ ] 15.6 Bound refresh and background work — [Architecture L767–L769](ARCHITECTURE.md#L767-L769)
  - [ ] 15.7 Add complete collaboration message history navigation — [#186](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/186) — [Architecture L771–L777](ARCHITECTURE.md#L771-L777)

### 16. Attachment transfers and local file safety (P0)

- [ ] 16.0 Attachment transfers and local file safety — [Architecture L779–L783](ARCHITECTURE.md#L779-L783)
  - [ ] 16.1 Select explicit local file — [Architecture L785–L787](ARCHITECTURE.md#L785-L787)
  - [ ] 16.2 Bound transfer and progress — [Architecture L789–L791](ARCHITECTURE.md#L789-L791)
  - [ ] 16.3 Validate download destination — [Architecture L793–L795](ARCHITECTURE.md#L793-L795)
  - [ ] 16.4 Verify integrity and outcome — [Architecture L797–L799](ARCHITECTURE.md#L797-L799)
  - [ ] 16.5 Keep attachments scoped — [Architecture L801–L803](ARCHITECTURE.md#L801-L803)
  - [ ] 16.6 Qualify concurrent transfer shutdown — [Architecture L805–L807](ARCHITECTURE.md#L805-L807)

### 17. Read-only database browser and audit (P0)

- [ ] 17.0 Read-only database browser and audit — [Architecture L809–L813](ARCHITECTURE.md#L809-L813)
  - [ ] 17.1 Expose only server-declared resources — [Architecture L815–L817](ARCHITECTURE.md#L815-L817)
  - [ ] 17.2 Validate table and column metadata — [Architecture L819–L821](ARCHITECTURE.md#L819-L821)
  - [ ] 17.3 Bound page retrieval and rendering — [Architecture L823–L825](ARCHITECTURE.md#L823-L825)
  - [ ] 17.4 Preserve ordering and pagination context — [Architecture L827–L829](ARCHITECTURE.md#L827-L829)
  - [ ] 17.5 Qualify audit filters and access — [Architecture L831–L833](ARCHITECTURE.md#L831-L833)
  - [ ] 17.6 Test read-only guarantee — [Architecture L835–L837](ARCHITECTURE.md#L835-L837)
  - [ ] 17.7 Add database browser pagination and stable row identity — [#188](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/188) — [Architecture L839–L845](ARCHITECTURE.md#L839-L845)

### 18. Voice video calls and WebEngine lifecycle (P1)

- [ ] 18.0 Voice video calls and WebEngine lifecycle — [Architecture L847–L851](ARCHITECTURE.md#L847-L851)
  - [ ] 18.1 Use scoped one-time call ticket — [Architecture L853–L855](ARCHITECTURE.md#L853-L855)
  - [ ] 18.2 Qualify embedded call surface — [Architecture L857–L859](ARCHITECTURE.md#L857-L859)
  - [ ] 18.3 Qualify system browser fallback — [Architecture L861–L863](ARCHITECTURE.md#L861-L863)
  - [ ] 18.4 Validate call lifecycle — [Architecture L865–L867](ARCHITECTURE.md#L865-L867)
  - [ ] 18.5 Distinguish signaling and media capabilities — [Architecture L869–L871](ARCHITECTURE.md#L869-L871)
  - [ ] 18.6 Verify physical devices and browser fixture — [Architecture L873–L875](ARCHITECTURE.md#L873-L875)
  - [x] 18.7 Record template catalog scope — baseline evidence only — [Architecture L877–L881](ARCHITECTURE.md#L877-L881)

### 19. Template catalog generation and server validation (P1)

- [ ] 19.0 Template catalog generation and server validation — [Architecture L883–L887](ARCHITECTURE.md#L883-L887)
  - [ ] 19.1 Preserve eight bundled templates — [Architecture L889–L891](ARCHITECTURE.md#L889-L891)
  - [ ] 19.2 Validate template parameters — [Architecture L893–L895](ARCHITECTURE.md#L893-L895)
  - [ ] 19.3 Stage manifest fragments graph runbook — [Architecture L897–L899](ARCHITECTURE.md#L897-L899)
  - [ ] 19.4 Align graph and schema versions — [Architecture L901–L903](ARCHITECTURE.md#L901-L903)
  - [ ] 19.5 Verify template boot and endpoint smoke — [Architecture L905–L907](ARCHITECTURE.md#L905-L907)
  - [ ] 19.6 Keep templates maintainable — [Architecture L909–L911](ARCHITECTURE.md#L909-L911)
  - [ ] 19.7 Validate template catalog schema and version compatibility — [#183](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/183) — [Architecture L913–L919](ARCHITECTURE.md#L913-L919)
  - [ ] 19.8 Make template generation rollback and collision handling explicit — [#184](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/184) — [Architecture L921–L927](ARCHITECTURE.md#L921-L927)
  - [ ] 19.9 Add reproducible template server contract fixtures — [#185](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/185) — [Architecture L929–L935](ARCHITECTURE.md#L929-L935)
  - [x] 19.10 Record plugin API v2 header — baseline evidence only — [Architecture L937–L941](ARCHITECTURE.md#L937-L941)

### 20. Native plugin SDK and host contract (P0)

- [ ] 20.0 Native plugin SDK and host contract — [Architecture L943–L947](ARCHITECTURE.md#L943-L947)
  - [ ] 20.1 Document existing API v2 — [Architecture L949–L951](ARCHITECTURE.md#L949-L951)
  - [ ] 20.2 Validate manifest and native identity — [Architecture L953–L955](ARCHITECTURE.md#L953-L955)
  - [ ] 20.3 Separate advisory and enforceable permissions — [Architecture L957–L959](ARCHITECTURE.md#L957-L959)
  - [ ] 20.4 Define host contribution ownership — [Architecture L961–L963](ARCHITECTURE.md#L961-L963)
  - [ ] 20.5 Qualify ABI compatibility — [Architecture L965–L967](ARCHITECTURE.md#L965-L967)
  - [ ] 20.6 Maintain minimal SDK examples — [Architecture L969–L971](ARCHITECTURE.md#L969-L971)
  - [ ] 20.7 Make native plugin ABI compatibility checks actionable — [#178](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/178) — [Architecture L973–L979](ARCHITECTURE.md#L973-L979)
  - [ ] 20.8 Clarify native plugin permissions and trust boundaries — [#179](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/179) — [Architecture L981–L987](ARCHITECTURE.md#L981-L987)
  - [x] 20.9 Record documented archive limits — baseline evidence only — [Architecture L989–L993](ARCHITECTURE.md#L989-L993)

### 21. Plugin installation archive integrity and portability (P0)

- [ ] 21.0 Plugin installation archive integrity and portability — [Architecture L995–L999](ARCHITECTURE.md#L995-L999)
  - [ ] 21.1 Preserve archive limits — [Architecture L1001–L1003](ARCHITECTURE.md#L1001-L1003)
  - [ ] 21.2 Confine extraction to managed root — [Architecture L1005–L1007](ARCHITECTURE.md#L1005-L1007)
  - [ ] 21.3 Verify package and binary digest — [Architecture L1009–L1011](ARCHITECTURE.md#L1009-L1011)
  - [ ] 21.4 Stage package before publication — [Architecture L1013–L1015](ARCHITECTURE.md#L1013-L1015)
  - [ ] 21.5 Keep plugin upgrade explicit — [Architecture L1017–L1019](ARCHITECTURE.md#L1017-L1019)
  - [ ] 21.6 Bound archive work and cancellation — [Architecture L1021–L1023](ARCHITECTURE.md#L1021-L1023)
  - [ ] 21.7 Qualify malformed and cross-platform fixtures — [Architecture L1025–L1027](ARCHITECTURE.md#L1025-L1027)
  - [ ] 21.8 Verify independent plugin publisher authenticity — [#174](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/174) — [Architecture L1029–L1035](ARCHITECTURE.md#L1029-L1035)
  - [ ] 21.9 Make plugin upgrades transactional with rollback — [#175](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/175) — [Architecture L1037–L1043](ARCHITECTURE.md#L1037-L1043)
  - [ ] 21.10 Fuzz ZIP parsing and decompression boundaries — [#180](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/180) — [Architecture L1045–L1051](ARCHITECTURE.md#L1045-L1051)
  - [ ] 21.11 Test plugin installation portability of filenames — [#181](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/181) — [Architecture L1053–L1059](ARCHITECTURE.md#L1053-L1059)
  - [ ] 21.12 Bound plugin archive import UI latency — [#182](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/182) — [Architecture L1061–L1067](ARCHITECTURE.md#L1061-L1067)

### 22. Plugin activation safe mode and unload lifecycle (P0)

- [ ] 22.0 Plugin activation safe mode and unload lifecycle — [Architecture L1069–L1073](ARCHITECTURE.md#L1069-L1073)
  - [ ] 22.1 Require explicit per-ID enablement — [Architecture L1075–L1077](ARCHITECTURE.md#L1075-L1077)
  - [ ] 22.2 Track initialization phases — [Architecture L1079–L1081](ARCHITECTURE.md#L1079-L1081)
  - [ ] 22.3 Protect startup recovery — [Architecture L1083–L1085](ARCHITECTURE.md#L1083-L1085)
  - [ ] 22.4 Define shutdown ordering — [Architecture L1087–L1089](ARCHITECTURE.md#L1087-L1089)
  - [ ] 22.5 Qualify native failure limitations — [Architecture L1091–L1093](ARCHITECTURE.md#L1091-L1093)
  - [ ] 22.6 Maintain disable/uninstall and cleanup — [Architecture L1095–L1097](ARCHITECTURE.md#L1095-L1097)
  - [ ] 22.7 Handle native plugin unload failures explicitly — [#176](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/176) — [Architecture L1099–L1105](ARCHITECTURE.md#L1099-L1105)
  - [ ] 22.8 Provide safe mode for native plugin startup failures — [#177](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/177) — [Architecture L1107–L1113](ARCHITECTURE.md#L1107-L1113)

### 23. Forge-backed plugin catalog client (P1)

- [ ] 23.0 Forge-backed plugin catalog client — [Architecture L1115–L1119](ARCHITECTURE.md#L1115-L1119)
  - [ ] 23.1 Preserve catalog as metadata source — [Architecture L1121–L1123](ARCHITECTURE.md#L1121-L1123)
  - [ ] 23.2 Validate catalog origin and package URLs — [Architecture L1125–L1127](ARCHITECTURE.md#L1125-L1127)
  - [ ] 23.3 Bound response and page policy — [Architecture L1129–L1131](ARCHITECTURE.md#L1129-L1131)
  - [ ] 23.4 Separate catalog from publisher trust — [Architecture L1133–L1135](ARCHITECTURE.md#L1133-L1135)
  - [ ] 23.5 Qualify refresh lifecycle — [Architecture L1137–L1139](ARCHITECTURE.md#L1137-L1139)
  - [ ] 23.6 Provide detailed compatibility display — [Architecture L1141–L1143](ARCHITECTURE.md#L1141-L1143)
  - [ ] 23.7 Make plugin catalog fetch generation-aware — [#171](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/171) — [Architecture L1145–L1151](ARCHITECTURE.md#L1145-L1151)
  - [ ] 23.8 Guarantee one terminal outcome per catalog request — [#172](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/172) — [Architecture L1153–L1159](ARCHITECTURE.md#L1153-L1159)
  - [ ] 23.9 Add catalog pagination and bounded refresh policy — [#173](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/173) — [Architecture L1161–L1167](ARCHITECTURE.md#L1161-L1167)

### 24. Python SDK panel and generated examples (P1)

- [ ] 24.0 Python SDK panel and generated examples — [Architecture L1169–L1173](ARCHITECTURE.md#L1169-L1173)
  - [ ] 24.1 Generate typed sync/async snippets — [Architecture L1175–L1177](ARCHITECTURE.md#L1175-L1177)
  - [ ] 24.2 Generate enterprise routing safely — [Architecture L1179–L1181](ARCHITECTURE.md#L1179-L1181)
  - [ ] 24.3 Generate optional YoungLion/DDM snippets — [Architecture L1183–L1185](ARCHITECTURE.md#L1183-L1185)
  - [ ] 24.4 Keep secrets outside generated code — [Architecture L1187–L1189](ARCHITECTURE.md#L1187-L1189)
  - [ ] 24.5 Execute interpreter without shell — [Architecture L1191–L1193](ARCHITECTURE.md#L1191-L1193)
  - [ ] 24.6 Qualify installed SDK checks — [Architecture L1195–L1197](ARCHITECTURE.md#L1195-L1197)
  - [ ] 24.7 Align local HTTP policy — [Architecture L1199–L1201](ARCHITECTURE.md#L1199-L1201)
  - [ ] 24.8 Bound Python subprocess output during SDK checks — [#189](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/189) — [Architecture L1203–L1209](ARCHITECTURE.md#L1203-L1209)
  - [ ] 24.9 Align generated Python snippets with endpoint security settings — [#190](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/190) — [Architecture L1211–L1217](ARCHITECTURE.md#L1211-L1217)

### 25. Design system accessibility and settings (P1)

- [ ] 25.0 Design system accessibility and settings — [Architecture L1219–L1223](ARCHITECTURE.md#L1219-L1223)
  - [ ] 25.1 Preserve Amber Gold and Graphite Gray — [Architecture L1225–L1227](ARCHITECTURE.md#L1225-L1227)
  - [ ] 25.2 Qualify responsive shell — [Architecture L1229–L1231](ARCHITECTURE.md#L1229-L1231)
  - [ ] 25.3 Plan complete Light/Dark/System support — [Architecture L1233–L1235](ARCHITECTURE.md#L1233-L1235)
  - [ ] 25.4 Plan localization pipeline — [Architecture L1237–L1239](ARCHITECTURE.md#L1237-L1239)
  - [ ] 25.5 Qualify bounded settings — [Architecture L1241–L1243](ARCHITECTURE.md#L1241-L1243)
  - [ ] 25.6 Qualify keyboard and reduced motion — [Architecture L1245–L1247](ARCHITECTURE.md#L1245-L1247)
  - [ ] 25.7 Maintain consistent error/loading states — [Architecture L1249–L1251](ARCHITECTURE.md#L1249-L1251)

### 26. Performance resource ownership and responsiveness (P1)

- [ ] 26.0 Performance resource ownership and responsiveness — [Architecture L1253–L1257](ARCHITECTURE.md#L1253-L1257)
  - [ ] 26.1 Establish workload and metrics — [Architecture L1259–L1261](ARCHITECTURE.md#L1259-L1261)
  - [ ] 26.2 Offload bounded eligible work — [Architecture L1263–L1265](ARCHITECTURE.md#L1263-L1265)
  - [ ] 26.3 Lazy load optional modules — [Architecture L1267–L1269](ARCHITECTURE.md#L1267-L1269)
  - [ ] 26.4 Unload inactive resources — [Architecture L1271–L1273](ARCHITECTURE.md#L1271-L1273)
  - [ ] 26.5 Use adaptive selection only after profiling — [Architecture L1275–L1277](ARCHITECTURE.md#L1275-L1277)
  - [ ] 26.6 Bound request and task queues — [Architecture L1279–L1281](ARCHITECTURE.md#L1279-L1281)
  - [ ] 26.7 Measure native performance separately — [Architecture L1283–L1285](ARCHITECTURE.md#L1283-L1285)
  - [x] 26.8 Record historical CI evidence — baseline evidence only — [Architecture L1287–L1291](ARCHITECTURE.md#L1287-L1291)

### 27. Cross-platform build tests and server contract (P0)

- [ ] 27.0 Cross-platform build tests and server contract — [Architecture L1293–L1297](ARCHITECTURE.md#L1293-L1297)
  - [ ] 27.1 Qualify clean C++20 build — [Architecture L1299–L1301](ARCHITECTURE.md#L1299-L1301)
  - [ ] 27.2 Maintain core and UI tests — [Architecture L1303–L1305](ARCHITECTURE.md#L1303-L1305)
  - [ ] 27.3 Run pinned main server contract — [Architecture L1307–L1309](ARCHITECTURE.md#L1307-L1309)
  - [ ] 27.4 Qualify six native build targets — [Architecture L1311–L1313](ARCHITECTURE.md#L1311-L1313)
  - [ ] 27.5 Maintain sanitizers and CodeQL — [Architecture L1315–L1317](ARCHITECTURE.md#L1315-L1317)
  - [ ] 27.6 Verify ownership and manifest — [Architecture L1319–L1321](ARCHITECTURE.md#L1319-L1321)
  - [ ] 27.7 Record historical build evidence — [Architecture L1323–L1325](ARCHITECTURE.md#L1323-L1325)

### 28. Installer portable packages and upgrade integrity (P0)

- [ ] 28.0 Installer portable packages and upgrade integrity — [Architecture L1327–L1331](ARCHITECTURE.md#L1327-L1331)
  - [ ] 28.1 Qualify Linux portable runtime — [Architecture L1333–L1335](ARCHITECTURE.md#L1333-L1335)
  - [ ] 28.2 Qualify Linux QtIFW tools — [Architecture L1337–L1339](ARCHITECTURE.md#L1337-L1339)
  - [ ] 28.3 Qualify Windows installer — [Architecture L1341–L1343](ARCHITECTURE.md#L1341-L1343)
  - [ ] 28.4 Qualify macOS DMG and runtime — [Architecture L1345–L1347](ARCHITECTURE.md#L1345-L1347)
  - [ ] 28.5 Preserve installer visual design — [Architecture L1349–L1351](ARCHITECTURE.md#L1349-L1351)
  - [ ] 28.6 Verify upgrades and uninstall — [Architecture L1353–L1355](ARCHITECTURE.md#L1353-L1355)
  - [ ] 28.7 Validate artifact structure and provenance — [Architecture L1357–L1359](ARCHITECTURE.md#L1357-L1359)
  - [ ] 28.8 Gate desktop releases on clean-machine installer and upgrade tests — [#191](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/191) — [Architecture L1361–L1367](ARCHITECTURE.md#L1361-L1367)
  - [x] 28.9 Record current release/license metadata — baseline evidence only — [Architecture L1369–L1373](ARCHITECTURE.md#L1369-L1373)

### 29. Release integrity distribution and license (P0)

- [ ] 29.0 Release integrity distribution and license — [Architecture L1375–L1379](ARCHITECTURE.md#L1375-L1379)
  - [ ] 29.1 Record published component baseline — [Architecture L1381–L1383](ARCHITECTURE.md#L1381-L1383)
  - [ ] 29.2 Validate exact build and publication — [Architecture L1385–L1387](ARCHITECTURE.md#L1385-L1387)
  - [ ] 29.3 Inventory runtime and notices — [Architecture L1389–L1391](ARCHITECTURE.md#L1389-L1391)
  - [ ] 29.4 Preserve license terms — [Architecture L1393–L1395](ARCHITECTURE.md#L1393-L1395)
  - [ ] 29.5 Coordinate component manifest — [Architecture L1397–L1399](ARCHITECTURE.md#L1397-L1399)
  - [ ] 29.6 Optimize distribution safely — [Architecture L1401–L1403](ARCHITECTURE.md#L1401-L1403)
  - [ ] 29.7 Document install and rollback — [Architecture L1405–L1407](ARCHITECTURE.md#L1405-L1407)

### 30. Security privacy and failure recovery (P0)

- [ ] 30.0 Security privacy and failure recovery — [Architecture L1409–L1413](ARCHITECTURE.md#L1409-L1413)
  - [ ] 30.1 Maintain trust boundary inventory — [Architecture L1415–L1417](ARCHITECTURE.md#L1415-L1417)
  - [ ] 30.2 Keep server authorization authoritative — [Architecture L1419–L1421](ARCHITECTURE.md#L1419-L1421)
  - [ ] 30.3 Protect credential and user data — [Architecture L1423–L1425](ARCHITECTURE.md#L1423-L1425)
  - [ ] 30.4 Fault-inject local and remote operations — [Architecture L1427–L1429](ARCHITECTURE.md#L1427-L1429)
  - [ ] 30.5 Qualify safe startup and rollback — [Architecture L1431–L1433](ARCHITECTURE.md#L1431-L1433)
  - [ ] 30.6 Maintain vulnerability reporting policy — [Architecture L1435–L1437](ARCHITECTURE.md#L1435-L1437)

### 31. Long-term product direction and governance (P2)

- [ ] 31.0 Long-term product direction and governance — [Architecture L1439–L1443](ARCHITECTURE.md#L1439-L1443)
  - [ ] 31.1 Maintain stable brief identities — [Architecture L1445–L1447](ARCHITECTURE.md#L1445-L1447)
  - [ ] 31.2 Plan richer visual authoring — [Architecture L1449–L1451](ARCHITECTURE.md#L1449-L1451)
  - [ ] 31.3 Plan graph extensibility safely — [Architecture L1453–L1455](ARCHITECTURE.md#L1453-L1455)
  - [ ] 31.4 Plan optional isolated extension host — [Architecture L1457–L1459](ARCHITECTURE.md#L1457-L1459)
  - [ ] 31.5 Plan richer team and project workflows — [Architecture L1461–L1463](ARCHITECTURE.md#L1461-L1463)
  - [ ] 31.6 Plan stable native release — [Architecture L1465–L1467](ARCHITECTURE.md#L1465-L1467)
  - [ ] 31.7 Respect centralized governance — [Architecture L1469–L1471](ARCHITECTURE.md#L1469-L1471)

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
