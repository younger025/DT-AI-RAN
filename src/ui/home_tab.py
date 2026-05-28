import streamlit as st
from src.ui.i18n import t


def render_home_page():
    st.markdown(
        """
        <style>
        .one-sentence {
            font-size: 18px;
            font-weight: 600;
            color: #175CD3;
            background-color: #EFF8FF;
            padding: 18px 24px;
            border-radius: 12px;
            border-left: 5px solid #2E90FA;
            margin-top: 16px;
            margin-bottom: 20px;
            line-height: 1.7;
        }
        .section-title {
            font-size: 26px;
            font-weight: 700;
            color: #101828;
            margin-top: 40px;
            margin-bottom: 14px;
            padding-bottom: 8px;
            border-bottom: 2px solid #E5E7EB;
        }
        .section-text {
            font-size: 16px;
            line-height: 1.85;
            color: #4B5563;
        }
        .tag {
            display: inline-block;
            padding: 6px 14px;
            margin-right: 8px;
            margin-top: 8px;
            background-color: #F3F4F6;
            color: #374151;
            border-radius: 20px;
            font-size: 13px;
            font-weight: 600;
        }
        .card {
            background-color: #FFFFFF;
            border: 1px solid #E5E7EB;
            border-radius: 14px;
            padding: 22px;
            min-height: 180px;
            box-shadow: 0 1px 3px rgba(16, 24, 40, 0.06), 0 1px 2px rgba(16, 24, 40, 0.04);
            transition: box-shadow 0.2s;
        }
        .card:hover {
            box-shadow: 0 4px 12px rgba(16, 24, 40, 0.08);
        }
        .card-title {
            font-size: 18px;
            font-weight: 700;
            color: #101828;
            margin-bottom: 10px;
        }
        .card-text {
            font-size: 15px;
            line-height: 1.75;
            color: #4B5563;
        }
        .highlight-box {
            background-color: #F9FAFB;
            border: 1px solid #E5E7EB;
            border-radius: 14px;
            padding: 24px;
            margin-top: 16px;
        }
        .final-summary {
            font-size: 20px;
            font-weight: 700;
            text-align: center;
            color: #101828;
            background: linear-gradient(90deg, #EFF8FF, #F5F3FF);
            border-radius: 16px;
            padding: 28px;
            margin-top: 30px;
            margin-bottom: 20px;
            line-height: 1.6;
        }
        .stButton > button {
            border-radius: 10px;
            font-weight: 600;
            font-size: 14px;
            padding: 10px 16px;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(f'<div class="one-sentence">{t("home_tagline")}</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="section-text">{t("home_intro")}</div>', unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    col1, col2, col3 = st.columns([1, 1, 1])
    with col1:
        st.button(t("home_btn_scene"), use_container_width=True, key="btn_scene", on_click=None)
    with col2:
        st.button(t("home_btn_compare"), use_container_width=True, key="btn_compare", on_click=None)
    with col3:
        st.button(t("home_btn_algorithm"), use_container_width=True, key="btn_algorithm", on_click=None)

    st.markdown(f'<div class="section-title">{t("home_section_position")}</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="section-text">{t("home_position_text")}</div>', unsafe_allow_html=True)

    st.markdown(
        f"""<div>
            <span class="tag">{t("home_tag_dt")}</span>
            <span class="tag">{t("home_tag_airan")}</span>
            <span class="tag">{t("home_tag_6g")}</span>
            <span class="tag">{t("home_tag_ray")}</span>
            <span class="tag">{t("home_tag_kpi")}</span>
        </div>""",
        unsafe_allow_html=True,
    )

    st.markdown(f'<div class="section-title">{t("home_section_features")}</div>', unsafe_allow_html=True)

    r1c1, r1c2, r1c3 = st.columns(3)
    with r1c1:
        st.markdown(f"""<div class="card"><div class="card-title">{t("home_feat1_title")}</div><div class="card-text">{t("home_feat1_desc")}</div></div>""", unsafe_allow_html=True)
    with r1c2:
        st.markdown(f"""<div class="card"><div class="card-title">{t("home_feat2_title")}</div><div class="card-text">{t("home_feat2_desc")}</div></div>""", unsafe_allow_html=True)
    with r1c3:
        st.markdown(f"""<div class="card"><div class="card-title">{t("home_feat3_title")}</div><div class="card-text">{t("home_feat3_desc")}</div></div>""", unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    r2c1, r2c2, r2c3 = st.columns(3)
    with r2c1:
        st.markdown(f"""<div class="card"><div class="card-title">{t("home_feat4_title")}</div><div class="card-text">{t("home_feat4_desc")}</div></div>""", unsafe_allow_html=True)
    with r2c2:
        st.markdown(f"""<div class="card"><div class="card-title">{t("home_feat5_title")}</div><div class="card-text">{t("home_feat5_desc")}</div></div>""", unsafe_allow_html=True)
    with r2c3:
        st.markdown(f"""<div class="card"><div class="card-title">{t("home_feat6_title")}</div><div class="card-text">{t("home_feat6_desc")}</div></div>""", unsafe_allow_html=True)

    st.markdown(f'<div class="section-title">{t("home_section_why")}</div>', unsafe_allow_html=True)
    st.markdown(f"""<div class="highlight-box"><div class="section-text">{t("home_why_text")}</div></div>""", unsafe_allow_html=True)

    vc1, vc2, vc3 = st.columns(3)
    with vc1:
        st.metric(t("home_value1_label"), t("home_value1_value"), delta=t("home_value1_delta"), delta_color="inverse")
    with vc2:
        st.metric(t("home_value2_label"), t("home_value2_value"), delta=t("home_value2_delta"), delta_color="normal")
    with vc3:
        st.metric(t("home_value3_label"), t("home_value3_value"), delta=t("home_value3_delta"))

    st.markdown(f'<div class="section-title">{t("home_section_innovation")}</div>', unsafe_allow_html=True)

    ic1, ic2 = st.columns(2)
    with ic1:
        st.markdown(f"""<div class="card"><div class="card-title">{t("home_innov1_title")}</div><div class="card-text">{t("home_innov1_desc")}</div></div>""", unsafe_allow_html=True)
        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown(f"""<div class="card"><div class="card-title">{t("home_innov3_title")}</div><div class="card-text">{t("home_innov3_desc")}</div></div>""", unsafe_allow_html=True)
    with ic2:
        st.markdown(f"""<div class="card"><div class="card-title">{t("home_innov2_title")}</div><div class="card-text">{t("home_innov2_desc")}</div></div>""", unsafe_allow_html=True)
        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown(f"""<div class="card"><div class="card-title">{t("home_innov4_title")}</div><div class="card-text">{t("home_innov4_desc")}</div></div>""", unsafe_allow_html=True)

    st.markdown(f'<div class="section-title">{t("home_section_future")}</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="section-text">{t("home_future_text")}</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="final-summary">{t("home_closing")}</div>', unsafe_allow_html=True)
