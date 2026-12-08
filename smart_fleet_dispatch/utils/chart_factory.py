from __future__ import annotations

import plotly.graph_objects as go


class ChartFactory:
    @staticmethod
    def revenue_trend(rows: list[dict]) -> str:
        figure = go.Figure()
        figure.add_trace(go.Bar(x=[r["bucket"] for r in rows], y=[r["total_revenue"] for r in rows], name="Revenue"))
        figure.update_layout(template="plotly_white", margin=dict(l=24, r=24, t=32, b=24), height=360)
        return figure.to_html(include_plotlyjs="cdn", full_html=False)

    @staticmethod
    def ride_counts(rows: list[dict]) -> str:
        figure = go.Figure()
        figure.add_trace(go.Scatter(x=[r["bucket"] for r in rows], y=[r["ride_count"] for r in rows], mode="lines+markers"))
        figure.update_layout(template="plotly_white", margin=dict(l=24, r=24, t=32, b=24), height=320)
        return figure.to_html(include_plotlyjs="cdn", full_html=False)

    @staticmethod
    def utilization(rows: list[dict]) -> str:
        figure = go.Figure()
        figure.add_trace(go.Bar(x=[r["name"] for r in rows], y=[r["utilization_percent"] for r in rows]))
        figure.update_layout(template="plotly_white", margin=dict(l=24, r=24, t=32, b=80), height=360)
        return figure.to_html(include_plotlyjs="cdn", full_html=False)

