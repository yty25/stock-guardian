"""Shared utilities for report generation — used by API and Celery workers."""

from app.models import Portfolio, NewsItem


def build_portfolio_summary(positions: list[Portfolio]) -> str:
    """Build a human-readable portfolio summary string from positions."""
    lines = []
    for pos in positions:
        lines.append(
            f"- **{pos.symbol}**: {pos.quantity} 股, "
            f"成本 ${float(pos.avg_cost):,.2f}, "
            f"总投入 ${float(pos.quantity) * float(pos.avg_cost):,.2f}"
        )
    return "\n".join(lines)


def build_quotes_summary(quotes: list[dict]) -> str:
    """Build a human-readable quotes summary string from batch quote results."""
    lines = []
    for q in quotes:
        price = q.get("price") or "N/A"
        chg = q.get("change_pct")
        chg_str = f"{chg:+.2f}%" if chg is not None else "N/A"
        lines.append(f"- **{q['symbol']}**: ${price} ({chg_str})")
    return "\n".join(lines)


def build_news_summary(news_items: list[NewsItem], limit: int = 10) -> str:
    """Build a human-readable news summary string from NewsItem DB rows."""
    lines = []
    for n in news_items[:limit]:
        tag = f"[{n.symbol}] " if n.symbol else ""
        lines.append(f"- {tag}{n.title}")
    return "\n".join(lines) if lines else "暂无最新新闻"


def detect_sentiment(report_content: str) -> str:
    """Detect market sentiment from report content."""
    content_lower = report_content.lower()
    if any(w in content_lower for w in ["看涨", "bullish", "利好", "买入", "超预期"]):
        return "bullish"
    if any(w in content_lower for w in ["看跌", "bearish", "利空", "卖出", "谨慎"]):
        return "bearish"
    return "neutral"
