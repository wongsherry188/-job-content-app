"""风格配置数据模型。

三级配置体系：
  Tier 1: 本文件中的默认值（schema 定义）
  Tier 2: Streamlit Secrets 覆盖（共享配置）
  Tier 3: session_state 临时覆盖（会话内实验）
"""

from dataclasses import dataclass, field, fields, asdict
from typing import Literal, Optional
import streamlit as st


# ── Secrets 安全访问 ──────────────────────────────────────

def safe_get_secret(key: str, default: str = ""):
    """安全读取 Streamlit Secrets，无 secrets 文件时返回默认值。

    避免 StreamlitSecretNotFoundError 导致本地开发时应用无法启动。
    """
    try:
        return st.secrets.get(key, default)
    except Exception:
        return default


def safe_get_secrets_section(section: str) -> dict:
    """安全读取整个 secrets section，无文件时返回空 dict。"""
    try:
        val = st.secrets.get(section, {})
        return dict(val) if val else {}
    except Exception:
        return {}
import copy


# ── 类型别名 ─────────────────────────────────────────────

Tone = Literal["formal", "semi-formal", "casual", "lively"]
Audience = Literal["在校生", "应届生", "社招", "转行"]
Platform = Literal["小红书", "公众号", "知乎", "微博"]
TableStyle = Literal["简洁", "带emoji", "带标签"]
DateFormat = Literal["YYYY-MM-DD", "MM月DD日", "M月D日"]


# ── 默认值常量 ───────────────────────────────────────────

DEFAULT_PERSONA = (
    "985本硕，大厂3年产品经理经验，专注互联网/科技行业求职，"
    "擅长用亲身经历分享求职技巧，语气真诚、有温度、接地气"
)


@dataclass
class StyleConfig:
    """求职博主内容风格配置。"""

    # ── 语气与人设 ──
    tone: Tone = "semi-formal"
    persona_description: str = DEFAULT_PERSONA
    target_audience: Audience = "应届生"
    platform_style: Platform = "小红书"

    # ── 内容控制 ──
    default_article_length: int = 1200          # 默认文章字数
    max_analysis_words: int = 100               # 每条岗位分析字数上限
    use_emoji: bool = True

    # ── 格式偏好 ──
    date_format: DateFormat = "YYYY-MM-DD"
    table_style: TableStyle = "带emoji"

    # ── 模型配置 ──
    extraction_model: str = "deepseek-chat"
    analysis_model: str = "deepseek-chat"
    rewrite_model: str = "deepseek-chat"

    def to_dict(self) -> dict:
        """导出为字典，去除值为 None 的字段。"""
        d = asdict(self)
        return {k: v for k, v in d.items() if v is not None}

    def to_toml(self) -> str:
        """导出为 TOML [style] section 文本，可直接贴入 Cloud Secrets。"""
        lines = ["[style]"]
        for k, v in self.to_dict().items():
            if isinstance(v, bool):
                lines.append(f"{k} = {str(v).lower()}")
            elif isinstance(v, int):
                lines.append(f"{k} = {v}")
            else:
                # 字符串：用双引号包裹
                escaped = str(v).replace('"', '\\"')
                lines.append(f'{k} = "{escaped}"')
        return "\n".join(lines)

    @classmethod
    def from_secrets(cls, secrets_dict: Optional[dict] = None) -> "StyleConfig":
        """从 Streamlit Secrets 中合并配置。

        只接受 dataclass 中已定义的字段名，过滤掉未知 key，
        防止 typo 污染配置。
        """
        if not secrets_dict:
            return cls()

        valid_keys = {f.name for f in fields(cls)}
        overrides = {k: v for k, v in secrets_dict.items() if k in valid_keys}
        return cls(**overrides)

    def with_overrides(self, overrides: Optional[dict] = None) -> "StyleConfig":
        """返回一个新的 StyleConfig，应用 session-level 覆盖。

        不会修改原实例。
        """
        if not overrides:
            return self

        config_dict = asdict(self)
        # 只接受合法字段
        valid_keys = {f.name for f in fields(self)}
        filtered = {k: v for k, v in overrides.items() if k in valid_keys}
        config_dict.update(filtered)
        return StyleConfig(**config_dict)
