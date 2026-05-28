import streamlit as st
import pandas as pd
from src.data_models import SimulationResult
from src.ui.i18n import t


def render_kpi_tab(
    result: SimulationResult | None, comparison: dict | None
) -> None:
    st.header(t("kpi_header"))

    if result is not None:
        mode_name = t("mode_dt_ran") if result.mode == "dt_ran" else t("mode_traditional")
        st.subheader(t("kpi_mode_label").format(mode=mode_name))

        st.markdown(f"#### {t('kpi_global_title')}")
        cols = st.columns(5)
        kpis = result.global_kpis
        with cols[0]:
            st.metric(t("kpi_avg_sinr"), f"{kpis['avg_sinr_db']:.1f} dB")
        with cols[1]:
            st.metric(t("kpi_avg_throughput"), f"{kpis['avg_throughput_mbps']:.1f} Mbps")
        with cols[2]:
            st.metric(t("kpi_avg_path_loss"), f"{kpis['avg_path_loss_db']:.1f} dB")
        with cols[3]:
            st.metric(t("kpi_avg_bler"), f"{kpis['avg_bler']:.2%}")
        with cols[4]:
            st.metric(t("kpi_outage"), f"{kpis['outage_probability']:.1%}")

        st.markdown(f"#### {t('kpi_per_ue_title')}")
        rows = []
        for ue_id, decision in result.decisions_by_ue.items():
            paths = result.paths_by_ue.get(ue_id, [])
            selected_path = None
            all_path_info = []
            for p in paths:
                info = f"{p.path_type}({p.sinr_db:.1f}dB)"
                all_path_info.append(info)
                if p.id == decision.selected_path_id:
                    selected_path = p

            if selected_path:
                rows.append({
                    t("kpi_ue_col"): ue_id,
                    t("kpi_all_paths_col"): " | ".join(all_path_info),
                    t("kpi_selected_col"): selected_path.path_type.upper(),
                    t("kpi_sinr_col"): f"{selected_path.sinr_db:.1f}",
                    t("kpi_tput_col"): f"{selected_path.throughput_mbps:.1f}",
                    t("kpi_pl_col"): f"{selected_path.path_loss_db:.1f}",
                    t("kpi_bler_col"): f"{selected_path.bler:.2%}",
                    t("kpi_score_col"): f"{selected_path.score:.3f}",
                })

        if rows:
            df = pd.DataFrame(rows)
            st.dataframe(df, use_container_width=True, hide_index=True)

    if comparison is not None:
        st.divider()
        st.subheader(t("kpi_compare_summary"))
        col1, col2, col3, col4, col5 = st.columns(5)
        with col1:
            st.metric(t("kpi_sinr_gain"), f"{comparison['sinr_gain_db']:+.1f} dB", delta_color="normal")
        with col2:
            st.metric(t("kpi_tput_gain"), f"{comparison['throughput_gain_ratio']:.1f}x", delta_color="normal")
        with col3:
            st.metric(t("kpi_pl_reduction"), f"{comparison['path_loss_reduction_db']:.1f} dB", delta_color="normal")
        with col4:
            st.metric(t("kpi_bler_reduction"), f"{comparison['bler_reduction']:.2%}", delta_color="normal")
        with col5:
            st.metric(t("kpi_outage_reduction"), f"{comparison['outage_reduction']:.1%}", delta_color="normal")
