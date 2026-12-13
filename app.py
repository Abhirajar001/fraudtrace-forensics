from pathlib import Path

import pandas as pd
import streamlit as st

from components.geographic_map import SYNTHETIC_LOCATIONS, render_map
from components.mobile_evidence import render_mobile_evidence
from components.transaction_graph import transaction_graph
from fraudtrace.correlate import shared_accounts
from fraudtrace.graph_analysis import find_paths
from fraudtrace.ingest import load_csv_files, load_uploaded_csvs
from fraudtrace.integrity import hash_files, verify_hashes
from fraudtrace.reporting import findings_csv
from fraudtrace.recon import ReconError, lookup_rdap, lookup_whois, resolve_dns


DATA_DIR = Path(__file__).parent / "data" / "synthetic_complaints"

st.set_page_config(page_title="FraudTrace", page_icon="🔎", layout="wide")
st.image("assets/fraudtrace_logo.svg", width=480)
st.caption("Synthetic test data • explainable cross-complaint financial evidence correlation")

with st.sidebar:
    st.header("Analysis controls")
    depth = st.slider("Maximum path depth", min_value=1, max_value=6, value=4)
    uploaded = st.file_uploader("Add complaint CSV files", type="csv", accept_multiple_files=True)
    st.caption("Upload the master CSV or all three complaint files, not both.")

if uploaded:
    try:
        transactions, upload_hashes = load_uploaded_csvs(uploaded)
    except ValueError as error:
        st.error(str(error), title="Upload rejected")
        st.stop()
else:
    paths = list(DATA_DIR.glob("*.csv"))
    transactions = load_csv_files(paths)
    upload_hashes = [
        {"source_file": path.name, "sha256": row["sha256"]}
        for path, row in (
            (path, hash_files([path]).iloc[0]) for path in paths
        )
    ]

shared = shared_accounts(transactions)
complaints = transactions["complaint_id"].nunique() if not transactions.empty else 0
with st.container(horizontal=True):
    st.metric("Transactions", len(transactions), border=True)
    st.metric("Complaints", complaints, border=True)
    st.metric("Shared accounts", len(shared), border=True)

if transactions.empty:
    st.warning("No transaction records were found.")
    st.stop()

tab_findings, tab_paths, tab_map, tab_mobile, tab_records, tab_integrity, tab_recon = st.tabs(
    [
        "Findings",
        "Transaction graph",
        "Geographic view",
        "Mobile evidence",
        "Records",
        "Integrity",
        "Reconnaissance",
    ]
)

with tab_findings:
    st.subheader("Shared-account findings")
    if shared.empty:
        st.info("No account appears across multiple complaints.")
    else:
        st.dataframe(shared, width="stretch", hide_index=True)
        selected_account = st.selectbox(
            "Inspect supporting evidence for an account",
            shared["account"].tolist(),
            key="finding_account",
        )
        evidence = transactions[
            (transactions["source_account"] == selected_account)
            | (transactions["destination_account"] == selected_account)
        ]
        with st.expander("Supporting transaction details", expanded=True):
            st.dataframe(evidence, width="stretch", hide_index=True)
        st.download_button(
            "Download findings CSV",
            findings_csv(shared),
            "fraudtrace-findings.csv",
            "text/csv",
        )
    st.info(
        "A shared account is an investigative lead, not proof of fraud, ownership, "
        "intent, or guilt."
    )

with tab_paths:
    st.subheader("Directed transaction graph")
    accounts = sorted(
        set(transactions["source_account"]) | set(transactions["destination_account"])
    )
    start = st.selectbox("Start account", accounts)
    end = st.selectbox("End account", accounts, index=accounts.index("ACC-Z") if "ACC-Z" in accounts else min(1, len(accounts) - 1))
    paths_found = find_paths(transactions, start, end, max_depth=depth)
    selected_path = paths_found[0] if paths_found else None
    st.plotly_chart(
        transaction_graph(
            transactions,
            selected_path.accounts if selected_path else (),
            tuple(selected_path.edges["transaction_id"]) if selected_path else (),
        ),
        width="stretch",
    )
    if not paths_found:
        st.info("No directed path found at the selected depth.")
    else:
        path = selected_path
        st.markdown(f"**Detected path:** {' → '.join(path.accounts)}")
        if st.button("Play investigation", type="primary"):
            st.session_state["investigation_step"] = 1
        if st.button("Next transaction", disabled=not st.session_state.get("investigation_step")):
            st.session_state["investigation_step"] = min(
                st.session_state.get("investigation_step", 0) + 1, len(path.edges)
            )
        step = st.session_state.get("investigation_step", 0)
        if step:
            current = path.edges.iloc[step - 1]
            st.progress(step / len(path.edges), text=f"Investigation step {step} of {len(path.edges)}")
            st.success(
                f'{current["transaction_id"]}: {current["source_account"]} → '
                f'{current["destination_account"]} · ₹{current["amount"]:,.0f} · {current["timestamp"]}',
                title="Evidence edge revealed",
            )
            st.dataframe(path.edges.iloc[:step], width="stretch", hide_index=True)

with tab_map:
    st.subheader("Synthetic geographic view")
    st.warning(
        "These are fictional demonstration locations. A bank account number does not establish a person's location.",
        title="Synthetic demo data",
    )
    render_map()
    st.dataframe(SYNTHETIC_LOCATIONS, width="stretch", hide_index=True)

with tab_mobile:
    st.subheader("Mobile-forensics evidence interface")
    st.caption("Synthetic device artifacts linked to transaction IDs for demonstration only.")
    render_mobile_evidence()

with tab_records:
    st.subheader("Supporting transaction records")
    st.dataframe(transactions, width="stretch", hide_index=True)

with tab_integrity:
    st.subheader("File-integrity hashes")
    recorded = pd.DataFrame(upload_hashes)
    st.dataframe(recorded, width="stretch", hide_index=True)
    if uploaded:
        st.caption("The upload hash is the baseline for this session. Re-upload a modified file to compare it.")
        recheck = st.file_uploader(
            "Re-check a file against the recorded baseline",
            type="csv",
            accept_multiple_files=True,
            key="integrity_recheck",
        )
        if recheck:
            _, recheck_hashes = load_uploaded_csvs(recheck)
            comparison = verify_hashes(recorded, pd.DataFrame(recheck_hashes))
            st.dataframe(comparison, width="stretch", hide_index=True)
            if (comparison["status"] != "UNCHANGED").any():
                st.warning("One or more files changed or are missing.", title="Integrity mismatch")
            else:
                st.success("All re-checked files match their recorded hashes.", title="Integrity verified")
    else:
        st.info("The bundled synthetic files are the current integrity baseline.")

with tab_recon:
    st.subheader("Domain and IP reconnaissance")
    st.caption(
        "Use only targets you are authorized to investigate. These checks are passive "
        "registration and DNS lookups; no port or vulnerability scanning is performed."
    )
    st.markdown(
        "Recommended evidence sources: **RDAP** for structured registration data, "
        "**WHOIS** as a best-effort legacy fallback, and **DNS resolution** for "
        "current address associations. Corroborate results because ownership and "
        "DNS records can change."
    )
    with st.form("recon_form"):
        recon_target = st.text_input(
            "Domain or IP address",
            placeholder="example.org or 203.0.113.10",
        )
        submitted = st.form_submit_button("Run passive lookups", type="primary")

    if submitted:
        try:
            rdap = lookup_rdap(recon_target)
        except ReconError as error:
            rdap_error = str(error)
            rdap = None
        try:
            dns = resolve_dns(recon_target)
        except ReconError as error:
            dns_error = str(error)
            dns = None
        if rdap is None:
            st.error(rdap_error, title="RDAP unavailable")
        if dns is None:
            st.warning(dns_error, title="DNS unavailable")
        if rdap is not None or dns is not None:
            st.success("Available lookup results collected.", title="Lookup complete")
            with st.container(border=True):
                if rdap is not None:
                    st.write(f"**RDAP source:** [{rdap['source_url']}]({rdap['source_url']})")
                    st.write(f"**Target:** `{rdap['target']}` ({rdap['target_type']})")
                    st.write(
                        f"**Name:** `{rdap.get('ldh_name') or rdap.get('name') or 'Not reported'}`"
                    )
                    st.write(f"**Status:** {', '.join(rdap['status']) or 'Not reported'}")
                if dns is not None:
                    st.write(f"**Addresses:** {', '.join(dns['addresses']) or 'None returned'}")
                if rdap is not None and rdap["events"]:
                    st.dataframe(
                        pd.DataFrame(rdap["events"]),
                        width="stretch",
                        hide_index=True,
                        column_config={
                            "event": "RDAP event",
                            "date": "Date",
                        },
                    )
                if rdap is not None:
                    st.caption(f"Fetched at {rdap['fetched_at']} (UTC).")
            with st.expander("WHOIS fallback", expanded=False):
                try:
                    whois = lookup_whois(recon_target)
                except ReconError as error:
                    st.warning(str(error), title="WHOIS unavailable")
                else:
                    st.caption(f"{whois['source']} • fetched at {whois['fetched_at']} (UTC)")
                    st.code(whois["raw"], language="text")
