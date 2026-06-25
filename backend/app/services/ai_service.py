"""AI analysis service using DeepSeek API for daily reports and sentiment."""

import json
import logging
from datetime import datetime
from typing import Optional

import httpx

from app.config import settings

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """你是一位专业的美股投资分析师，拥有20年华尔街经验。你的任务是分析用户持仓的股票，给出专业、客观、有见地的分析报告。

分析框架：
1. 市场概况：简要描述今日美股整体走势（三大指数）
2. 持仓分析：逐股分析 NVDA、SPCX、MU，包含：
   - 当前价格和日内涨跌幅
   - 近期重要新闻/事件
   - 技术面简评（趋势、关键支撑/阻力位）
3. 风险提示：需要注意的潜在风险
4. 综合建议：用一句话总结今日操作建议

报告格式：使用 Markdown，专业但不晦涩，适合个人投资者阅读。
注意：使用中文撰写，数据要准确，建议要谨慎，必须强调"不构成投资建议"。
"""

REPORT_PROMPT_TEMPLATE = """请为以下美股持仓生成 {report_type} 分析报告。

当前时间：{current_time} (北京时间)

=== 持仓概览 ===
{portfolio_summary}

=== 实时行情数据 ===
{quotes_data}

=== 相关新闻 ===
{news_data}

请按照你的分析框架，输出一份完整的 Markdown 格式分析报告。报告末尾必须加上 > ⚠️ 免责声明：本报告由AI生成，仅供参考，不构成任何投资建议。投资有风险，入市需谨慎。"""

SENTIMENT_PROMPT = """请分析以下新闻标题的情绪倾向，用JSON格式回复：
{{"sentiment": "positive|negative|neutral", "score": 0.0}}

评分规则：
- 1.0: 非常正面（重大利好，如超预期财报、大额回购）
- 0.5: 适度正面（行业利好、新产品发布）
- 0.0: 中性或混合
- -0.5: 适度负面（行业逆风、竞争加剧）
- -1.0: 非常负面（重大利空，如法律风险、业绩暴雷）

新闻标题：{title}"""


async def generate_daily_report(
    portfolio_summary: str,
    quotes_data: str,
    news_data: str,
    report_type: str = "daily",
) -> str:
    """Generate an AI-powered daily analysis report."""
    if not settings.deepseek_api_key:
        logger.warning("DeepSeek API key not configured, returning placeholder")
        return _build_fallback_report(portfolio_summary, quotes_data, news_data, report_type)

    prompt = REPORT_PROMPT_TEMPLATE.format(
        report_type={"daily": "每日", "weekly": "每周", "on_demand": "即时"}.get(report_type, "每日"),
        current_time=datetime.utcnow().strftime("%Y-%m-%d %H:%M UTC"),
        portfolio_summary=portfolio_summary,
        quotes_data=quotes_data,
        news_data=news_data,
    )

    url = f"{settings.deepseek_base_url}/chat/completions"
    headers = {
        "Authorization": f"Bearer {settings.deepseek_api_key}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": "deepseek-chat",
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": prompt},
        ],
        "temperature": 0.7,
        "max_tokens": 4096,
    }

    try:
        async with httpx.AsyncClient(timeout=60) as client:
            resp = await client.post(url, json=payload, headers=headers)
            resp.raise_for_status()
            data = resp.json()
            content = data["choices"][0]["message"]["content"]
            logger.info(f"AI report generated ({len(content)} chars)")
            return content
    except Exception as e:
        logger.error(f"DeepSeek API call failed: {e}")
        return _build_fallback_report(portfolio_summary, quotes_data, news_data, report_type)


async def analyze_sentiment(title: str) -> tuple[str, float]:
    """Analyze sentiment of a news title. Returns (label, score)."""
    if not settings.deepseek_api_key or not title:
        return ("neutral", 0.0)

    prompt = SENTIMENT_PROMPT.format(title=title[:500])

    url = f"{settings.deepseek_base_url}/chat/completions"
    headers = {
        "Authorization": f"Bearer {settings.deepseek_api_key}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": "deepseek-chat",
        "messages": [
            {"role": "user", "content": prompt},
        ],
        "temperature": 0.1,
        "max_tokens": 128,
    }

    try:
        async with httpx.AsyncClient(timeout=15) as client:
            resp = await client.post(url, json=payload, headers=headers)
            resp.raise_for_status()
            data = resp.json()
            text = data["choices"][0]["message"]["content"].strip()

            # Parse JSON from response
            text = text.replace("```json", "").replace("```", "").strip()
            result = json.loads(text)
            sentiment = result.get("sentiment", "neutral")
            score = float(result.get("score", 0))
            return (sentiment, max(-1.0, min(1.0, score)))
    except Exception as e:
        logger.warning(f"Sentiment analysis failed for: {title[:50]}... | {e}")
        return ("neutral", 0.0)


def _build_fallback_report(
    portfolio_summary: str,
    quotes_data: str,
    news_data: str,
    report_type: str,
) -> str:
    """Fallback report when AI API is unavailable."""
    type_name = {"daily": "每日", "weekly": "每周", "on_demand": "即时"}.get(report_type, "每日")
    return f"""# 📊 StockGuardian {type_name}分析报告

> 生成时间：{datetime.utcnow().strftime('%Y-%m-%d %H:%M')} UTC

## ⚠️ 注意
AI分析服务暂时不可用，以下是原始数据摘要。

## 持仓概览
{portfolio_summary}

## 实时行情
{quotes_data}

## 相关新闻
{news_data}

---
> ⚠️ 免责声明：本报告由AI生成，仅供参考，不构成任何投资建议。投资有风险，入市需谨慎。"""
