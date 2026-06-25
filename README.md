# StockGuardian · 股市守护者 🛡️

> 美股智能投资监控系统 — AI 驱动的持仓管理 + 新闻聚合 + 投资建议

## ⚡ 快速开始

```bash
cd stock-guardian
docker-compose up -d
```

访问：
- 🖥 **Dashboard**: http://localhost:5173
- 📡 **API 文档**: http://localhost:8001/docs

## 📊 核心功能

| 模块 | 功能 |
|------|------|
| 💼 持仓管理 | 股票持仓 CRUD · 实时盈亏 · 仓位分布 |
| 📈 行情监控 | 实时/准实时股价 · K线图 · 技术指标 |
| 📰 情报聚合 | 多源新闻 · AI 情绪分析 · 时间线展示 |
| 🤖 AI 分析 | DeepSeek 日报 · 持仓体检 · 投资一句话 |
| ⚠️ 智能告警 | 价格/波动/新闻规则 · 飞书实时推送 |
| 🔔 多渠道推送 | 飞书盘前简报 · 收盘日报 · 异常告警 |

## 🏗 技术栈

```
后端：   FastAPI + SQLAlchemy 2.0 + Celery + Redis + PostgreSQL
前端：   React 18 + TypeScript + Vite + TailwindCSS + Recharts
数据源： yfinance + Finnhub + Google News RSS
AI：     DeepSeek API
推送：   飞书 Webhook
部署：   Docker Compose
```

## 🔧 环境配置

### 1. API 密钥（必需）

在 `backend/.env` 中配置：

```env
DEEPSEEK_API_KEY=sk-your-key-here
FINNHUB_API_KEY=your-key-here
FEISHU_WEBHOOK_URL=https://open.feishu.cn/open-apis/bot/v2/hook/xxx
```

### 2. 数据库连接（可选覆盖）

```env
DATABASE_URL=postgresql+asyncpg://admin:password@localhost:5432/stockguardian
REDIS_URL=redis://localhost:6379/0
```

### 3. 启动服务

```bash
# 全部启动（后端 + 前端 + DB + Redis + Celery）
docker-compose up -d

# 仅后端（开发模式）
cd backend && pip install -r requirements.txt && uvicorn app.main:app --reload --port 8001

# 仅前端（开发模式）
cd frontend && npm install && npm run dev
```

## 📡 API 接口

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/api/portfolio` | 持仓列表（含实时行情） |
| POST | `/api/portfolio` | 添加持仓 |
| GET | `/api/stocks/{symbol}` | 个股行情 |
| GET | `/api/stocks/{symbol}/history` | K线历史 |
| GET | `/api/news` | 新闻聚合 |
| GET | `/api/alerts` | 告警列表 |
| GET | `/api/reports/latest` | 最新AI报告 |
| WS | `/ws/market` | 实时行情推送 |

完整文档：http://localhost:8001/docs

## 🧪 测试

```bash
# 后端测试（113 tests）
cd backend && python -m pytest tests/ -v

# 前端测试（76 tests）
cd frontend && npx vitest run
```

总计：**189 个测试用例，100% 通过率** ✅

## 📁 项目结构

```
stock-guardian/
├── backend/               # FastAPI 后端
│   ├── app/
│   │   ├── api/           # REST 路由（5模块）
│   │   ├── models/        # 数据库模型（5表）
│   │   ├── schemas/       # Pydantic 类型
│   │   ├── services/      # 业务逻辑（5服务）
│   │   └── workers/       # Celery 定时任务
│   └── tests/             # 后端测试（16文件）
├── frontend/              # React 前端
│   └── src/
│       ├── pages/         # 页面组件（5页面）
│       ├── components/    # UI 组件（9组件）
│       └── __tests__/     # 前端测试（6文件）
├── docker-compose.yml
├── DESIGN.md              # 完整设计文档
├── CHANGELOG.md           # 版本记录
└── README.md
```

## 🗺 开发路线

- [x] v1.0.0 — 核心功能：持仓管理 · 行情监控 · 新闻聚合 · AI日报 · 飞书推送
- [ ] v1.1 — Reddit/X 社交媒体情绪监控 · SEC 文件监控
- [ ] v1.2 — 回测引擎 · 策略验证 · 风险模拟
- [ ] v2.0 — 自然语言问答 · 语音交互 · 移动端优化

## ⚠️ 风险提示

**本项目仅供学习研究，不构成投资建议。股市有风险，投资需谨慎。**

---

> Built with ❤️ by StockGuardian Team · 2026
