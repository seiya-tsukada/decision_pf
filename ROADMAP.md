# DecisionOps Roadmap

## Product north star

企業が自社の判断基準を定義し、AIによる判断支援を実行し、人間のレビューと実績を通じて判断プロセスを継続改善できるセルフホスト型プラットフォームを提供する。

## Current state: scaffold / MVP 0.1

- [x] React + TypeScript + Vite UI
- [x] FastAPI backend
- [x] Docker Compose local runtime
- [x] Mock provider (no external calls)
- [x] OpenRouter adapter
- [x] Jev adapter placeholder
- [x] PdM / HR initial packs
- [x] CSV preview, run, result view, CSV export
- [x] Human review endpoint
- [x] Supabase PostgreSQL idempotent initial SQL
- [ ] Supabase persistence / Auth / RLS policies
- [ ] Durable async execution and retries
- [ ] Production security hardening

## P0 — Make the MVP reliable

### Backend and data
- [ ] Replace in-memory `RUNS` with Supabase/PostgreSQL persistence.
- [ ] Add Supabase Auth and workspace membership authorization.
- [ ] Define least-privilege RLS policies for every workspace-scoped table.
- [ ] Persist datasets, decision runs, results, reviews, and audit events.
- [ ] Add criteria versioning and immutable run snapshots (`criteria_version_id`, prompt version, model, provider, schema version).
- [ ] Add migration tests against a clean Supabase/Postgres database and re-run idempotency tests.
- [ ] Validate CSV encoding, delimiter, duplicate headers, empty rows, formula injection on export, row limits, and file size.
- [ ] Add row-level error handling and partial run recovery.

### Decision engine
- [ ] Separate deterministic rules from LLM judgement.
- [ ] Implement required-field checks and explicit HOLD behavior.
- [ ] Add score normalization and documented scoring formulas per Pack.
- [ ] Validate provider responses with Pydantic/JSON Schema.
- [ ] Add timeout, retry with bounded attempts, rate limiting, concurrency control, and cost budget.
- [ ] Record model/provider metadata, prompt version, token usage, latency, and estimated cost.
- [ ] Add a golden test dataset and regression evaluation for each Pack.

### Frontend
- [ ] Add criteria editor and save/publish workflow.
- [ ] Add column mapping UI rather than assuming CSV headers match Pack keys.
- [ ] Add run progress, cancel/retry, pagination, filtering, and detail drawer.
- [ ] Add human review UI (accept / reject / needs changes) and reviewer comments.
- [ ] Add settings API integration; remove local-only provider selector illusion.
- [ ] Add accessible keyboard navigation and responsive QA.

## P1 — PdM Decision beta (first market)

- [ ] Define canonical input schema: initiative, target_segment, problem_evidence, customer_impact, business_impact, effort, strategic_fit, confidence, dependencies.
- [ ] Implement RICE and ICE as deterministic calculators, with explicit missing-data handling.
- [ ] Keep numeric scores separate from LLM qualitative review.
- [ ] Provide recommendation states: YES (candidate), NO (deprioritize), HOLD (needs evidence); document that YES is not an automatic roadmap commitment.
- [ ] Add evidence citations / source fields so each score can be traced to user-provided evidence.
- [ ] Add CSV templates and sample datasets.
- [ ] Pilot with 3–5 product teams; measure review time saved, agreement with human reviewers, HOLD rate, and usefulness of missing-evidence prompts.

## P2 — HR Evaluation Review beta (controlled pilot)

- [ ] Limit product scope to evaluation-document quality, evidence completeness, and rubric consistency.
- [ ] Do not score employee worth, rank employees, or automate hiring, firing, promotion, or compensation decisions.
- [ ] Define HR-specific prohibited attributes and data minimization rules.
- [ ] Add field-level allowlist for external AI transmission and preview exactly what will be sent.
- [ ] Add reviewer workflow, rationale traceability, and audit export.
- [ ] Test for disparate error patterns across relevant groups only where lawful, necessary, and governed; do not infer sensitive attributes.
- [ ] Conduct HR/legal/security review before processing real employee data.
- [ ] Pilot with synthetic or carefully controlled data before any production use.

## P3 — Self-hosted commercial readiness

- [ ] Add production Docker image, pinned dependencies, health checks, non-root containers, and upgrade/rollback instructions.
- [ ] Add secrets management guidance and encryption at rest for DB, backups, and stored files.
- [ ] Add configurable retention/deletion and backup restore tests.
- [ ] Add SSO (OIDC/SAML), RBAC, audit log export, and workspace isolation.
- [ ] Add admin diagnostics without collecting customer payloads.
- [ ] Publish threat model, data-flow diagram, subprocessor/provider disclosure, and security FAQ.
- [ ] Add enterprise installation support and paid custom Decision Pack onboarding.
- [ ] Decide final open-source/commercial licensing and create LICENSE / NOTICE / contributor policy.

## P4 — Decision Feedback Loop

- [ ] Capture human review verdicts and reviewer rationale separately from AI output.
- [ ] Allow users to attach outcome data after the decision (e.g. initiative outcome after 30/90 days).
- [ ] Compare recommendations with observed outcomes without treating correlation as causal proof.
- [ ] Track calibration, agreement, false positive/negative rates, HOLD rate, and rubric drift.
- [ ] Version criteria and prompt changes; support before/after evaluation on fixed datasets.
- [ ] Keep customer data inside each customer's deployment by default; no cross-customer training without explicit opt-in and contractual basis.

## Growth strategy

### Initial wedge: PdM Decision
1. Publish a free self-hosted Community edition with synthetic CSV examples.
2. Publish a practical guide: “CSVからRICE/ICE＋AIレビューを実行する”.
3. Offer a guided pilot to 3–5 product teams and independent PdMs.
4. Convert repeated custom criteria, audit, team collaboration, and integrations into paid features.
5. Build public Decision Pack examples and invite community contributions.

### Expansion: HR Evaluation Review
1. Co-design the rubric with HR domain specialists.
2. Position it as review of evaluation evidence and documentation quality, not automated employee evaluation.
3. Lead with data locality, configurable external-AI field allowlists, human review, and auditability.
4. Sell implementation, rubric design, and security onboarding as services alongside the license.

### Distribution and monetization hypotheses
- Community: free self-hosted core to reduce adoption friction.
- Professional: team collaboration, criteria versioning, integrations, advanced review workflow.
- Business: SSO/RBAC, audit export, retention controls, admin features.
- Enterprise: private deployment support, SLA, custom Decision Packs, security review, onboarding.
- Keep AI inference costs customer-owned via their own OpenRouter account initially; do not bundle unlimited inference into the license.

### Metrics
- Activation: time from install to first successful decision run.
- Product value: time saved per review, human reviewer usefulness rating.
- Quality: agreement with expert review, HOLD rate, unsupported-claim rate.
- Reliability: run completion rate, retry rate, latency, provider error rate.
- Economics: paid conversion, expansion revenue, support hours per customer, inference cost transparency.

## Suggested next 10 engineering tasks

1. Add pytest and test the CSV preview, required-field HOLD, provider failure, and review endpoints.
2. Add typed Pydantic schemas for Pack criteria and provider result; reject malformed model output.
3. Add explicit PdM CSV sample/template and HR synthetic sample/template.
4. Add a real column-mapping UI and persist mapping.
5. Connect Supabase with a server-side service client; never expose service-role keys to the browser.
6. Implement workspace membership checks and RLS policies before real customer data.
7. Persist runs/results/reviews and add immutable criteria version references.
8. Move run execution to a durable queue with bounded concurrency and cancellation.
9. Add cost/latency/token usage and a per-run budget guard.
10. Run a 3–5 team PdM pilot and revise the rubric from observed feedback.
