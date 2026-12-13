import pandas as pd

from fraudtrace.validate import validate_transactions


def test_duplicate_and_invalid_amount_are_reported():
    frame = pd.DataFrame(
        [
            {
                "transaction_id": "T1",
                "complaint_id": "C1",
                "timestamp": "bad",
                "source_account": "A",
                "destination_account": "B",
                "amount": -1,
                "currency": "INR",
            },
            {
                "transaction_id": "T1",
                "complaint_id": "C1",
                "timestamp": "2026-01-01",
                "source_account": "A",
                "destination_account": "B",
                "amount": 2,
                "currency": "INR",
            },
        ]
    )
    rules = {issue.rule for issue in validate_transactions(frame)}
    assert "data-quality" in rules
