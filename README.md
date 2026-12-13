<<<<<<< HEAD
# FraudTrace

FraudTrace is an educational, explainable financial-evidence correlation prototype.
It uses synthetic complaint data to identify account identifiers shared across
complaints, reconstruct directed transaction paths, show supporting records, and
record SHA-256 file-integrity hashes.

It does **not** determine criminal liability. Every finding is an investigative
lead that requires independent evidence.

## Dashboard features

- Branded FraudTrace shield/network logo and dark theme.
- Interactive Plotly transaction graph with directed arrows.
- `Play investigation` and `Next transaction` controls that reveal the
  `ACC-A → ACC-X → ACC-Y → ACC-Z` path one evidence edge at a time.
- Synthetic geographic view using fictional complaint locations. Locations are
  not inferred from account numbers.
- Mobile-forensics-style evidence panel with synthetic SMS, call, and app
  events linked to transaction IDs.
- Evidence drill-down, CSV findings export, SHA-256 recording, and re-check
  status for changed or missing files.
- Passive reconnaissance tab with RDAP registration data, DNS resolution, and
  a timeout-controlled WHOIS fallback for authorized domain/IP investigations.

## Run on Windows

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
streamlit run app.py
```

Additional visualization packages are installed from `requirements.txt`;
separate animation software is not required.

Run the tests with:

```powershell
.\.venv\Scripts\python.exe -m pytest
```

The dashboard starts with the included synthetic complaints in
`data\synthetic_complaints`. The canonical master file is
`data\FraudTrace_example_dataset.csv`. Upload either that master file or all
three complaint files, but not both together.

The Integrity tab records SHA-256 hashes for the current upload and supports
re-uploading files to detect changed or missing evidence files.

The Reconnaissance tab accepts only a domain name or IP address. RDAP is the
primary structured source; WHOIS is a best-effort legacy fallback and DNS
results are time-sensitive. Use these checks only for targets you are
authorized to investigate, and preserve the displayed source URL and UTC
timestamp with any report.

This is fabricated test data for a reproducible demonstration inspired by a
documented cybercrime case; it is not actual victim banking data.

## CSV schema

Each row is one transfer:

`transaction_id, complaint_id, timestamp, source_account, destination_account, amount, currency, source_file`

`source_file` is optional in uploaded files and is filled from the filename.
Only synthetic values should be used.
=======
# fraudtrace-forensics
A Python-based digital forensics tool for analyzing fraud data, correlating transactions, and supporting investigations.
>>>>>>> 532512a7720ec2331f3fa4dd0fb6b95d8453139d
