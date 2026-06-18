"""风格设置 Tab。"""

import streamlit as st

from config.style_config import Audience, DateFormat, Platform, StyleConfig, TableStyle, Tone


def render_tab_settings():
    st.subheader("风格设置")
    st.caption("统一管理写作风格、长度和表格展示。")

    config: StyleConfig = st.session_state.get("style_config", StyleConfig())

    col_left, col_right = st.columns(2)

    with col_left:
        st.markdown("#### 语气与人设")

        tone = st.selectbox(
            "写作语气",
            options=["formal", "semi-formal", "casual", "lively"],
            format_func=lambda x: {
                "formal": "正式专业",
                "semi-formal": "半正式",
                "casual": "口语化",
                "lively": "活泼生动",
            }.get(x, x),
            index=["formal", "semi-formal", "casual", "lively"].index(config.tone),
            key="settings_tone",
        )

        target_audience = st.selectbox(
            "目标受众",
            options=["在校生", "应届生", "社招", "转行"],
            index=["在校生", "应届生", "社招", "转行"].index(config.target_audience),
            key="settings_audience",
        )

        platform_style = st.selectbox(
            "平台风格",
            options=["小红书", "公众号", "知乎", "微博"],
            index=["小红书", "公众号", "知乎", "微博"].index(config.platform_style),
            key="settings_platform",
        )

        persona_description = st.text_area(
            "人设描述",
            value=config.persona_description,
            height=120,
            key="settings_persona",
        )

    with col_right:
        st.markdown("#### 内容控制")

        default_article_length = st.slider(
            "默认文章字数",
            min_value=400,
            max_value=3000,
            value=config.default_article_length,
            step=100,
            key="settings_length",
        )

        max_analysis_words = st.slider(
            "每条分析字数上限",
            min_value=50,
            max_value=200,
            value=config.max_analysis_words,
            step=10,
            key="settings_analysis_words",
        )

        use_emoji = st.checkbox(
            "使用 Emoji",
            value=config.use_emoji,
            key="settings_emoji",
        )

        st.markdown("#### 格式偏好")

        date_format = st.selectbox(
            "日期格式",
            options=["YYYY-MM-DD", "MM月DD日", "M月D日"],
            index=["YYYY-MM-DD", "MM月DD日", "M月D日"].index(config.date_format),
            key="settings_datefmt",
        )

        table_style = st.selectbox(
            "表格风格",
            options=["简洁", "带emoji", "带标签"],
            index=["简洁", "带emoji", "带标签"].index(config.table_style),
            key="settings_tablestyle",
        )

    updated_config = StyleConfig(
        tone=tone,
        persona_description=persona_description,
        target_audience=target_audience,
        platform_style=platform_style,
        default_article_length=default_article_length,
        max_analysis_words=max_analysis_words,
        use_emoji=use_emoji,
        date_format=date_format,
        table_style=table_style,
        extraction_model=config.extraction_model,
        analysis_model=config.analysis_model,
        rewrite_model=config.rewrite_model,
    )

    st.divider()

    col_a, col_b, col_c = st.columns([1, 1, 2])

    with col_a:
        if st.button("应用到本会话", type="primary", use_container_width=True):
            st.session_state.style_config = updated_config
            st.session_state.session_style_overrides = {}
            st.success("已应用。切换到 Tab 1/2 即可生效。")
            st.rerun()

    with col_b:
        if st.button("恢复默认", use_container_width=True):
            st.session_state.style_config = StyleConfig()
            st.session_state.session_style_overrides = {}
            st.success("已恢复默认配置。")
            st.rerun()

    st.markdown("---")
    st.markdown("#### 当前配置")
    st.code(updated_config.to_toml(), language="toml")

    with st.expander("完整配置"):
        st.json(updated_config.to_dict())
