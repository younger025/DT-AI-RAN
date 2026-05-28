import streamlit as st
from src.ui.i18n import t


def render_algorithm_tab() -> None:
    st.header(t("algorithm_header"))

    st.markdown(t("algorithm_intro"))

    st.subheader(t("algorithm_current_title"))

    col1, col2 = st.columns(2)
    with col1:
        st.markdown(f"**{t('algorithm_trad_title')}**")
        st.markdown(t("algorithm_trad_desc"))
    with col2:
        st.markdown(f"**{t('algorithm_dt_title')}**")
        st.markdown(t("algorithm_dt_desc"))

    st.subheader(t("algorithm_interface_title"))

    st.code(
        """
class BeamOptimizerBase:
    name: str

    def select_best_path(
        self,
        ue: UserEquipment,
        candidate_paths: list[RayPath],
        scenario: Scenario,
        context: dict
    ) -> BeamDecision:
        raise NotImplementedError
        """,
        language="python",
    )

    st.subheader(t("algorithm_future_title"))
    st.markdown(t("algorithm_future_table"))

    st.subheader(t("algorithm_ray_title"))
    st.markdown(t("algorithm_ray_text"))

    st.subheader(t("algorithm_data_title"))
    st.markdown(t("algorithm_data_table"))

    st.info(t("algorithm_vision"))
