"""业务一：投递信息整理的 Prompt 模板。"""

from config.style_config import StyleConfig


EXTRACTION_SYSTEM_PROMPT = """你是一个精确的职位信息提取器。
只做一件事：从输入文本中提取所有独立招聘岗位，输出严格 JSON。

规则：
1. 每个岗位必须包含 company_name, position_title, deadline, location。
2. deadline 统一 YYYY-MM-DD；没有则为 null。
3. company_name 和 position_title 尽量保留原文。
4. 如果输入里有网页正文，优先依据正文，不要凭空猜。
5. 没有岗位就返回 {"jobs": []}。

输出格式：
{"jobs":[{"company_name":"...","position_title":"...","deadline":"2026-07-15","location":"北京"}]}
"""


def build_extraction_user_prompt(raw_text: str) -> str:
    return f"请从以下内容中提取所有招聘岗位信息：\n\n{raw_text}"


ANALYSIS_SYSTEM_PROMPT_TEMPLATE = """你是一位资深求职顾问，请分析下面岗位机会。

人设：
{persona_description}

写作要求：
- 语气：{tone_chinese}
- 目标受众：{target_audience}
- 平台：{platform_style}
- 不使用 emoji
- 不要输出空话
- 每个岗位都必须给出具体结论
- 每个岗位控制在 {max_words} 字以内
- 只输出下面模板，不要前言：
### 公司 - 岗位
适合度：
含金量：
投递策略：
"""


def _tone_to_chinese(tone: str) -> str:
    mapping = {
        "formal": "正式专业",
        "semi-formal": "半正式，专业但不生硬",
        "casual": "口语化，像朋友聊天",
        "lively": "活泼生动",
    }
    return mapping.get(tone, "半正式，专业但不生硬")


def build_analysis_system_prompt(config: StyleConfig) -> str:
    return ANALYSIS_SYSTEM_PROMPT_TEMPLATE.format(
        persona_description=config.persona_description,
        tone_chinese=_tone_to_chinese(config.tone),
        target_audience=config.target_audience,
        platform_style=config.platform_style,
        max_words=config.max_analysis_words,
    )


def build_analysis_user_prompt(jobs: list[dict]) -> str:
    lines = ["请分析以下岗位："]
    for i, job in enumerate(jobs, 1):
        ddl = job.get("deadline") or "未注明"
        loc = job.get("location") or "未注明"
        lines.append(
            f"{i}. {job.get('company_name', '')} - {job.get('position_title', '')}"
            f" | DDL: {ddl} | 地点: {loc}"
        )
    return "\n".join(lines)
