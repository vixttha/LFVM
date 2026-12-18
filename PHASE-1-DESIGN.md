# LFVM Phase 1 — blank template design candidate

**Design decisions ready for owner review. No workbook qualification or construction authorization.** The current pre-build gate remains in force. This document resolves design choices, not the artifact-dependent findings or the 30 unexecuted workbook tests. Source baseline: template `60b0841bedfc592fcf77ede4a7dd63a978a42fd9`; verified [Phase 0 catalog](https://github.com/vixttha/LFVM/tree/729c262b7b185b19653f93142333b2df4f1b4639) and [public verification](https://github.com/vixttha/LFVM/actions/runs/50404264226). The first product target is evidence-backed offer discovery, not private usage tracking, execution, provisioning or the web UI.

## 1. Workbook layout and ownership

Use the exact sheet order and the 149 existing base column definitions from [the current draft contract](schemas/workbook-draft-v1.json) as the starting point. Section 2 defines the required schema delta for the next, separately authorized implementation candidate. Do not equate the current draft schema with the approved schema or change the executable gate as part of this design.

| Sheets | Contract |
| --- | --- |
| 00_README | Navigation only: purpose, edition/schema pointer, table links, and review limitations. Never an input data source. |
| 01_MANIFEST | One row per local table with counts of actual rows, including its own eleven rows in a single-workbook blank. Do not place a workbook's own hash inside it; the external immutable file inventory owns digests. |
| 02_DICTIONARY, 03_TAXONOMY | Complete, typed definitions matching the accepted schema, with exact legacy labels and separately versioned classification values. These control rows are permitted in a blank. |
| 04_PROVIDERS, 05_OFFERS, 06_RESOURCES | Separate provider/service identity, offer facts and individual hardware/quota profiles. Unknown amounts and unknown eligibility stay unknown. |
| 07_COMPATIBILITY, 08_ASSESSMENTS, 09_EVIDENCE | Profile-level compatibility, independent risk dimensions, and field-level dated evidence. No synthetic or real record ships in the blank. |
| 10_RELATIONSHIPS, 11_HISTORY | Explicit relationships and append-only changes. No current view can turn superseded claims into current eligibility or current free status. |

All eight research tables have headers and zero data rows in the blank. No formulas, macros, external data connections, or private/account fields. Make headers, filters and sheet navigation usable at narrow widths; do not rely on color alone. Manual Excel editing and importer-produced files need separate readback. The workbook is the source for accepted public research data; a later CSV/JSON export regenerates only from an accepted, externally pinned edition.

## 2. Required schema delta before proposing the first build

**Quota rows remain in 06_RESOURCES.** Retain current columns and IDs. Use existing period counts and units instead of encoding a duration inside the unit name. Add explicit metric codes `input_tokens`, `output_tokens`, `total_tokens`, `request_count`, and `compute_credits`; add `tokens`, `requests`, and `credits` as distinct units. Pooled total tokens are not the sum of independent input and output allowances. Monetary credits, compute credits, tokens, requests and hardware-hours are not interchangeable. Credits are provider/offer scoped; no implicit conversion.

| New optional quota field | Type and rule |
| --- | --- |
| window_kind | Enum: calendar, rolling, fixed, lifetime, per_session, concurrent, unknown. Required on quota rows; null on other rows. |
| reset_timezone | IANA time-zone identifier, required when a known calendar reset uses that zone. Null if reset is unknown or the quota is not calendar-based. |
| reset_rule | Enum: start_of_period, anniversary, provider_defined, unknown. Calendar rows claiming a computed reset need an evidenced supported rule and, where necessary, an anchor. Provider-defined or unknown never produces a guessed timestamp. |
| window_anchor_utc | Canonical RFC 3339 UTC text, required for known anniversary/fixed schedules; absent for unanchored rolling windows and lifetime caps. |
| window_ends_utc | Canonical RFC 3339 UTC text, required for a claimed fixed end date/time; otherwise null. Must be later than a known anchor. Date-only offers stay date-only in existing offer fields until the actual instant is known. |

An evidenced daily-reset allowance and a rolling 24-hour allowance are not equal. Calendar day/week/month/year use local boundaries (Monday for the supported week-start rule); monthly anniversaries use the last valid day when necessary. Calendar computations that are ambiguous or unsupported must not surface a next reset. Rolling quotas require a positive count and exact duration unit and do not imply a shared global reset. Fixed windows have evidence-backed expiry. Lifetime, session, and concurrent caps do not masquerade as weekly or monthly quotas. Dynamic capacity uses existing variable guarantee and range/unknown state, not a fictitious recurring amount. Use an evidence-linked `shared_quota_pool` relationship from a quota to one canonical pool quota in the same edition, validate same-kind units and equivalent window semantics, and reject cycles or multiple targets. Pool totals count once; account and project consumption/reservations remain out of the public blank.

**Fees and taxonomy.** Keep separate mandatory fee states, card and deposit signals, overage, currency, cap and paid conversion. Defer normalized numeric fee amounts and cross-currency economics; cite actual provider terms in evidence instead. Unknown mandatory fee, unknown eligibility, auto-conversion, expired evidence or unresolved contradiction means **not verified free**; no headline or ranking override. Require a bounded E6 case, no mandatory positive or unknown cost, and eligible profile before verified-free status. Preserve legacy free classes, access codes and nine labels; changes are additive and enumerated in the dictionary. Check country/currency membership against pinned reviewed reference tables in the build contract rather than claiming that syntax is sufficient.

**Partition limits.** Roll over at 100,000 rows or 50 MiB per file, before Excel limits. Existing batch bounds stay 128 workbooks and 1,000,000 research rows. An external inventory pins each file, count and edition; joins are validated across the batch. Wider scale needs a separately designed streaming successor. Keep the blank template revision and populated data revision distinct.

## 3. Disposition for the 28 template findings

Each row is a design resolution. The test references are required future evidence, not passing scores. Original reports and the acceptance manifest remain unchanged.

| Finding | Design decision | Future workbook checks |
| --- | --- | --- |
| AUD-001 | Keep 12 sheets: one navigation sheet, three control tables, eight research tables. One fixed named table per non-navigation sheet. | TEST-001, TEST-002, TEST-027, TEST-028 |
| AUD-002 | Separate organization, platform, service, and offer IDs. The offer points to a service, not directly to a provider label. | TEST-003, TEST-004, TEST-007 |
| AUD-003 | Assign immutable lowercase UUID v4 to research rows; never recycle IDs; validate global uniqueness across files. | TEST-003, TEST-005, TEST-014 |
| AUD-004 | Validate foreign keys against the full edition; allow null only for optional relations, never orphan a populated link. | TEST-004, TEST-013, TEST-014 |
| AUD-005 | Keep F0–F5 and separate funding, renewal, expiration, eligibility, and access; never infer zero cost from a class. | TEST-017, TEST-018, TEST-020 |
| AUD-006 | Keep all nine exact legacy labels and orthogonal compute families; represent additional categories with typed relations. | TEST-008, TEST-029 |
| AUD-007 | Use typed blank/unknown, explicit false and zero, and evidence-linked conflicting/not-applicable states without overwriting facts. | TEST-006, TEST-009, TEST-020 |
| AUD-008 | Give facts one canonical table; regenerate views instead of accepting duplicate editable fields. | TEST-002, TEST-005, TEST-025 |
| AUD-009 | Keep legitimacy, security, privacy, suitability and billing separate. No composite safety score. | TEST-019, TEST-020 |
| AUD-010 | Require scenario-specific current E6 proof, eligible configuration and known zero mandatory costs before asserting verified free. | TEST-017, TEST-018, TEST-020 |
| AUD-011 | Bind each claim to exact record/field, typed value, source, dates, outcome and relevant profile/scenario. | TEST-009, TEST-020 |
| AUD-012 | Separate documented, theoretical, tested, prohibited, and unknown compatibility; tested claims need reproducible evidence. | TEST-015, TEST-016, TEST-020 |
| AUD-013 | Keep superseded facts in append-only history and immutable accepted editions; exclude old terms from current views. | TEST-020, TEST-029, TEST-030 |
| AUD-014 | Use external release inventory, bounded partitions, global IDs, counts and cross-file foreign keys; use no self-hash. | TEST-010, TEST-011, TEST-012, TEST-013, TEST-014 |
| AUD-015 | No formulas or external workbook links in first blank; read cross-file data through validated IDs. | TEST-013, TEST-021, TEST-023 |
| AUD-016 | Test manual Excel row expansion and script import separately; do not assume writer behavior matches the UI. | TEST-002, TEST-026, TEST-027 |
| AUD-017 | Count organizations, services, and offers separately; never combine profile-specific hardware or count a shared pool twice. | TEST-007, TEST-014, TEST-015, TEST-016 |
| AUD-018 | Use field-specific review due dates; apply default 30/90/365-day policy and any earlier expiry; stale facts cannot verify current claims. | TEST-017, TEST-020 |
| AUD-019 | Store text literally and sanitize spreadsheet-facing CSV exports; do not mutate canonical values in the JSON export. | TEST-021, TEST-024, TEST-025 |
| AUD-020 | Treat evidence text, data and URLs as inert. No auto-open, execution or instructions from a research cell. | TEST-022, TEST-023 |
| AUD-021 | No credentials, private account data or live user records in the blank/public edition; review public-safe export before acceptance. | TEST-022, TEST-028, TEST-030 |
| AUD-022 | Reconcile each of the 54 historical source items exactly once, including duplicates, exclusions, and superseded items; do not import during Phase 1 design. | TEST-029, TEST-030 |
| AUD-023 | Pin schema and data revisions independently; compare exact dictionary, taxonomy and structured values; stage lossless migration with rollback. | TEST-002, TEST-025, TEST-029 |
| AUD-024 | Pin exact accepted template identity, data edition and digests in the downstream handoff; never use a floating branch reference. | TEST-013, TEST-029, TEST-030 |
| AUD-025 | Require identity and taxonomy only where evidence supports them; incomplete optional values remain explicitly unknown. | TEST-006, TEST-017 |
| AUD-026 | Use macro-free offline XLSX, standard-library data tools and CSV/JSON interchange; no required external links or paid service. | TEST-023, TEST-024, TEST-025, TEST-026 |
| AUD-027 | Require value+unit+quota window, preserve decimal vs binary units, and separate input tokens, output tokens, requests and compute. | TEST-015, TEST-016, TEST-018, TEST-025 |
| AUD-028 | Keep all 30 original acceptance IDs; use disposable synthetic data at prescribed scales and exact-candidate evidence. | TEST-003, TEST-010, TEST-011, TEST-012, TEST-028, TEST-030 |

## 4. Acceptance sequence and remaining work

1. **Design acceptance:** review this exact candidate and the typed quota delta. Do not create a workbook or count any of the 30 workbook checks as run.
2. **Build authorization and successor gate:** implement the accepted dictionary/schema delta and the successor release contract, integrate the trusted external approval path specified in [FOUNDATION-GATE.md](FOUNDATION-GATE.md) and [QUALIFICATION-PROTOCOL.md](QUALIFICATION-PROTOCOL.md), and prove it fails closed without approved inputs. Current pre-build checker and archive counters stay unchanged. Candidate code cannot approve itself. No production signing keys or qualification proof were provisioned by this design.
3. **Blank workbook qualification:** only after that authorization and gate, generate the actual macro-free blank. Run the original 30 acceptance checks against the exact artifact and standard public runner evidence, counting the manual Excel UI and independent structural review separately from synthetic checks. Add explicit cases for rolling/calendar, monthly tokens, unknown paid conversion, shared quota, stale evidence and cross-partition foreign keys. Preserve failures, precise digests, and linked evidence. Licensing/source-redistribution and independent acceptance remain separate owner decisions before publication.
4. **Phase 2 handoff:** only an owner-accepted blank with exact immutable schema and bytes can unblock the data library. Preserve all 54 source dispositions, verify provenance, and obtain separate authorization before any real import.

## 5. Review boundaries

Design review compares all 28 findings with the pinned 12-sheet draft and Phase 0 feature decisions. Technical validation for this change is **foundation CI only**. Final audit must confirm that no workbook, real research rows, approval, lock, schema implementation, version manifest, workflow permission, or release gate was changed by this design checkpoint. See [WORKBOOK-DESIGN-REPAIR.md](WORKBOOK-DESIGN-REPAIR.md) and [PREPRODUCTION-SCHEMA-REAUDIT.md](PREPRODUCTION-SCHEMA-REAUDIT.md) for historical findings. They remain evidence, not current status labels.
