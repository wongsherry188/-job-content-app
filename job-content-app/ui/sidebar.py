"""侧边栏：仅保留运行状态与快捷提示。"""

import streamlit as st


def render_sidebar() -> dict:
    with st.sidebar:
        st.header("快速状态")
        st.caption("风格配置已集中到“风格设置”页。")
        st.divider()
        st.caption("API Key 和模型配置通过 `.env` 管理。")

    return {}
