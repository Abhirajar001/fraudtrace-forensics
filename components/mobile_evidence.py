from __future__ import annotations

import pandas as pd
import streamlit as st


MOBILE_EVIDENCE = pd.DataFrame(
    [
        {"timestamp": "2026-01-02 08:42", "type": "SMS", "event": "OTP received", "reference": "TX101-001"},
        {"timestamp": "2026-01-02 08:55", "type": "CALL", "event": "Incoming call — 03:18", "reference": "TX101-001"},
        {"timestamp": "2026-01-02 09:04", "type": "APP", "event": "Bank transfer initiated", "reference": "TX101-001"},
        {"timestamp": "2026-01-02 10:28", "type": "SMS", "event": "Transfer confirmation", "reference": "TX101-002"},
        {"timestamp": "2026-01-03 10:57", "type": "APP", "event": "Beneficiary payment initiated", "reference": "TX101-003"},
    ]
)


def render_mobile_evidence() -> None:
    st.markdown(
        """
        <style>
        .phone-shell { max-width: 390px; margin: 0 auto; padding: 18px 12px;
          border: 8px solid #111827; border-radius: 34px; background: #0f172a;
          box-shadow: 0 14px 40px rgba(15,23,42,.25); }
        .phone-screen { background: #f8fafc; border-radius: 20px; padding: 18px 14px; color: #0f172a; }
        .phone-header { display: flex; justify-content: space-between; font-size: 12px; color: #64748b; }
        .evidence-row { padding: 10px 0; border-bottom: 1px solid #e2e8f0; }
        .evidence-type { font-size: 11px; color: #0284c7; font-weight: 700; letter-spacing: .08em; }
        .evidence-event { font-weight: 600; margin: 3px 0; }
        .evidence-ref { font-size: 11px; color: #64748b; }
        </style>
        """,
        unsafe_allow_html=True,
    )
    rows = "".join(
        f'<div class="evidence-row"><div class="evidence-type">{row["type"]} · {row["timestamp"]}</div>'
        f'<div class="evidence-event">{row["event"]}</div><div class="evidence-ref">Evidence link: {row["reference"]}</div></div>'
        for row in MOBILE_EVIDENCE.to_dict("records")
    )
    st.markdown(
        f'<div class="phone-shell"><div class="phone-screen"><div class="phone-header">'
        f"<span>9:41</span><span>LTE · 87%</span></div><h3>Evidence device</h3>{rows}</div></div>",
        unsafe_allow_html=True,
    )
