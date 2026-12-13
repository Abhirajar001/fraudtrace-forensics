from pathlib import Path

from fraudtrace.correlate import shared_accounts
from fraudtrace.ingest import load_csv_files


def test_shared_account_has_supporting_records():
    frame = load_csv_files(
        [
            Path("data/synthetic_complaints/complaint_101.csv"),
            Path("data/synthetic_complaints/complaint_102.csv"),
            Path("data/synthetic_complaints/complaint_103.csv"),
        ]
    )
    findings = shared_accounts(frame)
    assert len(frame) == 9
    assert set(findings["account"]) == {"ACC-X", "ACC-Y", "ACC-Z"}
    row = findings.loc[findings["account"] == "ACC-X"].iloc[0]
    assert row["complaint_count"] == 2
    assert {"TX101-001", "TX101-002", "TX102-001", "TX102-002"} <= set(
        row["supporting_transaction_ids"].split(", ")
    )
