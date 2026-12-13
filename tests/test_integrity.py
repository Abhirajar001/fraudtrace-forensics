from pathlib import Path

import pandas as pd

from fraudtrace.integrity import sha256_file, verify_hashes


def test_hash_recheck_detects_changed_content(tmp_path: Path):
    evidence = tmp_path / "evidence.csv"
    evidence.write_text("original", encoding="utf-8")
    recorded = pd.DataFrame([{"source_file": evidence.name, "sha256": sha256_file(evidence)}])
    evidence.write_text("changed", encoding="utf-8")
    current = pd.DataFrame([{"source_file": evidence.name, "sha256": sha256_file(evidence)}])
    assert verify_hashes(recorded, current).iloc[0]["status"] == "CHANGED"
