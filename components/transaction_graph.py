from __future__ import annotations

import networkx as nx
import pandas as pd
import plotly.graph_objects as go


def transaction_graph(
    transactions: pd.DataFrame,
    highlighted_accounts: tuple[str, ...] = (),
    highlighted_transactions: tuple[str, ...] = (),
) -> go.Figure:
    graph = nx.DiGraph()
    for _, row in transactions.iterrows():
        graph.add_edge(
            str(row["source_account"]),
            str(row["destination_account"]),
            transaction_id=str(row["transaction_id"]),
            amount=float(row["amount"]),
        )
    positions = nx.spring_layout(graph, seed=7, k=1.5)
    edge_traces = []
    for source, destination, data in graph.edges(data=True):
        x0, y0 = positions[source]
        x1, y1 = positions[destination]
        active = data["transaction_id"] in highlighted_transactions
        edge_traces.append(
            go.Scatter(
                x=[x0, x1],
                y=[y0, y1],
                mode="lines",
                line={"color": "#f59e0b" if active else "#64748b", "width": 4 if active else 1.5},
                hovertemplate=f'{data["transaction_id"]}<br>₹{data["amount"]:,.0f}<extra></extra>',
            )
        )
    node_x = [positions[node][0] for node in graph.nodes]
    node_y = [positions[node][1] for node in graph.nodes]
    node_colors = [
        "#f59e0b" if node in highlighted_accounts else "#38bdf8"
        for node in graph.nodes
    ]
    node_trace = go.Scatter(
        x=node_x,
        y=node_y,
        mode="markers+text",
        text=list(graph.nodes),
        textposition="top center",
        hovertemplate="%{text}<extra></extra>",
        marker={"size": 28, "color": node_colors, "line": {"width": 2, "color": "#0f172a"}},
    )
    figure = go.Figure([*edge_traces, node_trace])
    figure.update_layout(
        annotations=[
            {
                "x": positions[destination][0],
                "y": positions[destination][1],
                "ax": positions[source][0],
                "ay": positions[source][1],
                "xref": "x",
                "yref": "y",
                "axref": "x",
                "ayref": "y",
                "showarrow": True,
                "arrowhead": 3,
                "arrowsize": 1,
                "arrowwidth": 1,
                "arrowcolor": "#f59e0b" if data["transaction_id"] in highlighted_transactions else "#64748b",
            }
            for source, destination, data in graph.edges(data=True)
        ],
    )
    figure.update_layout(
        height=520,
        margin={"l": 10, "r": 10, "t": 20, "b": 10},
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        showlegend=False,
        xaxis={"visible": False},
        yaxis={"visible": False},
    )
    return figure
