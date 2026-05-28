import streamlit as st
from src.data_models import SimulationResult
from src.visualization.plotly_scene import build_scene_figure
from src.visualization.plotly_compare import (
    build_kpi_comparison_bar,
    build_per_ue_throughput_chart,
    build_per_ue_sinr_chart,
)
from src.visualization.kpi_cards import render_comparison_kpi_cards, render_ue_path_table
from src.ui.i18n import t


def render_compare_tab(
    traditional_result: SimulationResult,
    dt_result: SimulationResult,
    comparison: dict,
    ui_state: dict,
) -> None:
    st.subheader(t("compare_title"))

    st.markdown(f"### {t('compare_scoreboard')}")
    render_comparison_kpi_cards(comparison)

    st.divider()

    st.markdown(f"### {t('compare_3d_title')}")
    col1, col2 = st.columns(2)

    with col1:
        st.caption(t("compare_trad_label"))
        fig_trad = build_scene_figure(
            result=traditional_result,
            show_all_paths=ui_state.get("show_all_paths", False),
            show_selected_only=False,
            show_coverage=False,
            title="",
        )
        fig_trad.update_layout(height=450)
        st.plotly_chart(fig_trad, use_container_width=True)

    with col2:
        st.caption(t("compare_dt_label"))
        fig_dt = build_scene_figure(
            result=dt_result,
            show_all_paths=ui_state.get("show_all_paths", False),
            show_selected_only=True,
            show_coverage=False,
            title="",
        )
        fig_dt.update_layout(height=450)
        st.plotly_chart(fig_dt, use_container_width=True)

    st.divider()

    st.markdown(f"### {t('compare_charts_title')}")
    bar_fig = build_kpi_comparison_bar(comparison)
    st.plotly_chart(bar_fig, use_container_width=True)

    col3, col4 = st.columns(2)
    with col3:
        sinr_fig = build_per_ue_sinr_chart(traditional_result, dt_result)
        st.plotly_chart(sinr_fig, use_container_width=True)
    with col4:
        tput_fig = build_per_ue_throughput_chart(traditional_result, dt_result)
        st.plotly_chart(tput_fig, use_container_width=True)

    st.divider()

    st.markdown(f"### {t('compare_table_title')}")
    render_ue_path_table(dt_result)
