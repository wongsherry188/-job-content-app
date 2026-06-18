"""职位整理流程的轻量业务层。"""

from __future__ import annotations

import hashlib
from typing import Any

from utils.formatting import clean_text, normalize_source_text


def build_input_signature(text: str) -> str:
    return hashlib.sha1((text or "").encode("utf-8")).hexdigest()


def prepare_job_input(raw_text: str) -> str:
    """清洗并展开输入内容。"""
    return normalize_source_text(clean_text(raw_text))


def normalize_extracted_jobs(payload: dict[str, Any]) -> list[dict[str, str]]:
    """把模型输出整理成稳定的 jobs 列表。"""
    jobs = payload.get("jobs") or []
    normalized: list[dict[str, str]] = []
    seen: set[tuple[str, str, str, str]] = set()

    if not isinstance(jobs, list):
        return []

    for item in jobs:
        if not isinstance(item, dict):
            continue

        company = str(item.get("company_name") or "").strip()
        position = str(item.get("position_title") or "").strip()
        deadline = str(item.get("deadline") or "").strip()
        location = str(item.get("location") or "").strip()

        if not company or not position:
            continue

        key = (company, position, deadline, location)
        if key in seen:
            continue
        seen.add(key)

        normalized.append(
            {
                "company_name": company,
                "position_title": position,
                "deadline": deadline or None,
                "location": location or None,
            }
        )

    return normalized
