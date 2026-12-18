"""LFVM catalog snapshot controls, not implementation authorization."""
import hashlib
import json
import subprocess
from pathlib import Path
from library import validate

root = Path(__file__).resolve().parents[1]
errors, ideas, features = validate(root)
if errors:
    raise SystemExit("\n".join(errors))
# Preserve the approved initial identifiers as a minimum; allow future additions.
for prefix, count, rows in (("IDEA", 18, ideas), ("FEAT", 40, features)):
    for i in range(1, count + 1):
        ident = f"{prefix}-{i:06d}"
        if ident not in rows:
            raise SystemExit(f"Missing initial catalog ID: {ident}")
for ident, rows, section in (("IDEA-000001", ideas, "ideas"), ("FEAT-000001", features, "features"), ("FEAT-000002", features, "features")):
    prior = json.loads(subprocess.check_output(["git", "show", "a149cef64c89c57cf75e458bde43685d8027db79:" + section + "/records/" + ident + ".json"], cwd=root))
    if rows[ident]["title"] != prior["title"] or rows[ident]["summary"] != prior["summary"]:
        raise SystemExit(f"Original identity changed: {ident}")
# Pin the official .32 engine and schemas to the reviewed release manifest.
# Preserve the pre-upgrade installation receipt separately as historical evidence.
PACKAGE_SHA256 = {
    "tools/library.py": "2924f91676eac074ab3d45d7bf3aa03835dc84426213878969516c92bfc24d61",
    "tools/adopter.py": "925b92e1c09bc0ed3c3dfc18d435f54b803ac3cc95601d8d6990a454edeb967d",
    "ideas/schema/v1/idea.schema.json": "c20f82dc30df06075c138b0e6560f029d0e9b7744b2f9c55ec33fdebb7229c30",
    "features/schema/v1/feature.schema.json": "a8ca6f97b3df86429ca57e921dbb239d297d71c192ec545cf020d8dc139f9c41",
}
for name, digest in PACKAGE_SHA256.items():
    if hashlib.sha256((root / name).read_bytes()).hexdigest() != digest:
        raise SystemExit(f"Unexpected Provenistem v0.0.2.32 package bytes: {name}")
name = "LFVM-INSTALL.json"
prior_receipt = subprocess.check_output(["git", "show", "a149cef64c89c57cf75e458bde43685d8027db79:" + name], cwd=root)
if (root / name).read_bytes() != prior_receipt:
    raise SystemExit(f"Historical installation receipt changed: {name}")
for row in ideas.values():
    for ev in row["evidence"]:
        if ev["repository"] != "vixttha/LFVM":
            raise SystemExit("Unexpected project source")
for row in features.values():
    if row["release_membership"] != "NOT_ASSERTED":
        raise SystemExit("Catalog cannot authorize release")
print(f"PASS: {len(ideas)} ideas, {len(features)} features; initial IDs, official .32 package pins and historical receipt verified")
