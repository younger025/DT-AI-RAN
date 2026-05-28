import plotly.graph_objects as go
from plotly.subplots import make_subplots
from src.data_models import SimulationResult
from src.config import (
    KPI_COLOR_TRADITIONAL,
    KPI_COLOR_DT_RAN,
    COLOR_PLOT_BG,
    COLOR_PLOT_PAPER_BG,
    COLOR_PLOT_FONT,
    COLOR_PLOT_AXIS,
)
from src.ui.i18n import t


def build_kpi_comparison_bar(comparison: dict):
    fig = make_subplots(
        rows=2, cols=2,
        subplot_titles=(
            t("kpi_avg_sinr"), t("kpi_avg_throughput"),
            t("kpi_avg_path_loss"), t("kpi_outage"),
        ),
        horizontal_spacing=0.15,
        vertical_spacing=0.22,
    )

    trad = comparison.get("traditional_kpis", {})
    dt_ran = comparison.get("dt_ran_kpis", {})

    categories = ["Traditional", "DT-RAN"]
    colors = [KPI_COLOR_TRADITIONAL, KPI_COLOR_DT_RAN]

    fig.add_trace(
        go.Bar(x=categories, y=[trad.get("avg_sinr_db", 0), dt_ran.get("avg_sinr_db", 0)],
               marker_color=colors, texttemplate="%{y:.1f}", textposition="outside"),
        row=1, col=1,
    )
    fig.add_trace(
        go.Bar(x=categories, y=[trad.get("avg_throughput_mbps", 0), dt_ran.get("avg_throughput_mbps", 0)],
               marker_color=colors, texttemplate="%{y:.1f}", textposition="outside"),
        row=1, col=2,
    )
    fig.add_trace(
        go.Bar(x=categories, y=[trad.get("avg_path_loss_db", 0), dt_ran.get("avg_path_loss_db", 0)],
               marker_color=colors, texttemplate="%{y:.1f}", textposition="outside"),
        row=2, col=1,
    )
    fig.add_trace(
        go.Bar(x=categories, y=[trad.get("outage_probability", 0), dt_ran.get("outage_probability", 0)],
               marker_color=colors, texttemplate="%{y:.2f}", textposition="outside"),
        row=2, col=2,
    )

    fig.update_layout(
        height=500,
        showlegend=False,
        paper_bgcolor=COLOR_PLOT_PAPER_BG,
        plot_bgcolor=COLOR_PLOT_BG,
        font=dict(color=COLOR_PLOT_FONT),
        title=dict(
            text=t("compare_title_bar").format(
                sinr=comparison.get("sinr_gain_db", 0),
                tput=comparison.get("throughput_gain_ratio", 1.0),
                outage=comparison.get("outage_reduction", 0),
            ),
            font=dict(size=13, color=COLOR_PLOT_FONT),
        ),
    )
    fig.update_xaxes(tickfont=dict(color=COLOR_PLOT_AXIS))
    fig.update_yaxes(tickfont=dict(color=COLOR_PLOT_AXIS))

    return fig


def build_per_ue_throughput_chart(
    traditional_result: SimulationResult,
    dt_result: SimulationResult,
):
    ue_ids = list(traditional_result.decisions_by_ue.keys())

    trad_tputs = []
    dt_tputs = []
    for ue_id in ue_ids:
        trad_path = _get_selected_path(traditional_result, ue_id)
        dt_path = _get_selected_path(dt_result, ue_id)
        trad_tputs.append(trad_path.throughput_mbps if trad_path else 0)
        dt_tputs.append(dt_path.throughput_mbps if dt_path else 0)

    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=ue_ids, y=trad_tputs, name="Traditional RAN",
        marker_color=KPI_COLOR_TRADITIONAL, texttemplate="%{y:.0f}", textposition="outside",
    ))
    fig.add_trace(go.Bar(
        x=ue_ids, y=dt_tputs, name="DT-RAN",
        marker_color=KPI_COLOR_DT_RAN, texttemplate="%{y:.0f}", textposition="outside",
    ))

    fig.update_layout(
        height=350,
        paper_bgcolor=COLOR_PLOT_PAPER_BG,
        plot_bgcolor=COLOR_PLOT_BG,
        font=dict(color=COLOR_PLOT_FONT),
        title=dict(text=t("compare_tput_chart_title"), font=dict(color=COLOR_PLOT_FONT)),
        legend=dict(font=dict(color=COLOR_PLOT_FONT)),
        barmode="group",
    )
    fig.update_xaxes(tickfont=dict(color=COLOR_PLOT_AXIS))
    fig.update_yaxes(tickfont=dict(color=COLOR_PLOT_AXIS), title="Throughput (Mbps)")

    return fig


def build_per_ue_sinr_chart(
    traditional_result: SimulationResult,
    dt_result: SimulationResult,
):
    ue_ids = list(traditional_result.decisions_by_ue.keys())

    trad_sinrs = []
    dt_sinrs = []
    for ue_id in ue_ids:
        trad_path = _get_selected_path(traditional_result, ue_id)
        dt_path = _get_selected_path(dt_result, ue_id)
        trad_sinrs.append(trad_path.sinr_db if trad_path else -999)
        dt_sinrs.append(dt_path.sinr_db if dt_path else -999)

    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=ue_ids, y=trad_sinrs, name="Traditional RAN",
        marker_color=KPI_COLOR_TRADITIONAL, texttemplate="%{y:.0f}", textposition="outside",
    ))
    fig.add_trace(go.Bar(
        x=ue_ids, y=dt_sinrs, name="DT-RAN",
        marker_color=KPI_COLOR_DT_RAN, texttemplate="%{y:.0f}", textposition="outside",
    ))

    fig.update_layout(
        height=350,
        paper_bgcolor=COLOR_PLOT_PAPER_BG,
        plot_bgcolor=COLOR_PLOT_BG,
        font=dict(color=COLOR_PLOT_FONT),
        title=dict(text=t("compare_sinr_chart_title"), font=dict(color=COLOR_PLOT_FONT)),
        legend=dict(font=dict(color=COLOR_PLOT_FONT)),
        barmode="group",
    )
    fig.update_xaxes(tickfont=dict(color=COLOR_PLOT_AXIS))
    fig.update_yaxes(tickfont=dict(color=COLOR_PLOT_AXIS), title="SINR (dB)")

    return fig


def _get_selected_path(result: SimulationResult, ue_id: str):
    decision = result.decisions_by_ue.get(ue_id)
    if not decision:
        return None
    paths = result.paths_by_ue.get(ue_id, [])
    for p in paths:
        if p.id == decision.selected_path_id:
            return p
    return None
