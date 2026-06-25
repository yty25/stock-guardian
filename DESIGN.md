# StockGuardian（股市守护者）— 设计方案

> Phase 1: 需求分析 & 方案设计  
> Date: 2026-06-25  
> 持仓：3×SPCX · 3×NVDA · 1×MU

---

## 一、需求拆解

### v1.0 功能清单

| 模块 | 功能点 | 优先级 | 描述 |
|------|--------|--------|------|
| **持仓管理** | 持仓CRUD | P0 | 录入/编辑/删除持仓股票 |
| | 盈亏实时计算 | P0 | 浮盈/浮亏/收益率 |
| | 持仓集中度分析 | P1 | 行业/板块分布风险提示 |
| **行情监控** | 实时/准实时股价 | P0 | yfinance，15分钟延迟 |
| | K线图可视化 | P0 | 日/周/月K线，含MA/MACD/RSI |
| | 技术指标面板 | P1 | 布林带、成交量异常 |
| | 异常波动告警 | P1 | 涨跌幅阈值、成交量突增 |
| **新闻情报** | 新闻聚合 | P0 | Finnhub + Google News RSS |
| | 情绪分析 | P1 | AI对每条新闻打情绪分 |
| | 供应链/关联新闻 | P2 | 台积电→NVDA/MU 联动 |
| | SEC文件监控 | P2 | 13F/13D大机构动向 |
| **AI分析** | 每日投资简报 | P0 | DeepSeek生成，飞书推送 |
| | 情景模拟 | P2 | "如果加息→持仓影响" |
| | 投资建议生成 | P1 | 综合情绪+技术面+基本面 |
| **多渠道推送** | 飞书机器人 | P0 | 日报 + 实时告警 |
| | Web Dashboard | P0 | React可视化看板 |
| | 邮件周报 | P2 | 每周汇总 |

### 不做的事（v1边界）

- ❌ 自动交易/下单（只分析不给操作）
- ❌ Level 2实时数据（贵，延迟15分钟够用）
- ❌ 移动App（Web响应式覆盖手机）
- ❌ 回测系统（v2再说）
- ❌ 社交媒体深度监控（v2上Reddit/X）

---

## 二、技术方案

### 2.1 技术栈

| 层 | 技术 | 原因 |
|----|------|------|
| 后端框架 | FastAPI (Python 3.11+) | 异步、性能好、文档自动生成 |
| 前端框架 | React 18 + TypeScript + Vite | 类型安全、生态丰富 |
| UI库 | TailwindCSS + Recharts | 快速开发 + 专业图表 |
| 数据库 | PostgreSQL 15 | 可靠、支持JSON、时序数据 |
| 缓存 | Redis 7 | 实时价格缓存、Celery Broker |
| 任务队列 | Celery + Beat | 定时任务（开收盘监控） |
| 数据源 | yfinance + Finnhub | 免费、稳定、覆盖美股 |
| AI | DeepSeek API | 已在用，成本低 |
| 推送 | 飞书 Webhook | TOOLS.md已有凭据 |
| 部署 | Docker Compose | 一键启动 |

### 2.2 系统架构

```
┌─────────────────────────────────────────────────────────┐
│                 Frontend (React + TS + Vite)             │
│  ┌──────────┬──────────┬──────────┬──────────┬────────┐ │
│  │Dashboard │Portfolio │  News    │  Alerts  │Report  │ │
│  └──────────┴──────────┴──────────┴──────────┴────────┘ │
│              REST API  +  WebSocket                      │
├─────────────────────────────────────────────────────────┤
│                 Backend (FastAPI)                         │
│  ┌──────────┬──────────┬──────────┬──────────┐          │
│  │Stock API │News API  │Analysis  │ Alert    │          │
│  │          │          │   API    │   API    │          │
│  └────┬─────┴────┬─────┴────┬─────┴────┬─────┘          │
│       │          │          │          │                │
│  ┌────┴──────────┴──────────┴──────────┴─────┐          │
│  │           Service Layer                    │          │
│  │  StockService │ NewsService │ AIService   │          │
│  └────┬──────────┴──────┬──────┴──────┬──────┘          │
│       │                 │             │                  │
│  ┌────┴─────────────────┴─────────────┴──────┐          │
│  │            Data Layer                      │          │
│  │  PostgreSQL ←→ SQLAlchemy ORM              │          │
│  │  Redis ←→ 缓存 / Celery Broker              │          │
│  │  yfinance / Finnhub ←→ 外部API客户端        │          │
│  └────────────────────────────────────────────┘          │
├─────────────────────────────────────────────────────────┤
│            Background Workers (Celery)                   │
│  ┌─────────────┬──────────────┬──────────────┐          │
│  │ Market      │ News         │ AI Daily     │          │
│  │ Monitor     │ Fetcher      │ Reporter     │          │
│  │ (每分钟)    │ (每15分钟)    │ (收盘后)     │          │
│  └─────────────┴──────────────┴──────────────┘          │
└─────────────────────────────────────────────────────────┘
```

### 2.3 项目结构

```
stock-guardian/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI 入口
│   │   ├── config.py            # 配置管理
│   │   ├── api/
│   │   │   ├── portfolio.py     # 持仓API
│   │   │   ├── stocks.py        # 股票行情API
│   │   │   ├── news.py          # 新闻API
│   │   │   ├── alerts.py        # 告警API
│   │   │   ├── reports.py       # 分析报告API
│   │   │   └── ws.py            # WebSocket
│   │   ├── models/
│   │   │   ├── portfolio.py     # 持仓模型
│   │   │   ├── stock.py         # 股价模型
│   │   │   ├── news.py          # 新闻模型
│   │   │   └── alert.py         # 告警模型
│   │   ├── services/
│   │   │   ├── stock_service.py # 股票数据服务
│   │   │   ├── news_service.py  # 新闻聚合服务
│   │   │   ├── ai_service.py    # AI分析服务
│   │   │   ├── alert_service.py # 告警服务
│   │   │   └── feishu_service.py# 飞书推送服务
│   │   ├── workers/
│   │   │   ├── celery_app.py    # Celery配置
│   │   │   ├── market_monitor.py# 行情监控任务
│   │   │   ├── news_fetcher.py  # 新闻抓取任务
│   │   │   └── daily_reporter.py# 日报生成任务
│   │   └── schemas/             # Pydantic schemas
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   ├── src/
│   │   ├── App.tsx
│   │   ├── pages/
│   │   │   ├── Dashboard.tsx    # 总览面板
│   │   │   ├── Portfolio.tsx    # 持仓管理
│   │   │   ├── NewsFeed.tsx     # 新闻情报
│   │   │   ├── StockDetail.tsx  # 个股详情
│   │   │   └── Reports.tsx      # 分析报告
│   │   ├── components/
│   │   │   ├── PriceCard.tsx
│   │   │   ├── KLineChart.tsx
│   │   │   ├── NewsTimeline.tsx
│   │   │   ├── AlertBadge.tsx
│   │   │   └── Layout.tsx
│   │   ├── hooks/
│   │   │   └── useWebSocket.ts
│   │   └── services/
│   │       └── api.ts
│   ├── package.json
│   ├── vite.config.ts
│   └── tailwind.config.js
├── docker-compose.yml
└── README.md
```

---

## 三、数据模型

### 3.1 PostgreSQL 表

```sql
-- 持仓表
CREATE TABLE portfolios (
    id          SERIAL PRIMARY KEY,
    symbol      VARCHAR(10) NOT NULL,      -- e.g. NVDA, SPCX, MU
    name        VARCHAR(100),              -- 股票名称
    quantity    DECIMAL(10,4) NOT NULL,    -- 持仓数量
    avg_cost    DECIMAL(12,4) NOT NULL,    -- 平均成本
    currency    VARCHAR(3) DEFAULT 'USD',
    created_at  TIMESTAMP DEFAULT NOW(),
    updated_at  TIMESTAMP DEFAULT NOW(),
    UNIQUE(symbol)
);

-- 股价历史表
CREATE TABLE stock_prices (
    id          SERIAL PRIMARY KEY,
    symbol      VARCHAR(10) NOT NULL,
    price       DECIMAL(12,4) NOT NULL,    -- 当前价
    open        DECIMAL(12,4),
    high        DECIMAL(12,4),
    low         DECIMAL(12,4),
    close       DECIMAL(12,4),
    volume      BIGINT,
    change_pct  DECIMAL(8,4),              -- 涨跌幅 %
    recorded_at TIMESTAMP NOT NULL,
    INDEX idx_symbol_time (symbol, recorded_at)
);

-- 新闻表
CREATE TABLE news_items (
    id              SERIAL PRIMARY KEY,
    symbol          VARCHAR(10),            -- 关联股票，NULL为全局新闻
    title           TEXT NOT NULL,
    summary         TEXT,
    url             VARCHAR(500),
    source          VARCHAR(100),           -- finnhub / googlenews / sec
    sentiment       VARCHAR(10),            -- positive / negative / neutral
    sentiment_score DECIMAL(5,4),           -- -1.0 ~ 1.0
    published_at    TIMESTAMP NOT NULL,
    created_at      TIMESTAMP DEFAULT NOW(),
    INDEX idx_symbol_time (symbol, published_at)
);

-- 告警表
CREATE TABLE alerts (
    id          SERIAL PRIMARY KEY,
    symbol      VARCHAR(10) NOT NULL,
    type        VARCHAR(20) NOT NULL,       -- price_up / price_down / volume / news
    threshold   DECIMAL(12,4),             -- 触发阈值
    direction   VARCHAR(10),               -- above / below
    triggered   BOOLEAN DEFAULT FALSE,
    triggered_at TIMESTAMP,
    created_at  TIMESTAMP DEFAULT NOW(),
    updated_at  TIMESTAMP DEFAULT NOW()
);

-- AI分析报告表
CREATE TABLE analysis_reports (
    id          SERIAL PRIMARY KEY,
    report_type VARCHAR(20) NOT NULL,       -- daily / weekly / on_demand
    content     TEXT NOT NULL,              -- Markdown 格式报告
    symbols     VARCHAR(50)[] NOT NULL,     -- 涵盖的股票
    sentiment   VARCHAR(20),               -- bullish / bearish / neutral
    generated_at TIMESTAMP NOT NULL
);
```

### 3.2 Redis 缓存设计

```
Key Pattern                          | Type   | TTL      | 用途
-------------------------------------|--------|----------|------------------
stock:quote:{symbol}                 | Hash   | 60s      | 实时报价缓存
stock:history:{symbol}:{interval}    | String | 5min     | K线数据缓存
news:latest:{symbol}                 | List   | 15min    | 最新新闻列表
market:status                        | String | 60s      | 市场开闭市状态
alert:triggered:{symbol}             | String | 1h       | 告警去重
```

---

## 四、API 接口定义

### 4.1 持仓 API

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/api/portfolio` | 获取全部持仓（含实时盈亏） |
| POST | `/api/portfolio` | 添加持仓 |
| PUT | `/api/portfolio/{id}` | 更新持仓 |
| DELETE | `/api/portfolio/{id}` | 删除持仓 |
| GET | `/api/portfolio/summary` | 持仓汇总（总市值/总盈亏/集中度） |

### 4.2 股票行情 API

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/api/stocks/{symbol}` | 个股实时行情 |
| GET | `/api/stocks/{symbol}/history?interval=1d&range=1mo` | K线历史 |
| GET | `/api/stocks/{symbol}/indicators` | 技术指标 |
| GET | `/api/stocks/{symbol}/news` | 个股相关新闻 |
| GET | `/api/stocks/batch?symbols=NVDA,MU,SPCX` | 批量行情 |

### 4.3 新闻 API

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/api/news?symbols=NVDA&limit=20` | 新闻列表（支持多股筛选） |
| GET | `/api/news/trending` | 热门/突发事件 |

### 4.4 告警 API

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/api/alerts` | 告警列表 |
| POST | `/api/alerts` | 创建告警规则 |
| DELETE | `/api/alerts/{id}` | 删除告警 |

### 4.5 分析报告 API

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/api/reports/latest` | 最新报告 |
| GET | `/api/reports?limit=7` | 历史报告列表 |
| POST | `/api/reports/generate` | 手动生成报告 |

### 4.6 WebSocket

| 端点 | 说明 |
|------|------|
| `ws://localhost:8000/ws/market` | 实时行情推送（价格/涨跌） |
| `ws://localhost:8000/ws/alerts` | 实时告警推送 |

### 4.7 飞书推送（内部）

| 触发条件 | 推送内容 |
|----------|----------|
| 美股开盘前 21:00 | 「今日盘前简报」 |
| 美股收盘后 04:15 | 「今日持仓日报」 |
| 单日涨跌超5% | 「⚠️ 异常波动告警」 |
| 突发重大新闻 | 「🔴 突发：{标题摘要}」 |

---

## 五、开发路线图

```
Week 1 ───────┬────── Week 2 ───────┬────── Week 3 ───────
              │                     │
Phase 1 ✅    │  Phase 3            │  Phase 5
方案设计      │  Frontend           │  代码审查
              │  编码实现           │
              │                     │
Phase 2       │  Phase 4            │  Phase 6
Backend       │  测试开发           │  发布上线
编码实现      │                     │
```

### Sprint 规划

| Sprint | 内容 | 预计 |
|--------|------|------|
| Sprint 1 | 项目初始化 + 数据模型 + 股票行情服务 | 1-2天 |
| Sprint 2 | 持仓管理API + 新闻聚合API | 1-2天 |
| Sprint 3 | AI分析引擎 + 飞书推送 | 1天 |
| Sprint 4 | Celery定时任务（监控/抓取/日报） | 1天 |
| Sprint 5 | 前端Dashboard + Portfolio页面 | 2天 |
| Sprint 6 | 前端News + 图表 + WebSocket | 2天 |
| Sprint 7 | 告警系统 + 异常检测 | 1天 |
| Sprint 8 | 测试 + 审查 + 发布 | 2天 |

---

## 六、关键决策记录

| # | 决策 | 理由 | 备选 |
|---|------|------|------|
| 1 | 美股用 yfinance | 免费、稳定、Python原生 | Alpha Vantage(限流)/Polygon(贵) |
| 2 | 新闻用 Finnhub | 免费层60次/分、质量好 | NewsAPI(限流)/RSS(解析成本高) |
| 3 | AI用 DeepSeek | 已有API、成本低、中文能力强 | Claude/GPT(贵) |
| 4 | 延迟15分钟可接受 | 非高频交易、成本为零 | Level2数据($50+/月) |
| 5 | React+TS 而非纯HTML | 需要图表、状态管理、WS | Vue(也不错但React生态更丰富) |
| 6 | Celery 而非 APScheduler | 分布式、成熟、与FastAPI集成好 | APScheduler(简单但弱) |
| 7 | 飞书推送 而非 短信/App | 已有凭据、零成本、即时 | Telegram/Email(庭宇不用) |
| 8 | 新建项目 而非 扩展SmartInvest | A股/美股差异大，独立维护 | 扩展(耦合) |

---

## 七、风险识别

| 风险 | 影响 | 概率 | 缓解措施 |
|------|------|------|----------|
| Finnhub免费层限流 | 新闻不及时 | 中 | 缓存 + 多源备份(RSS) |
| yfinance被Yahoo限IP | 股价获取失败 | 低 | 加延迟 + 备选Alpha Vantage |
| DeepSeek API不稳定 | AI分析中断 | 低 | 降级为纯数据报告 |
| 美股休市日计算错误 | 错误推送 | 中 | 查NYSE官方日历 + 手动维护 |
| Docker内存占用过高 | MacBook性能下降 | 中 | 限制容器内存 + 可只跑后端 |

---

## 八、下一步

**Phase 2: 后端编码实现**

等待方案确认后，进入编码阶段：
1. 项目初始化（目录、数据库、Docker）
2. 数据模型实现
3. 股票行情服务
4. 新闻聚合服务
5. 持仓管理API

---

> ⚠️ **免责声明**：本系统仅供学习研究，不构成投资建议。股市有风险，投资需谨慎。
