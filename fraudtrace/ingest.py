from pathlib import Path

import pandas as pd

from .validate import validate_transactions


def load_csv_files(paths: list[Path]) -> pd.DataFrame:
    frames = []
    for path in paths:
        frame = pd.read_csv(path)
        if "source_file" not in frame.columns:
            frame["source_file"] = path.name
        issues = validate_transactions(frame)
        if issues:
            messages = "; ".join(issue.message for issue in issues)
            raise ValueError(f"{path.name}: {messages}")
        frames.append(frame)
    if not frames:
        return pd.DataFrame()
    result = pd.concat(frames, ignore_index=True)
    result["timestamp"] = pd.to_datetime(result["timestamp"], utc=True)
    result["amount"] = pd.to_numeric(result["amount"])
    return result.sort_values("timestamp").reset_index(drop=True)


def load_uploaded_csvs(files) -> tuple[pd.DataFrame, list[dict[str, str]]]:
    frames = []
    hashes = []
    for file in files:
        content = file.getvalue()
        frame = pd.read_csv(pd.io.common.BytesIO(content))
        frame["source_file"] = file.name
        issues = validate_transactions(frame)
        if issues:
            messages = "; ".join(issue.message for issue in issues)
            raise ValueError(f"{file.name}: {messages}")
        frames.append(frame)
        from .integrity import sha256_bytes

        hashes.append({"source_file": file.name, "sha256": sha256_bytes(content)})
    if not frames:
        return pd.DataFrame(), hashes
    result = pd.concat(frames, ignore_index=True)
    issues = validate_transactions(result)
    if issues:
        messages = "; ".join(issue.message for issue in issues)
        raise ValueError(f"Combined upload: {messages}")
    result["timestamp"] = pd.to_datetime(result["timestamp"], utc=True)
    result["amount"] = pd.to_numeric(result["amount"])
    return result.sort_values("timestamp").reset_index(drop=True), hashes
