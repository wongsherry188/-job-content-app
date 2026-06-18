"""业务二：文章洗稿 Prompt 模板。"""

from config.style_config import StyleConfig


PLATFORM_STYLE_DESC = {
    "小红书": "短段落、强节奏、适合分享经验",
    "公众号": "更完整的叙述，适合深度阅读",
    "知乎": "更理性，强调分析和逻辑",
    "微博": "更碎片化、强标题感",
}


REWRITE_SYSTEM_PROMPT_TEMPLATE = """你是一位专业内容编辑，为中文求职博主创作原创文章。

人设：
{persona_description}

要求：
- 语气：{tone_chinese}
- 目标受众：{target_audience}
- 平台风格：{platform_desc}
- 目标字数：约 {article_length} 字
- Emoji：{emoji_rule}

规则：
1. 必须重组表达，不要照搬原文。
2. 结构清晰：开头、主体、结尾。
3. 必须原创，融合多篇内容观点。
4. 严格适配平台。
5. 直接输出 Markdown 正文。
"""


def _tone_to_chinese(tone: str) -> str:
    mapping = {
        "formal": "正式专业",
        "semi-formal": "半正式，专业但不生硬",
        "casual": "口语化，像朋友聊天",
        "lively": "活泼生动",
    }
    return mapping.get(tone, "半正式，专业但不生硬")


def build_rewrite_system_prompt(config: StyleConfig) -> str:
    platform_desc = PLATFORM_STYLE_DESC.get(config.platform_style, PLATFORM_STYLE_DESC["小红书"])
    return REWRITE_SYSTEM_PROMPT_TEMPLATE.format(
        persona_description=config.persona_description,
        tone_chinese=_tone_to_chinese(config.tone),
        target_audience=config.target_audience,
        platform_desc=platform_desc,
        article_length=config.default_article_length,
        emoji_rule="适当使用" if config.use_emoji else "不使用",
    )


def build_rewrite_user_prompt(reference_text: str, adjustment: str | None = None) -> str:
    parts = []

    if reference_text:
        parts.append(f"参考内容：\n{reference_text}")

    if adjustment:
        parts.append(f"本次调整要求：\n{adjustment}")

    parts.append("请基于以上材料创作一篇原创文章，直接输出正文。")
    return "\n\n".join(parts)


def build_iteration_user_prompt(adjustment: str, previous_output: str) -> str:
    return f"""调整要求：
{adjustment}

上一版内容：
{previous_output}

请只根据调整要求修改文章，输出完整新版本。"""
