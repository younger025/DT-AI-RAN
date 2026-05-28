import streamlit as st
from src.data_models import SimulationResult
from src.visualization.plotly_scene import build_scene_figure
from src.visualization.kpi_cards import render_global_kpi_cards, render_ue_path_table
from src.ui.i18n import t


def render_scene_tab(result: SimulationResult, ui_state: dict) -> None:
    is_dt = result.mode == "dt_ran"

    if is_dt:
        st.subheader(t("scene_title_dt"))
        st.caption(t("scene_caption_dt"))
    else:
        st.subheader(t("scene_title_trad"))
        st.caption(t("scene_caption_trad"))

    fig = build_scene_figure(
        result=result,
        show_all_paths=ui_state.get("show_all_paths", False),
        show_selected_only=is_dt,
        show_coverage=ui_state.get("show_coverage", True),
        title="",
    )
    st.plotly_chart(fig, use_container_width=True)

    st.subheader(t("scene_kpi_title"))
    render_global_kpi_cards(result.global_kpis)

    st.subheader(t("scene_table_title"))
    render_ue_path_table(result)
