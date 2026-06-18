"""工具函数：Markdown 表格构建、文本清理、URL 抓取。"""

from __future__ import annotations

import re
from html.parser import HTMLParser
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from config.style_config import DateFormat, TableStyle


URL_PATTERN = re.compile(r"https?://[^\s<>()\]]+")


class _TextCollector(HTMLParser):
    def __init__(self):
        super().__init__()
        self._chunks: list[str] = []
        self._skip_depth = 0

    def handle_starttag(self, tag, attrs):
        if tag in {"script", "style", "noscript"}:
            self._skip_depth += 1

    def handle_endtag(self, tag):
        if tag in {"script", "style", "noscript"} and self._skip_depth > 0:
            self._skip_depth -= 1

    def handle_data(self, data):
        if self._skip_depth == 0:
            text = data.strip()
            if text:
                self._chunks.append(text)

    def text(self) -> str:
        return "\n".join(self._chunks)


def find_urls(text: str) -> list[str]:
    """提取文本中的 URL。"""
    return URL_PATTERN.findall(text or "")


def fetch_url_text(url: str, timeout: int = 10, max_chars: int = 12000) -> str:
    """轻量抓取网页正文；失败时返回空字符串。"""
    try:
        request = Request(
            url,
            headers={
                "User-Agent": (
                    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                    "AppleWebKit/537.36 (KHTML, like Gecko) "
                    "Chrome/124.0 Safari/537.36"
                )
            },
        )
        with urlopen(request, timeout=timeout) as response:
            content_type = response.headers.get_content_type()
            charset = response.headers.get_content_charset() or "utf-8"
            raw = response.read(max_chars * 2)
            if content_type.startswith("text/") or content_type in {
                "application/xhtml+xml",
                "application/xml",
            }:
                html = raw.decode(charset, errors="ignore")
                parser = _TextCollector()
                parser.feed(html)
                text = re.sub(r"\n{3,}", "\n\n", parser.text()).strip()
                return text[:max_chars]
            return raw.decode(charset, errors="ignore")[:max_chars]
    except (HTTPError, URLError, TimeoutError, ValueError, UnicodeDecodeError):
        return ""


def build_job_table(
    jobs: list[dict],
    table_style: TableStyle = "带emoji",
    date_format: DateFormat = "YYYY-MM-DD",
) -> str:
    """根据职位数据构建 Markdown 表格。"""
    if not jobs:
        return "（未识别到职位信息）"

    if table_style == "带emoji":
        headers = ["📚 公司", "📌 岗位", "⏰ DDL", "📍 地点"]
    else:
        headers = ["公司", "岗位", "DDL", "地点"]

    sep = "|" + "|".join(["------"] * len(headers)) + "|"
    header_row = "|" + "|".join(headers) + "|"

    rows = []
    for job in jobs:
        company = job.get("company_name", "")
        position = job.get("position_title", "")
        ddl = _format_deadline(job.get("deadline"), date_format)
        location = job.get("location") or "—"

        if table_style == "带标签":
            position = f"`{position}`"

        rows.append(f"| {company} | {position} | {ddl} | {location} |")

    return "\n".join([header_row, sep] + rows)


def _format_deadline(deadline: str | None, fmt: DateFormat) -> str:
    """格式化日期显示。"""
    if not deadline:
        return "未注明"

    if fmt == "MM月DD日":
        try:
            parts = deadline.split("-")
            if len(parts) == 3:
                return f"{int(parts[1])}月{int(parts[2])}日"
        except (ValueError, IndexError):
            pass

    if fmt == "M月D日":
        try:
            parts = deadline.split("-")
            if len(parts) == 3:
                return f"{int(parts[1])}月{int(parts[2])}日"
        except (ValueError, IndexError):
            pass

    return deadline


def split_sections(text: str) -> list[str]:
    """按 '---' 分隔多段输入文本。"""
    parts = [p.strip() for p in text.split("---") if p.strip()]
    return parts if parts else [text.strip()]


def clean_text(text: str) -> str:
    """清理输入文本：去掉多余空行和首尾空白。"""
    lines = [line.rstrip() for line in text.strip().split("\n")]
    cleaned = []
    prev_empty = False
    for line in lines:
        if line == "":
            if not prev_empty:
                cleaned.append(line)
            prev_empty = True
        else:
            cleaned.append(line)
            prev_empty = False
    return "\n".join(cleaned)


def normalize_source_text(text: str) -> str:
    """将输入中的 URL 段落展开为可读正文。"""
    sections = split_sections(text)
    normalized: list[str] = []

    for section in sections:
        urls = find_urls(section)
        if len(urls) == 1 and section.strip() == urls[0]:
            fetched = fetch_url_text(urls[0])
            if fetched:
                normalized.append(f"【URL】{urls[0]}\n{fetched}")
            else:
                normalized.append(section)
            continue

        normalized.append(clean_text(section))

    return "\n\n---\n\n".join([s for s in normalized if s.strip()])
