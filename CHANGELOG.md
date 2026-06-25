# Changelog

## [v1.0.0] — 2026-06-25 — Initial Release 🚀

### 🚀 Features

#### 核心功能
- **持仓管理**: 股票持仓 CRUD，实时盈亏计算（feat: portfolio management API + UI）
- **实时行情**: yfinance + Finnhub 双数据源，15分钟延迟（feat: stock quote and history API）
- **K线图表**: TradingView风格 Candlestick Chart，多时间周期切换（feat: candlestick chart component）
- **新闻聚合**: Finnhub + Google News RSS 多源新闻，AI 情绪分析（feat: news aggregation with sentiment）
- **AI 分析**: DeepSeek 驱动的每日投资简报，综合持仓+新闻+情绪（feat: AI daily report generation）
- **飞书推送**: 盘前/收盘/告警多渠道消息推送（feat: feishu bot integration）
- **告警系统**: 价格阈值/波动率/新闻告警规则（feat: alert rules with webhook）
- **仓位分析**: 仓位分布可视化，集中度风险提示（feat: portfolio allocation analysis）

#### 技术栈
- **后端**: FastAPI + SQLAlchemy 2.0 + Celery + Redis + PostgreSQL
- **前端**: React 18 + TypeScript + Vite + TailwindCSS + Recharts
- **设计**: UI/UX Pro Max 引擎 + 21st.dev 风格组件
- **数据源**: yfinance, Finnhub, Google News RSS
- **AI**: DeepSeek API
- **测试**: Pytest (113 tests) + Vitest (76 tests)

#### 设计系统
- OLED 深色主题（#020617）
- IBM Plex Sans 金融专用字体
- 顶部导航 + Glassmorphism 毛玻璃效果
- 环境光晕 + 卡片发光边框
- 蜡烛图 Sparkline 迷你走势

### 🛠 关键决策
- 美股数据源：yfinance（股价）+ Finnhub（新闻），15分钟延迟，零成本
- AI 引擎：DeepSeek（低频调用，成本可控）
- 推送渠道：飞书机器人（已有凭据，零额外成本）
- 部署方式：Docker Compose 一键启动

### 📊 项目规模
- 后端: 25 个 Python 文件（API × 5 + Services × 5 + Workers × 3 + Models + Schemas）
- 前端: 23 个 TypeScript/TSX 文件（Pages × 5 + Components × 9 + Hooks + Services）
- 测试: 22 个测试文件，189 个测试用例，100% 通过率
- 数据表: 5 张（portfolios, stock_prices, news_items, alerts, analysis_reports）

### ⚡ Performance Optimizations (v1.0.0)
- perf: 修复 4 处 N+1 查询（持仓/告警/新闻批量获取）
- perf: 批量新闻 URL 查重（N次查询 → 1次 IN 查询）
- perf: get_batch_quotes 并行化（串行 → asyncio.gather）
- perf: 添加 3 个数据库索引（Alert, Report, NewsItem）

### 🔧 Code Quality (v1.0.0)
- refactor: 提取 report_utils 消除 reports.py / daily_reporter.py 37 行重复代码
- refactor: 提取 _broadcast_to_clients 通用函数消除 main.py 重复
- fix: 修复 2 处空异常吞没（news_service.py）
- feat: alerts API 添加分页支持
- chore: WebSocket URL 环境变量化

---

> **StockGuardian v1.0.0** — 48个文件 · 189个测试 · 零严重安全问题 · 就绪发布
