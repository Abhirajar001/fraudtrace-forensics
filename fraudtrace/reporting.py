import pandas as pd


def findings_csv(findings: pd.DataFrame) -> bytes:
    return findings.to_csv(index=False).encode("utf-8")
