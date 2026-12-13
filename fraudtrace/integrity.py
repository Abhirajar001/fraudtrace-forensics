import hashlib
from pathlib import Path

import pandas as pd


def sha256_bytes(content: bytes) -> str:
    digest = hashlib.sha256()
    digest.update(content)
    return digest.hexdigest()


def sha256_file(path: Path) -> str:
    return sha256_bytes(path.read_bytes())


def hash_files(paths: list[Path]) -> pd.DataFrame:
    return pd.DataFrame(
        [{"source_file": path.name, "sha256": sha256_file(path)} for path in paths if path.exists()]
    )


def verify_hashes(records: pd.DataFrame, current_hashes: pd.DataFrame) -> pd.DataFrame:
    """Compare current hashes with a previously recorded hash table."""
    if records.empty:
        return pd.DataFrame(columns=["source_file", "recorded_sha256", "current_sha256", "status"])
    result = records.rename(columns={"sha256": "recorded_sha256"}).merge(
        current_hashes.rename(columns={"sha256": "current_sha256"}),
        on="source_file",
        how="left",
    )
    result["status"] = result.apply(
        lambda row: "UNCHANGED"
        if row["recorded_sha256"] == row["current_sha256"]
        else ("MISSING" if pd.isna(row["current_sha256"]) else "CHANGED"),
        axis=1,
    )
    return result
