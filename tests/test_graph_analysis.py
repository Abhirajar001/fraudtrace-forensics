from pathlib import Path

from fraudtrace.graph_analysis import find_paths
from fraudtrace.ingest import load_csv_files


def test_path_contains_real_edges_in_direction():
    frame = load_csv_files([Path("data/synthetic_complaints/complaint_101.csv")])
    paths = find_paths(frame, "ACC-A", "ACC-Z", max_depth=3)
    assert len(paths) == 1
    assert paths[0].accounts == ("ACC-A", "ACC-X", "ACC-Y", "ACC-Z")
    assert list(paths[0].edges["transaction_id"]) == ["TX101-001", "TX101-002", "TX101-003"]
