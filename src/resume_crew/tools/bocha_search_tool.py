# -*- coding: utf-8 -*-
"""博查(Bocha)网页搜索工具 —— 让 Agent 能联网获取真实信息,减少幻觉"""
import os
from typing import Type

import requests
from crewai.tools import BaseTool
from pydantic import BaseModel, Field


class BochaSearchInput(BaseModel):
    """博查网页搜索的输入参数。"""
    query: str = Field(..., description="要搜索的关键词或问题(建议中文)")


def _extract_pages(data: dict) -> list:
    """兼容多种返回结构,提取搜索结果的网页列表。"""
    d = data.get("data", {}) if isinstance(data, dict) else {}
    for key in ("webPages", "results"):
        val = d.get(key)
        if isinstance(val, dict) and isinstance(val.get("value"), list):
            return val["value"]
        if isinstance(val, list):
            return val
    for key in ("webPages", "results"):
        val = data.get(key)
        if isinstance(val, dict) and isinstance(val.get("value"), list):
            return val["value"]
        if isinstance(val, list):
            return val
    return []


class BochaSearchTool(BaseTool):
    name: str = "博查网页搜索"
    description: str = (
        "联网搜索工具,用于获取互联网上的真实、最新信息,例如公司介绍、新闻动态、行业资讯等。"
        "当需要了解某家公司、查证事实、或获取实时信息时使用。输入一个中文搜索关键词。"
    )
    args_schema: Type[BaseModel] = BochaSearchInput

    def _run(self, query: str) -> str:
        api_key = os.getenv("BOCHA_API_KEY")
        if not api_key:
            return "错误:未配置 BOCHA_API_KEY,无法联网搜索。请在 .env 中设置。"

        url = "https://api.bochaai.com/v1/web-search"
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        }
        payload = {
            "query": query,
            "freshness": "noLimit",
            "summary": True,
            "count": 10,
        }
        try:
            resp = requests.post(url, headers=headers, json=payload, timeout=30)
            data = resp.json()
        except Exception as e:
            return f"搜索失败:{e}"

        if data.get("code") != 200:
            return f"搜索失败:code={data.get('code')} msg={data.get('msg') or data.get('message')}"

        pages = _extract_pages(data)
        if not pages:
            return "搜索无结果。"

        lines = []
        for i, page in enumerate(pages[:10], 1):
            title = page.get("name") or page.get("title") or "(无标题)"
            url_ = page.get("url") or ""
            snippet = page.get("snippet") or page.get("summary") or ""
            lines.append(f"[{i}] {title}\n    URL: {url_}\n    摘要: {snippet}")
        return "\n\n".join(lines)
