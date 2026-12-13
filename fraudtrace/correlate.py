import pandas as pd


def shared_accounts(transactions: pd.DataFrame) -> pd.DataFrame:
    rows = []
    accounts = set(transactions["source_account"]) | set(transactions["destination_account"])
    for account in accounts:
        records = transactions[
            (transactions["source_account"] == account)
            | (transactions["destination_account"] == account)
        ]
        complaint_ids = sorted(records["complaint_id"].astype(str).unique())
        if len(complaint_ids) >= 2:
            supporting_ids = sorted(records["transaction_id"].astype(str).unique())
            rows.append(
                {
                    "rule": "shared-account",
                    "account": account,
                    "complaint_ids": ", ".join(complaint_ids),
                    "complaint_count": len(complaint_ids),
                    "supporting_transaction_ids": ", ".join(supporting_ids),
                }
            )
    return pd.DataFrame(
        rows,
        columns=[
            "rule",
            "account",
            "complaint_ids",
            "complaint_count",
            "supporting_transaction_ids",
        ],
    ).sort_values("account").reset_index(drop=True)
