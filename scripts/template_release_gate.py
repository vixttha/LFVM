"""Trusted Phase 1 blank-template release verifier; never writes a release.

This successor entry point is opt-in from a trusted runtime outside the
candidate. It does not replace the branch's pre-build validator, provision
signers, or build/authorize a spreadsheet.
"""
from pathlib import Path

from authorization_boundary import external_policy, verify_candidate_authority
from draft_qualification import RESEARCH, read_draft_xlsx
from foundation import exact, require, strict_json
from qualification import AcceptedRelease, artifact_inventory, digest, safe_file
from workbook_design import validate_design

QUOTA_FIELDS = {
    "window_kind": "enum:window_kind",
    "reset_timezone": "text",
    "reset_rule": "enum:reset_rule",
    "window_anchor_utc": "text",
    "window_ends_utc": "text",
}
QUOTA_UNITS = {
    "input_tokens": ["tokens"], "output_tokens": ["tokens"],
    "total_tokens": ["tokens"], "request_count": ["requests"],
    "compute_credits": ["credits"],
}
WINDOWS = ["calendar", "rolling", "fixed", "lifetime", "per_session", "concurrent", "unknown"]
RESETS = ["start_of_period", "anniversary", "provider_defined", "unknown"]


def phase1_template_schema(schema_bytes):
    """Validate approval inputs against the required additive Phase 1 shape."""
    schema = validate_design(strict_json(schema_bytes))
    resources = next(t for t in schema["tables"] if t["sheet"] == "06_RESOURCES")
    fields = {col["name"]: col for col in resources["columns"]}
    for name, data_type in QUOTA_FIELDS.items():
        require(name in fields and fields[name]["type"] == data_type
                and fields[name]["required"] is False, "Phase 1 quota column missing or invalid: " + name)
    for metric, units in QUOTA_UNITS.items():
        exact(schema["metric_units"].get(metric), units, "Phase 1 unit for " + metric)
    exact(schema["enums"].get("window_kind"), WINDOWS, "Phase 1 window kinds")
    exact(schema["enums"].get("reset_rule"), RESETS, "Phase 1 reset rules")
    require("shared_quota_pool" in schema["enums"].get("relation", []), "Phase 1 shared quota relation missing")
    return schema


def public_workbook_run(run):
    require(type(run) is dict, "independent GitHub run missing")
    for key in ("repository", "head_repository"):
        repo = run.get(key)
        require(type(repo) is dict and repo.get("private") is False, "workbook evidence requires a public repository")
    return run


def verify_phase1_blank(*, policy_bytes, trusted_policy_sha, git_root, context,
                        scope_bytes, schema_bytes, candidate_commit, version_root,
                        report, get_run, get_job, get_log, scope_receipt,
                        qualification_receipt, acceptance_receipt, accepted_history):
    """Return trusted acceptance only after parsing the single exact blank.

    Supply verifier code, trusted policy pin, Git objects, evidence and keys
    independently of the candidate. This validates a future candidate; it
    is not an approval mechanism or a branch writer.
    """
    require(type(context) is dict and context.get("version_kind") == "template_schema"
            and context.get("template") is None, "Phase 1 gate verifies blank templates only")
    policy = external_policy(policy_bytes, trusted_policy_sha, "template_schema")
    exact(digest(schema_bytes), policy["schema_sha256"], "approved Phase 1 schema bytes")
    exact(digest(scope_bytes), policy["scope_sha256"], "approved Phase 1 scope bytes")
    schema = phase1_template_schema(schema_bytes)
    version_root = Path(version_root)

    def read_public_run(run_id):
        return public_workbook_run(get_run(run_id))

    verified = verify_candidate_authority(
        policy_bytes=policy_bytes, trusted_policy_sha=trusted_policy_sha, git_root=git_root,
        context=context, scope_bytes=scope_bytes, schema_bytes=schema_bytes,
        candidate_commit=candidate_commit, version_root=version_root, report=report,
        get_run=read_public_run, get_job=get_job, get_log=get_log, scope_receipt=scope_receipt,
        qualification_receipt=qualification_receipt, acceptance_receipt=acceptance_receipt,
        accepted_history=accepted_history,
    )
    require(type(verified) is AcceptedRelease and verified.kind == "template_schema", "trusted blank acceptance missing")
    exact(verified.commit_sha, candidate_commit, "accepted blank commit")
    exact(verified.schema_sha256, policy["schema_sha256"], "accepted blank schema")
    workbooks = [(name, sha) for name, sha, _ in verified.inventory if name.lower().endswith(".xlsx")]
    require(len(workbooks) == 1 and workbooks[0][0].endswith(".xlsx"), "Phase 1 requires one canonical blank workbook")
    name, artifact_sha = workbooks[0]
    proof = read_draft_xlsx(safe_file(version_root, name), schema, blank=True)
    exact(proof["sha256"], artifact_sha, "parsed workbook differs from accepted bytes")
    require(set(proof["research"]) == set(RESEARCH) and all(not rows for rows in proof["research"].values()),
            "Phase 1 blank contains research rows")
    exact(proof["identity"]["data_version"], None, "Phase 1 blank carries a data edition")
    current = tuple((row["path"], row["sha256"], row["size_bytes"]) for row in artifact_inventory(version_root))
    exact(current, verified.inventory, "accepted inventory changed during structural verification")
    return verified
