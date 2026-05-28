import streamlit as st
import pandas as pd
from src.data_models import SimulationResult
from src.ui.i18n import t


def render_global_kpi_cards(global_kpis: dict) -> None:
    cols = st.columns(5)
    with cols[0]:
        st.metric(t("kpi_avg_sinr"), f"{global_kpis['avg_sinr_db']:.1f} dB")
    with cols[1]:
        st.metric(t("kpi_avg_throughput"), f"{global_kpis['avg_throughput_mbps']:.1f} Mbps")
    with cols[2]:
        st.metric(t("kpi_avg_path_loss"), f"{global_kpis['avg_path_loss_db']:.1f} dB")
    with cols[3]:
        st.metric(t("kpi_avg_bler"), f"{global_kpis['avg_bler']:.2%}")
    with cols[4]:
        st.metric(t("kpi_outage"), f"{global_kpis['outage_probability']:.1%}")


def render_comparison_kpi_cards(comparison: dict) -> None:
    trad = comparison.get("traditional_kpis", {})
    dt_ran = comparison.get("dt_ran_kpis", {})

    col1, col2, col3, col4, col5 = st.columns(5)

    with col1:
        delta = comparison.get("sinr_gain_db", 0)
        st.metric(
            t("kpi_avg_sinr"),
            f"{dt_ran.get('avg_sinr_db', 0):.1f} dB",
            delta=f"{delta:+.1f} dB",
            delta_color="normal" if delta > 0 else "inverse",
        )

    with col2:
        ratio = comparison.get("throughput_gain_ratio", 1.0)
        st.metric(
            t("kpi_avg_throughput"),
            f"{dt_ran.get('avg_throughput_mbps', 0):.1f} Mbps",
            delta=f"{ratio:.1f}x",
            delta_color="normal" if ratio > 1 else "inverse",
        )

    with col3:
        reduction = comparison.get("path_loss_reduction_db", 0)
        st.metric(
            t("kpi_avg_path_loss"),
            f"{dt_ran.get('avg_path_loss_db', 0):.1f} dB",
            delta=f"{-reduction:+.1f} dB",
            delta_color="inverse" if reduction > 0 else "normal",
        )

    with col4:
        dt_bler = dt_ran.get("avg_bler", 0)
        reduction = comparison.get("bler_reduction", 0)
        st.metric(
            t("kpi_avg_bler"),
            f"{dt_bler:.2%}",
            delta=f"{-reduction:+.2%}",
            delta_color="inverse" if reduction > 0 else "normal",
        )

    with col5:
        dt_outage = dt_ran.get("outage_probability", 0)
        reduction = comparison.get("outage_reduction", 0)
        st.metric(
            t("kpi_outage"),
            f"{dt_outage:.1%}",
            delta=f"{-reduction:+.1%}",
            delta_color="inverse" if reduction > 0 else "normal",
        )


def render_ue_path_table(result: SimulationResult) -> None:
    rows = []
    for ue_id, decision in result.decisions_by_ue.items():
        paths = result.paths_by_ue.get(ue_id, [])
        selected_path = None
        for p in paths:
            if p.id == decision.selected_path_id:
                selected_path = p
                break

        if selected_path:
            rows.append({
                t("kpi_ue_col"): ue_id,
                t("kpi_path_type_col"): selected_path.path_type.upper(),
                t("kpi_distance_col"): f"{selected_path.distance_m:.1f}",
                t("kpi_pl_col"): f"{selected_path.path_loss_db:.1f}",
                t("kpi_sinr_col"): f"{selected_path.sinr_db:.1f}",
                t("kpi_tput_col"): f"{selected_path.throughput_mbps:.1f}",
                t("kpi_bler_col"): f"{selected_path.bler:.2%}",
                t("kpi_score_col"): f"{selected_path.score:.3f}",
                t("kpi_decision_col"): decision.reason[:80] + "..." if len(decision.reason) > 80 else decision.reason,
            })

    if rows:
        df = pd.DataFrame(rows)
        st.dataframe(df, use_container_width=True, hide_index=True)
