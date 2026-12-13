from dataclasses import dataclass

import pandas as pd


REQUIRED_COLUMNS = {
    "transaction_id",
    "complaint_id",
    "timestamp",
    "source_account",
    "destination_account",
    "amount",
    "currency",
}


@dataclass(frozen=True)
class ValidationIssue:
    rule: str
    message: str
    transaction_ids: tuple[str, ...] = ()


def validate_transactions(frame: pd.DataFrame) -> list[ValidationIssue]:
    issues: list[ValidationIssue] = []
    missing = REQUIRED_COLUMNS - set(frame.columns)
    if missing:
        issues.append(ValidationIssue("schema", f"Missing columns: {', '.join(sorted(missing))}"))
        return issues

    duplicate_ids = frame.loc[frame["transaction_id"].duplicated(keep=False), "transaction_id"]
    if not duplicate_ids.empty:
        issues.append(
            ValidationIssue("data-quality", "Duplicate transaction IDs", tuple(sorted(set(duplicate_ids))))
        )
    timestamps = pd.to_datetime(frame["timestamp"], errors="coerce", utc=True, format="mixed")
    invalid_timestamps = frame.loc[timestamps.isna(), "transaction_id"].astype(str)
    if not invalid_timestamps.empty:
        issues.append(ValidationIssue("data-quality", "Invalid or missing timestamps", tuple(invalid_timestamps)))
    amounts = pd.to_numeric(frame["amount"], errors="coerce")
    invalid_amounts = frame.loc[amounts.isna() | (amounts <= 0), "transaction_id"].astype(str)
    if not invalid_amounts.empty:
        issues.append(ValidationIssue("data-quality", "Invalid amounts", tuple(invalid_amounts)))
    for column in ("source_account", "destination_account", "complaint_id"):
        invalid = frame.loc[frame[column].isna() | (frame[column].astype(str).str.strip() == ""), "transaction_id"].astype(str)
        if not invalid.empty:
            issues.append(ValidationIssue("data-quality", f"Missing {column}", tuple(invalid)))
    return issues
