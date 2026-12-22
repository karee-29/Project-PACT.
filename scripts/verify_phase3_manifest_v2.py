import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "evaluation/results/phase3_artifact_manifest_v2.json"

if not MANIFEST.exists():
    raise FileNotFoundError(MANIFEST)

data = json.loads(MANIFEST.read_text(encoding="utf-8"))

passed = 0
failed = []

for artifact in data["artifacts"]:
    path = ROOT / artifact["path"]

    if not path.is_file():
        failed.append((artifact["path"], "FILE MISSING"))
        continue

    actual_hash = hashlib.sha256(path.read_bytes()).hexdigest()

    if actual_hash != artifact["sha256"]:
        failed.append((artifact["path"], "CHECKSUM MISMATCH"))
    else:
        passed += 1

print("\n========== PACT PHASE 3 INTEGRITY AUDIT ==========")
print(f"Manifest entries: {data['artifact_count']}")
print(f"Verified files: {passed}")
print(f"Failed files: {len(failed)}")

if failed:
    for path, reason in failed:
        print(f"FAILED: {path} — {reason}")
    raise SystemExit("\nINTEGRITY AUDIT FAILED")

print("\nALL ARTIFACT CHECKSUMS VERIFIED")

