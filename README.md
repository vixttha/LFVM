# LFVM Provenistem catalog · v0.0.2.32 Full

This is LFVM’s populated Ideas & Features catalog, not a blank starter or a workbook release. The preserved installation baseline has 18 ideas and 40 features. Start with the [idea index](ideas/INDEX.md), [feature index](features/INDEX.md), and [official .32 adoption receipt](PROVENISTEM-ADOPTION-032.json). [LFVM-INSTALL.json](LFVM-INSTALL.json) records the pre-upgrade installation and stays unchanged for history.

Canonical records live in `ideas/records/` and `features/records/`. Use the [official .32 adoption documentation](docs/ADOPTION.md) for package guidance. This branch already has the Full profile; do not reinstall it or empty canonical records to run source tests. The license and notice files preserve the portable package terms; the [MIT notice](MIT-LICENSE.md) remains separate.

On an isolated checkout of this branch, run `python -B tools/library.py check`, `python -B tools/library.py build`, and `python -B tools/library.py check` again. Regeneration should leave the tracked indexes unchanged on a verified commit. `python -B tools/verify_lfvm_catalog.py` checks LFVM’s original IDs, official .32 engine and schema pins, historical receipt, and no-release boundary. CI runs upstream regressions on a separate neutral fixture pinned to the .32 source revision, not on the populated catalog. Green catalog checks do not authorize workbook production or a release.

## Historical package notes

### Exact numeric identity (forward repair)

The optional validator preserves exact decimal values during JSON parsing and `uniqueItems` comparisons, without dependence on the current decimal arithmetic context. Equal numeric spellings (such as `1` and `1.0`) compare equal, and booleans remain distinct. Nonfinite and excessive decimal exponents are rejected. The existing v1 schema types remain object, array, string and integer; no new `number` schema type or relaxed integer validation is introduced. This forward repair candidate does not modify the historical release.

No GitHub Actions workflow, runner configuration, release authorization, or development test-arm file is included in this portable package. Any CI is optional and host-owned. Prior source/host test receipts do not imply independent external security certification.

### Recoverable index output failures

The optional builder preflights both output paths, stages new bytes and prior copies in their respective directories, then replaces each index. A recoverable replacement failure triggers rollback of earlier replacements; if rollback itself fails, the diagnostic names the retained recovery directory and previous copy (or reports that the index was originally absent). Stop and reconcile manually in that case. No canonical records are changed. Run builds only in an isolated catalog without concurrent writers or readers requiring a consistent two-file snapshot. Individual replacements are not a multi-file atomic transaction, and a crash, power loss or failed rollback can still require manual recovery.

## One-way Governance isolation

[The interoperability boundary](docs/ONE-WAY-BOUNDARY.md) allows Governance-Branch to *offer* Provenistem as an opt-in, host-owned module, but forbids mandatory dependencies, upstream mutations, silent installation, schema conversion and overwriting canonical `ideas/` or `features/` paths. The adapter is a future design, not a shipped integration.

### Duplicate JSON member rejection (forward repair)

The optional validator rejects repeated decoded member names in every JSON object, including nested objects in idea and feature records and the schemas read by the shared decoder. Identical repeated values are also invalid; distinct objects may reuse the same member name. Record diagnostics identify the file and repeated key. Check and build stop on invalid records before writing either derived index. Exact decimal parsing and strict v1 integer checks remain unchanged.

## Authority and trust

An idea is not approval to implement. A feature record is not permission to run a tool, proof of test success, or evidence of release. This library never supersedes project owner decisions, `AGENTS.md`, code owners, protected branches, official release records or external acceptance gates.

Only an actual project's release authority can assert shipped versions. The template's `release_membership` field must stay `NOT_ASSERTED`. Evidence references and SHAs are *claims to independently check*, not authenticated receipts.

## Read next

- [Library agent guide](LIBRARY-AGENT-GUIDE.md)
- [Lifecycle and state meanings](docs/LIFECYCLE.md)
- [Zero-install adoption](docs/ADOPTION.md)
- [Isolation / threat boundaries](docs/ISOLATION.md)
- [Provenance and source separation](docs/PROVENANCE.md)

Provenistem version: `0.0.2`; frozen experimental library baseline: `0.0.1`. Neither is the adopting project's product version. A private GitHub release must refer to the exact 24-file package commit, not the larger development branch.

## Owner-approved engineering ecosystem laws

Decision ENGINEERING-ECOSYSTEM-LAWS-001 (2026-11-24). Mission: Build a toolkit that gives compatible LLM agents a structured engineering environment, rather than building another AI model.

<!-- engineering-laws:start -->
1. **Independence:** Every tool must remain independently installable, usable, versioned and maintained.
2. **Composability:** Installing additional tools expands the agent's capabilities without creating mandatory dependencies.
3. **Portability:** No mandatory AI provider, model, agent harness or paid execution service.
4. **Persistence:** Project knowledge, decisions, progress and evidence survive the termination of an AI session.
5. **Verification:** Development claims must be supported by reproducible, revision-bound evidence.
6. **Owner authority:** The human retains control over scope, architectural decisions, integration and releases.
<!-- engineering-laws:end -->

Remain standalone. Other tools are optional; their absence must not block normal operation. Preserve project-local authority and evidence; never automatically install, merge, synchronize or write to another tool's branch. No mandatory seventh coordinator, paid service or AI provider. Existing product scope remains authoritative. Change these laws only by explicit owner approval.

## Agent capability discovery — v1

<!-- agent-capability:v1
{"schema_version":1,"id":"provenistem","branch":"Provenistem","entrypoint":"LIBRARY-AGENT-GUIDE.md","scope":"Ideas and features; owner decisions and progress","required_ecosystem_tools":[],"authority":"owner","discovery":"read-only","versioning":"independent"}
-->

A compatible agent may enumerate the target repository's branch refs, resolve this branch to a commit, and read its entry point at that exact commit. Read-only discovery confers no execution, write, integration or release authority. If this branch or marker is absent, the tool is absent or legacy/unverified; continue independently. Check the target's own instructions and owner scope before any action. The marker describes a capability, not a required registry or package version.

Installation convention: human or agent selects a reviewed exact source SHA, checks the dedicated target branch and collisions, follows this product's own installation guide, and records source/target SHA and preserved product state. Never merge a template workspace wholesale into product source. Existing installations require explicit reviewed upgrades; preserve local records and prior receipts. Optional evidence links do not authorize writes. No mandatory coordinator or other ecosystem tool.
