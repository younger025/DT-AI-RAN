import streamlit as st
from src.ui.i18n import t


def render_story_tab() -> None:
    st.header(t("story_header"))

    st.markdown(
        f"""<div style="text-align: center; font-size: 1.05em; color: #175CD3; background-color: #EFF8FF; padding: 16px 20px; border-radius: 10px; margin: 16px 0; line-height: 1.7;">
        {t("story_quote")}
        </div>""",
        unsafe_allow_html=True,
    )

    st.divider()

    with st.container():
        st.subheader(t("story_act1_title"))
        col1, col2 = st.columns([1, 2])
        with col1:
            st.markdown(t("story_act1_left"))
        with col2:
            st.info(t("story_act1_right"))

    st.divider()

    with st.container():
        st.subheader(t("story_act2_title"))
        col1, col2 = st.columns([1, 2])
        with col1:
            st.markdown(t("story_act2_left"))
        with col2:
            st.success(t("story_act2_right"))

    st.divider()

    with st.container():
        st.subheader(t("story_act3_title"))
        st.markdown(t("story_act3_table"))

    st.divider()

    with st.container():
        st.subheader(t("story_act4_title"))
        st.markdown(t("story_act4_text"))

    st.divider()

    with st.container():
        st.subheader(t("story_act5_title"))
        st.markdown(t("story_act5_text"))

    st.divider()

    st.info(t("story_future"))
