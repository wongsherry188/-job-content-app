"""投递信息整理 Tab。"""

import streamlit as st

from config.style_config import StyleConfig
from prompts.job_extraction import (
    EXTRACTION_SYSTEM_PROMPT,
    build_analysis_system_prompt,
    build_analysis_user_prompt,
    build_extraction_user_prompt,
)
from services.llm_client import LLMClient
from services.job_pipeline import build_input_signature, normalize_extracted_jobs, prepare_job_input
from utils.formatting import build_job_table, split_sections


def render_tab_jobs(config: StyleConfig, client: LLMClient | None):
    st.subheader("投递信息整理")
    st.caption("支持文本或 URL；先抽取，再分析。")

    if "job_results_cache" not in st.session_state:
        st.session_state.job_results_cache = {}

    raw_input = st.text_area(
        "粘贴职位信息",
        placeholder=(
            "支持任意格式文本，多个职位用 --- 分隔\n\n"
            "示例：\n"
            "字节跳动 后端开发实习生 6月30日截止 北京/上海\n"
            "---\n"
            "https://campus.alibaba.com/...\n"
        ),
        height=180,
        key="jobs_input",
    )

    col1, col2 = st.columns([1, 3])
    with col1:
        extract_btn = st.button(
            "提取并分析",
            type="primary",
            disabled=(not raw_input or client is None),
            use_container_width=True,
        )

    if client is None and raw_input:
        st.warning("请先在侧边栏配置 API Key")

    if extract_btn and client:
        with st.status("处理中...", expanded=True) as status:
            input_signature = build_input_signature(raw_input)
            cached_key = f"{input_signature}::{config.extraction_model}::{config.analysis_model}"

            if cached_key in st.session_state.job_results_cache:
                cached = st.session_state.job_results_cache[cached_key]
                _render_results(cached["jobs"], cached["analysis"], config)
                status.update(label="完成", state="complete")
                return

            st.write("正在提取职位信息...")
            try:
                normalized_input = prepare_job_input(raw_input)
                result = client.extract_json(
                    system_prompt=EXTRACTION_SYSTEM_PROMPT,
                    user_message=build_extraction_user_prompt(normalized_input),
                    model=config.extraction_model,
                )
                jobs = normalize_extracted_jobs(result)
            except Exception as e:
                st.error(f"提取失败：{e}")
                return

            if not jobs:
                st.warning("没有识别到岗位信息。可以试试用 --- 分隔不同岗位，或贴网页正文。")
                return

            st.write(f"识别到 {len(jobs)} 个岗位。")

            st.write("正在生成分析...")
            try:
                analysis_text = client.generate(
                    system_prompt=build_analysis_system_prompt(config),
                    user_message=build_analysis_user_prompt(jobs),
                    model=config.analysis_model,
                )
            except Exception as e:
                st.error(f"分析失败：{e}")
                analysis_text = None

            st.session_state.job_results_cache[cached_key] = {
                "jobs": jobs,
                "analysis": analysis_text,
            }
            status.update(label="完成", state="complete")

        _render_results(jobs, analysis_text, config)
    elif "cached_jobs" in st.session_state and "cached_analysis" in st.session_state:
        _render_results(
            st.session_state.cached_jobs,
            st.session_state.cached_analysis,
            config,
        )


def _render_results(jobs: list[dict], analysis_text: str | None, config: StyleConfig):
    st.session_state.cached_jobs = jobs
    st.session_state.cached_analysis = analysis_text

    st.markdown("### 投递汇总表")
    table_md = build_job_table(
        jobs,
        table_style=config.table_style,
        date_format=config.date_format,
    )
    st.markdown(table_md)
    st.code(table_md, language="markdown")

    if analysis_text:
        st.markdown("### 分析结果")
        sections = split_sections(analysis_text)
        for i, section in enumerate(sections):
            section = section.strip()
            if section:
                with st.expander(f"岗位 {i + 1}", expanded=(i == 0)):
                    st.markdown(section)

        with st.expander("完整分析文本"):
            st.code(analysis_text, language="markdown")
