from dataclasses import dataclass

import pandas as pd


@dataclass(frozen=True)
class TransactionPath:
    accounts: tuple[str, ...]
    edges: pd.DataFrame


def find_paths(transactions: pd.DataFrame, start: str, end: str, max_depth: int) -> list[TransactionPath]:
    paths: list[TransactionPath] = []
    ordered = transactions.copy()
    ordered["timestamp"] = pd.to_datetime(ordered["timestamp"], utc=True)

    def visit(
        account: str,
        accounts: tuple[str, ...],
        edge_indexes: tuple[int, ...],
        last_timestamp: pd.Timestamp | None,
    ) -> None:
        if len(edge_indexes) > max_depth:
            return
        if account == end and edge_indexes:
            edges = ordered.loc[list(edge_indexes)].copy().sort_values("timestamp")
            paths.append(TransactionPath(accounts, edges))
            return
        for index, row in ordered.iterrows():
            destination = str(row["destination_account"])
            timestamp = row["timestamp"]
            if (
                str(row["source_account"]) != account
                or destination in accounts
                or (last_timestamp is not None and timestamp < last_timestamp)
            ):
                continue
            visit(destination, accounts + (destination,), edge_indexes + (index,), timestamp)

    visit(start, (start,), (), None)
    return paths
