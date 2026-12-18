"""Synthetic Phase 1 release-entry tests; no production artifact or approval."""
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from foundation import CONFIG, Invalid
from qualification import AcceptedRelease, REPO, artifact_inventory, canonical, digest
from template_release_gate import phase1_template_schema, public_workbook_run, verify_phase1_blank
import test_draft_qualification as fixtures

SCHEMA_BYTES = (ROOT / "schemas/workbook-phase1-candidate.json").read_bytes()
SCOPE_BYTES = (ROOT / "PHASE-1-DESIGN.md").read_bytes()
COMMIT = "a" * 40


class Phase1GateTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.version = Path(temp.name) / "v0.0.0.1"
        self.version.mkdir()
        self.file = self.version / "synthetic.xlsx"
        self.schema = phase1_template_schema(SCHEMA_BYTES)
        self.context = {
            "repository": REPO, "branch": CONFIG["template_schema"][0],
            "version_kind": "template_schema", "version": self.version.name,
            "scope_sha256": digest(SCOPE_BYTES), "schema_sha256": digest(SCHEMA_BYTES),
            "prior_acceptance_sha256": None, "template": None,
        }
        self.policy = dict(
            repository=REPO, branch=CONFIG["template_schema"][0],
            version_kind="template_schema", owner_key=self.key(b"x"), auditor_key=self.key(b"y"),
            trusted_branch_head=COMMIT, workflow_blob_sha="b" * 40,
            workflow_path=".github/workflows/template-workbook.yml",
            scope_sha256=digest(SCOPE_BYTES), schema_sha256=digest(SCHEMA_BYTES),
            prior_acceptance_sha256=None,
        )

    @staticmethod
    def key(seed):
        from base64 import b64encode
        raw = b"\x00\x00\x00\x0bssh-ed25519\x00\x00\x00\x20" + seed * 32
        return "ssh-ed25519 " + b64encode(raw).decode("ascii")

    def args(self):
        p = canonical(self.policy)
        return dict(policy_bytes=p, trusted_policy_sha=digest(p), git_root=self.version.parent,
                    context=self.context, scope_bytes=SCOPE_BYTES, schema_bytes=SCHEMA_BYTES,
                    candidate_commit=COMMIT, version_root=self.version, report=[],
                    get_run=lambda *_: None, get_job=lambda *_: None, get_log=lambda *_: None,
                    scope_receipt=None, qualification_receipt=None, acceptance_receipt=None,
                    accepted_history=[])

    def fixture(self, data=None):
        with patch.object(fixtures, "SCHEMA", self.schema):
            fixtures.package(self.file, data)

    def verified(self):
        return AcceptedRelease(
            "template_schema", self.context["branch"], self.version.name, COMMIT,
            digest(SCHEMA_BYTES), None, "c" * 64,
            tuple((r["path"], r["sha256"], r["size_bytes"]) for r in artifact_inventory(self.version)),
        )

    def test_expected_schema_shape(self):
        self.assertEqual(len(self.schema["sheet_order"]), 12)
        self.assertEqual(sum(len(t["columns"]) for t in self.schema["tables"]), 154)

    def test_foundation_schema_cannot_qualify_phase1(self):
        with self.assertRaisesRegex(Invalid, "Phase 1 quota column"):
            phase1_template_schema((ROOT / "schemas/workbook-draft-v1.json").read_bytes())

    def test_swapped_token_units_are_rejected(self):
        schema = json.loads(SCHEMA_BYTES)
        schema["metric_units"]["input_tokens"] = ["requests"]
        with self.assertRaisesRegex(Invalid, "Phase 1 unit"):
            phase1_template_schema(canonical(schema))

    def test_invalid_policy_pin_stops_before_authority(self):
        args = self.args()
        args["trusted_policy_sha"] = "0" * 64
        with patch("template_release_gate.verify_candidate_authority") as check:
            with self.assertRaisesRegex(Invalid, "policy pin mismatch"):
                verify_phase1_blank(**args)
        check.assert_not_called()

    def test_scope_bytes_must_match_external_policy(self):
        args = self.args()
        args["scope_bytes"] += b"\n"
        with self.assertRaisesRegex(Invalid, "scope bytes"):
            verify_phase1_blank(**args)

    def test_private_or_unclassified_run_cannot_qualify(self):
        for run in (None, {}, {"repository":{"private":False},"head_repository":{"private":True}}):
            with self.subTest(run=run), self.assertRaises(Invalid):
                public_workbook_run(run)
        run = {"repository":{"private":False},"head_repository":{"private":False}}
        self.assertIs(public_workbook_run(run), run)

    def test_no_authority_never_becomes_acceptance(self):
        with patch("template_release_gate.verify_candidate_authority", side_effect=Invalid("missing trusted receipt")):
            with patch("template_release_gate.read_draft_xlsx") as parse:
                with self.assertRaisesRegex(Invalid, "missing trusted receipt"):
                    verify_phase1_blank(**self.args())
            parse.assert_not_called()

    def test_real_blank_parser_at_acceptance_boundary(self):
        self.fixture()
        result = self.verified()
        # The authority adapter is exercised independently by signed-receipt
        # tests. Here the parser runs on real disposable synthetic XLSX bytes.
        with patch("template_release_gate.verify_candidate_authority", return_value=result):
            self.assertIs(verify_phase1_blank(**self.args()), result)

    def test_data_candidate_rejected_even_after_authority(self):
        self.fixture({"04_PROVIDERS": fixtures.fixture()["04_PROVIDERS"]})
        with patch("template_release_gate.verify_candidate_authority", return_value=self.verified()):
            with self.assertRaises(Invalid):
                verify_phase1_blank(**self.args())

    def test_acceptance_manifest_must_match_parsed_bytes(self):
        self.fixture()
        result = self.verified()
        from dataclasses import replace
        name, _, size = result.inventory[0]
        wrong = replace(result, inventory=((name,"0"*64,size),))
        with patch("template_release_gate.verify_candidate_authority", return_value=wrong):
            with self.assertRaisesRegex(Invalid, "differs from accepted bytes"):
                verify_phase1_blank(**self.args())

    def test_multiple_workbooks_denied(self):
        self.fixture()
        (self.version / "second.xlsx").write_bytes(self.file.read_bytes())
        with patch("template_release_gate.verify_candidate_authority", return_value=self.verified()):
            with self.assertRaisesRegex(Invalid, "one canonical blank"):
                verify_phase1_blank(**self.args())
