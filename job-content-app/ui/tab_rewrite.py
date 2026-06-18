"""文章洗稿 Tab。"""

import streamlit as st

from config.style_config import StyleConfig
from prompts.article_rewriting import (
    build_iteration_user_prompt,
    build_rewrite_system_prompt,
    build_rewrite_user_prompt,
)
from services.llm_client import LLMClient
from services.job_pipeline import build_input_signature
from utils.formatting import clean_text, find_urls, fetch_url_text


def render_tab_rewrite(config: StyleConfig, client: LLMClient | None):
    st.subheader("文章洗稿")
    st.caption("粘贴参考内容后生成原创文章。")

    if "rewrite_history" not in st.session_state:
        st.session_state.rewrite_history = []
    if "current_article" not in st.session_state:
        st.session_state.current_article = ""
    if "current_reference" not in st.session_state:
        st.session_state.current_reference = ""
    if "rewrite_cache" not in st.session_state:
        st.session_state.rewrite_cache = {}

    reference_text = st.text_area(
        "参考内容",
        placeholder=(
            "参考内容或 URL。\n"
            "多篇文章用 --- 分隔。\n"
            "支持直接粘贴网页正文。"
        ),
        height=200,
        key="rewrite_input",
        value=st.session_state.current_reference,
    )

    col1, col2 = st.columns(2)
    with col1:
        generate_btn = st.button(
            "生成文章",
            type="primary",
            disabled=(client is None),
            use_container_width=True,
        )

    with col2:
        if st.session_state.current_article:
            if st.button("复制结果", use_container_width=True):
                st.info("请使用下方代码块右上角的复制按钮。")

    if client is None:
        st.warning("请先在侧边栏配置 API Key")

    if generate_btn and client and reference_text:
        st.session_state.current_reference = reference_text
        prepared_reference = _prepare_reference(reference_text)
        cache_key = f"{build_input_signature(prepared_reference)}::{config.rewrite_model}"

        if cache_key in st.session_state.rewrite_cache:
            article = st.session_state.rewrite_cache[cache_key]
            st.session_state.current_article = article
            st.session_state.rewrite_history = [
                {
                    "version": 1,
                    "reference": reference_text[:200] + "..." if len(reference_text) > 200 else reference_text,
                    "adjustment": None,
                    "article": article,
                }
            ]
            st.rerun()

        with st.spinner("正在生成文章..."):
            try:
                article = client.generate(
                    system_prompt=build_rewrite_system_prompt(config),
                    user_message=build_rewrite_user_prompt(prepared_reference),
                    model=config.rewrite_model,
                )
            except Exception as e:
                st.error(f"生成失败：{e}")
                return

        st.session_state.current_article = article
        st.session_state.rewrite_cache[cache_key] = article
        st.session_state.rewrite_history = [
            {
                "version": 1,
                "reference": reference_text[:200] + "..." if len(reference_text) > 200 else reference_text,
                "adjustment": None,
                "article": article,
            }
        ]
        st.rerun()

    if st.session_state.current_article:
        st.markdown("### 生成结果")
        st.markdown(st.session_state.current_article)
        st.divider()

        st.markdown("### 继续调整")
        adjustment = st.text_input(
            "调整要求",
            placeholder="例如：更口语化 / 缩短到 800 字 / 加入数据 / 更适合小红书",
            key="rewrite_adjustment",
        )

        col_a, col_b = st.columns([1, 3])
        with col_a:
            iterate_btn = st.button(
                "按指令调整",
                disabled=(not adjustment or client is None),
                use_container_width=True,
            )

        if iterate_btn and client and adjustment:
            with st.spinner("正在生成新版本..."):
                try:
                    new_article = client.generate_with_history(
                        system_prompt=build_rewrite_system_prompt(config),
                        messages=[
                            {
                                "role": "user",
                                "content": build_iteration_user_prompt(
                                    adjustment,
                                    st.session_state.current_article,
                                ),
                            }
                        ],
                        model=config.rewrite_model,
                    )
                except Exception as e:
                    st.error(f"调整失败：{e}")
                    return

            st.session_state.current_article = new_article
            st.session_state.rewrite_history.append(
                {
                    "version": len(st.session_state.rewrite_history) + 1,
                    "reference": None,
                    "adjustment": adjustment,
                    "article": new_article,
                }
            )
            st.rerun()

        if len(st.session_state.rewrite_history) > 1:
            st.markdown("### 版本历史")
            for entry in reversed(st.session_state.rewrite_history):
                with st.expander(
                    f"版本 {entry['version']}"
                    + (f" - {entry['adjustment']}" if entry['adjustment'] else " - 初始生成"),
                    expanded=False,
                ):
                    st.markdown(entry["article"])


def _prepare_reference(reference_text: str) -> str:
    sections = [section.strip() for section in reference_text.split("---") if section.strip()]
    prepared: list[str] = []

    for section in sections:
        urls = find_urls(section)
        if len(urls) == 1 and section.strip() == urls[0]:
            fetched = fetch_url_text(urls[0])
            if fetched:
                prepared.append(f"【URL】{urls[0]}\n{fetched}")
            else:
                prepared.append(section)
            continue

        prepared.append(clean_text(section))

    return "\n\n---\n\n".join(prepared)
