"""求职博主内容生成工具。"""

from __future__ import annotations

import os

import streamlit as st
from dotenv import load_dotenv

from config.style_config import StyleConfig, safe_get_secrets_section
from services.llm_client import LLMClient
from ui.sidebar import render_sidebar
from ui.tab_jobs import render_tab_jobs
from ui.tab_rewrite import render_tab_rewrite
from ui.tab_settings import render_tab_settings

load_dotenv()

st.set_page_config(
    page_title="摆渡计划内容生成工具",
    page_icon="📦",
    layout="wide",
)


def get_api_config() -> dict:
    return {
        "api_key": os.getenv("DEEPSEEK_API_KEY"),
        "base_url": os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com"),
        "extraction_model": os.getenv("EXTRACTION_MODEL", "deepseek-chat"),
        "analysis_model": os.getenv("ANALYSIS_MODEL", "deepseek-chat"),
        "rewrite_model": os.getenv("REWRITE_MODEL", "deepseek-chat"),
    }


def init_session():
    if "style_config" not in st.session_state:
        secrets_style = safe_get_secrets_section("style")
        st.session_state.style_config = StyleConfig.from_secrets(
            secrets_style if secrets_style else None
        )

    if "session_style_overrides" not in st.session_state:
        st.session_state.session_style_overrides = {}


def get_active_config() -> StyleConfig:
    base = st.session_state.style_config
    overrides = st.session_state.session_style_overrides
    return base.with_overrides(overrides) if overrides else base


def main():
    init_session()

    st.title("摆渡计划内容生成工具")
    st.caption("投递信息整理 + 文章洗稿 | 风格统一管理 | AI 驱动")

    render_sidebar()

    api = get_api_config()
    client = None
    if api["api_key"]:
        client = LLMClient(
            api_key=api["api_key"],
            base_url=api["base_url"],
            default_model=api["extraction_model"],
        )
    else:
        st.warning("未配置 DEEPSEEK_API_KEY，请在 .env 文件中设置。")

    active_config = get_active_config()
    active_config.extraction_model = api["extraction_model"]
    active_config.analysis_model = api["analysis_model"]
    active_config.rewrite_model = api["rewrite_model"]

    tab1, tab2, tab3 = st.tabs(["投递信息整理", "文章洗稿", "风格设置"])

    with tab1:
        render_tab_jobs(active_config, client)

    with tab2:
        render_tab_rewrite(active_config, client)

    with tab3:
        render_tab_settings()


if __name__ == "__main__":
    main()
