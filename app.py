import streamlit as st
from src.scenario.scenario_factory import create_scenario
from src.simulation.simulator import (
    build_simulation_config,
    run_simulation,
    run_compare_simulation,
)
from src.ui.sidebar import render_sidebar
from src.ui.home_tab import render_home_page
from src.ui.story_tab import render_story_tab
from src.ui.scene_tab import render_scene_tab
from src.ui.compare_tab import render_compare_tab
from src.ui.kpi_tab import render_kpi_tab
from src.ui.algorithm_tab import render_algorithm_tab
from src.ui.i18n import t

st.set_page_config(
    page_title="DT-RAN Digital Twin Demo",
    page_icon="📡",
    layout="wide",
    initial_sidebar_state="expanded",
)

if "language" not in st.session_state:
    st.session_state["language"] = "zh"


@st.cache_resource
def _create_scenario(scenario_id, frequency_ghz, tx_power_dbm, seed):
    return create_scenario(
        scenario_id=scenario_id,
        frequency_ghz=frequency_ghz,
        tx_power_dbm=tx_power_dbm,
        seed=seed,
    )


def main():
    st.markdown(
        f"""
    <style>
    .app-header {{
        text-align: center;
        padding: 0.6rem 0 0.3rem 0;
    }}
    .app-header h1 {{
        font-size: 1.8rem;
        font-weight: 700;
        color: #101828;
        margin: 0;
    }}
    .app-header .sub {{
        font-size: 1rem;
        color: #175CD3;
        margin: 0.2rem 0 0 0;
        font-weight: 500;
    }}
    .app-header .sub2 {{
        font-size: 0.78rem;
        color: #6B7280;
        margin: 0.1rem 0 0 0;
    }}
    </style>
    <div class="app-header">
        <h1>📡 {t("app_title")}</h1>
        <p class="sub">{t("app_subtitle")}</p>
        <p class="sub2">{t("app_subsubtitle")}</p>
    </div>
    <hr style="border-color: #E5E7EB; margin: 0.4rem 0 0.6rem 0;">
    """,
        unsafe_allow_html=True,
    )

    ui_state = render_sidebar()

    scenario = _create_scenario(
        scenario_id=ui_state["scenario_id"],
        frequency_ghz=ui_state["frequency_ghz"],
        tx_power_dbm=ui_state["tx_power_dbm"],
        seed=ui_state["seed"],
    )

    config = build_simulation_config(
        frequency_ghz=ui_state["frequency_ghz"],
        tx_power_dbm=ui_state["tx_power_dbm"],
        bandwidth_mhz=ui_state["bandwidth_mhz"],
        noise_dbm=-94.0,
        mode=ui_state["mode"],
    )

    tabs = st.tabs([
        t("tab_home"),
        t("tab_story"),
        t("tab_scene"),
        t("tab_compare"),
        t("tab_kpi"),
        t("tab_algorithm"),
    ])

    current_mode = ui_state["mode"]

    with tabs[0]:
        render_home_page()

    with tabs[1]:
        render_story_tab()

    with tabs[2]:
        if current_mode == "compare":
            result = run_simulation(scenario, "dt_ran", build_simulation_config(
                frequency_ghz=ui_state["frequency_ghz"],
                tx_power_dbm=ui_state["tx_power_dbm"],
                bandwidth_mhz=ui_state["bandwidth_mhz"],
                noise_dbm=-94.0,
                mode="dt_ran",
            ))
            render_scene_tab(result, ui_state)
        else:
            result = run_simulation(scenario, current_mode, config)
            render_scene_tab(result, ui_state)

    with tabs[3]:
        traditional_result, dt_result, comparison = run_compare_simulation(scenario, config)
        render_compare_tab(traditional_result, dt_result, comparison, ui_state)

    with tabs[4]:
        if current_mode == "compare":
            trad_result_kpi = run_simulation(scenario, "traditional", build_simulation_config(
                frequency_ghz=ui_state["frequency_ghz"],
                tx_power_dbm=ui_state["tx_power_dbm"],
                bandwidth_mhz=ui_state["bandwidth_mhz"],
                noise_dbm=-94.0,
                mode="traditional",
            ))
            dt_result_kpi = run_simulation(scenario, "dt_ran", build_simulation_config(
                frequency_ghz=ui_state["frequency_ghz"],
                tx_power_dbm=ui_state["tx_power_dbm"],
                bandwidth_mhz=ui_state["bandwidth_mhz"],
                noise_dbm=-94.0,
                mode="dt_ran",
            ))
            from src.simulation.kpi_summary import compare_results
            comp = compare_results(trad_result_kpi, dt_result_kpi)
            render_kpi_tab(dt_result_kpi, comp)
        else:
            result = run_simulation(scenario, current_mode, config)
            render_kpi_tab(result, None)

    with tabs[5]:
        render_algorithm_tab()


if __name__ == "__main__":
    main()
