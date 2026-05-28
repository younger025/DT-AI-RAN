import streamlit as st
from src.config import (
    DEFAULT_FREQUENCY_GHZ,
    DEFAULT_TX_POWER_DBM,
    DEFAULT_BANDWIDTH_MHZ,
    DEFAULT_RANDOM_SEED,
)
from src.ui.i18n import t


def render_sidebar() -> dict:
    with st.sidebar:
        lang_options = {"zh": "中文", "en": "English"}
        current_lang = st.session_state.get("language", "zh")
        lang_index = 0 if current_lang == "zh" else 1

        st.selectbox(
            t("language"),
            options=list(lang_options.keys()),
            format_func=lambda x: lang_options[x],
            index=lang_index,
            key="_lang_selector",
            on_change=_on_lang_change,
        )

    st.sidebar.header(t("sidebar_header"))

    scenario_options = {
        "shanghai_cbd_demo": t("scenario_shanghai"),
        "shenzhen_canyon_demo": t("scenario_shenzhen"),
        "beijing_dense_demo": t("beijing CBD Style") if st.session_state.get("language", "zh") == "en" else t("scenario_beijing"),
    }

    scenario_id = st.sidebar.selectbox(
        t("scenario_label"),
        options=list(scenario_options.keys()),
        format_func=lambda x: {
            "shanghai_cbd_demo": t("scenario_shanghai"),
            "shenzhen_canyon_demo": t("scenario_shenzhen"),
            "beijing_dense_demo": t("scenario_beijing"),
        }[x],
        index=0,
    )

    mode_format = {
        "traditional": t("mode_traditional"),
        "dt_ran": t("mode_dt_ran"),
        "compare": t("mode_compare"),
    }

    mode = st.sidebar.radio(
        t("mode_label"),
        options=["traditional", "dt_ran", "compare"],
        format_func=lambda x: mode_format[x],
        index=1,
    )

    st.sidebar.divider()

    frequency_ghz = st.sidebar.slider(
        t("frequency_label"),
        min_value=24.0,
        max_value=100.0,
        value=DEFAULT_FREQUENCY_GHZ,
        step=1.0,
    )

    tx_power_dbm = st.sidebar.slider(
        t("tx_power_label"),
        min_value=20.0,
        max_value=43.0,
        value=DEFAULT_TX_POWER_DBM,
        step=1.0,
    )

    bandwidth_mhz = st.sidebar.slider(
        t("bandwidth_label"),
        min_value=20.0,
        max_value=400.0,
        value=DEFAULT_BANDWIDTH_MHZ,
        step=10.0,
    )

    st.sidebar.divider()

    show_all_paths = st.sidebar.checkbox(t("show_all_paths"), value=False)
    show_coverage = st.sidebar.checkbox(t("show_coverage"), value=True)
    enable_mobility = st.sidebar.checkbox(t("enable_mobility"), value=False)
    seed = st.sidebar.number_input(t("seed_label"), value=DEFAULT_RANDOM_SEED, step=1)

    return {
        "scenario_id": scenario_id,
        "mode": mode,
        "frequency_ghz": frequency_ghz,
        "tx_power_dbm": tx_power_dbm,
        "bandwidth_mhz": bandwidth_mhz,
        "enable_mobility": enable_mobility,
        "show_all_paths": show_all_paths,
        "show_coverage": show_coverage,
        "seed": seed,
    }


def _on_lang_change():
    st.session_state["language"] = st.session_state["_lang_selector"]
