# StockGuardian — Phase 2: UI/交互设计

> Date: 2026-06-25
> Stack: React 18 + TypeScript + Tailwind CSS v4 + Recharts

---

## 一、设计系统

### 1.1 品牌色彩

```
 主色（金融蓝）    #1B2A4A  →  深藏蓝，导航/卡片头部
 强调（可信赖）    #2563EB  →  蓝色，链接/主按钮
 涨（绿）         #00C853  →  荧光绿，涨跌指标
 跌（红）         #FF1744  →  警示红，跌/警告
 中性（灰）       #6B7280  →  次要信息
```

### 1.2 背景（深色模式优先 ⬅️ 美股交易在晚上）

```
 页面底     #0F172A  (slate-900)
 卡片底     #1E293B  (slate-800)
 卡片边框   #334155  (slate-700)
 输入底     #0F172A
```

### 1.3 字体

```
 主字体:  Inter / system-ui
 数字:    tabular-nums (等宽数字，对齐)
 大小:    xs=12px, sm=14px, base=16px, lg=18px, xl=24px, 2xl=32px
 价格:    text-2xl font-bold tabular-nums (涨绿跌红)
```

### 1.4 组件规范

| 组件 | 变体 | 尺寸 |
|------|------|------|
| Button | primary / secondary / danger / ghost | sm / md / lg |
| Card | default / hoverable / alert | default |
| Badge | success(绿) / danger(红) / warning(黄) / info(蓝) | sm / md |
| Input | default / search / number | default |
| Modal | default / confirm | sm / md / lg |
| Toast | success / error / warning / info | default |
| Skeleton | text / card / chart | — |

---

## 二、页面结构树

```
App
├── Layout
│   ├── Sidebar
│   │   ├── Logo (StockGuardian)
│   │   ├── MarketStatus (🟢开市 / 🔴闭市)
│   │   ├── NavItem × 5
│   │   │   ├── 📊 总览 Dashboard
│   │   │   ├── 💼 持仓 Portfolio
│   │   │   ├── 📰 情报 News
│   │   │   ├── ⚠️ 告警 Alerts
│   │   │   └── 📋 报告 Reports
│   │   └── Footer (版本号 + 免责声明)
│   └── MainContent (React Router)
│
├── Dashboard (总览)
│   ├── PortfolioSummary (3卡片：总市值/今日盈亏/总盈亏)
│   ├── MarketOverview (3个PriceCard：NVDA/SPCX/MU)
│   ├── RecentNews (最近5条新闻)
│   └── QuickChart (持仓走势小图)
│
├── Portfolio (持仓管理)
│   ├── PortfolioTable (可编辑表格)
│   │   ├── 列：股票/持仓量/成本价/现价/盈亏%/操作
│   │   └── AddStockForm (Modal)
│   ├── AllocationPie (仓位饼图)
│   └── ConcentrationWarning (集中度风险提示)
│
├── NewsFeed (新闻情报)
│   ├── FilterBar (按股票/情绪/时间筛选)
│   ├── NewsTimeline (时间线布局)
│   │   └── NewsCard × N
│   │       ├── 来源标签 + 时间
│   │       ├── 标题 + 摘要
│   │       └── 情绪Badge (🟢利好/🔴利空/⚪中性)
│   └── SentimentChart (情绪趋势图)
│
├── StockDetail (个股详情)
│   ├── StockHeader (名称/价格/涨跌幅)
│   ├── KLineChart (K线 + MA/MACD/RSI切换)
│   ├── IndicatorPanel (技术指标面板)
│   ├── RelatedNews (相关新闻列表)
│   └── AIInsight (AI一句话分析)
│
├── Alerts (告警管理)
│   ├── AlertRuleList
│   │   └── AlertRuleCard × N (阈值/方向/触发状态)
│   ├── AddAlertForm (Modal)
│   └── AlertHistory (触发历史)
│
└── Reports (分析报告)
    ├── ReportList (历史报告列表)
    │   └── ReportCard × N (日期/类型/情绪/摘要)
    └── GenerateReportButton
```

---

## 三、关键组件 Props 接口

```typescript
// PriceCard - 实时报价卡片
interface PriceCardProps {
  symbol: string;           // NVDA, SPCX, MU
  price: number;
  change: number;           // 涨跌额
  changePct: number;        // 涨跌幅 %
  volume?: number;
  high?: number;
  low?: number;
  loading?: boolean;
  error?: string;
  onClick?: () => void;
}

// PortfolioSummary - 持仓汇总
interface PortfolioSummaryProps {
  totalValue: number;
  todayPnL: number;
  totalPnL: number;
  currency?: string;
  loading?: boolean;
}

// NewsCard - 新闻卡片
interface NewsCardProps {
  title: string;
  summary: string;
  source: string;
  publishedAt: string;
  sentiment: 'positive' | 'negative' | 'neutral';
  sentimentScore: number;   // -1.0 ~ 1.0
  url?: string;
  symbols?: string[];
}

// KLineChart - K线图
interface KLineChartProps {
  symbol: string;
  data: OHLCV[];            // { date, open, high, low, close, volume }
  interval: '1d' | '1wk' | '1mo';
  indicators?: ('ma' | 'macd' | 'rsi' | 'bollinger')[];
  height?: number;
  loading?: boolean;
}

// AlertBadge - 告警徽标
interface AlertBadgeProps {
  count: number;
  severity?: 'info' | 'warning' | 'critical';
}

// MarketStatus - 市场状态
interface MarketStatusProps {
  status: 'open' | 'closed' | 'pre-market' | 'after-hours';
  nextOpen?: string;        // ISO timestamp
}

// PortfolioTable - 持仓表格
interface PortfolioTableProps {
  holdings: Holding[];
  onEdit: (id: number, data: Partial<Holding>) => void;
  onDelete: (id: number) => void;
  onAdd: (data: NewHolding) => void;
  loading?: boolean;
}

interface Holding {
  id: number;
  symbol: string;
  name: string;
  quantity: number;
  avgCost: number;
  currentPrice?: number;
  pnl?: number;
  pnlPct?: number;
}

// ReportCard - 分析报告卡片
interface ReportCardProps {
  date: string;
  type: 'daily' | 'weekly' | 'on_demand';
  sentiment: 'bullish' | 'bearish' | 'neutral';
  summary: string;
  symbols: string[];
}
```

---

## 四、交互流程

### 4.1 状态覆盖矩阵

| 页面/组件 | Loading | Empty | Error | Edge Cases |
|-----------|---------|-------|-------|------------|
| Dashboard | 3个骨架卡片闪烁 | "暂无持仓，请先添加" | "数据加载失败，点击重试" | 美股休市显示"市场关闭" |
| PriceCard | 骨架动画 | — | "获取失败" + 重试按钮 | 价格为0或异常显示"---" |
| KLineChart | 图表区骨架 | "暂无历史数据" | "图表加载失败" | 只有1天数据显示柱状 |
| NewsFeed | 列表骨架 | "暂无相关新闻" + 搜索引导 | "新闻源不可用，稍后重试" | Finnhub限流显示本地缓存标记 |
| PortfolioTable | 表格骨架 | "还没添加持仓，点此添加" | "保存失败，请重试" | 删除最后一个持仓弹确认框 |
| Alerts | 列表骨架 | "暂无告警规则，创建第一条" | "告警服务不可用" | 触发中的告警脉冲动画 |
| Reports | 卡片骨架 | "暂无报告，点击生成" | "AI服务暂不可用" | 生成中超4秒显示进度 |
| Sidebar | — | — | — | 小屏缩为汉堡菜单 |

### 4.2 告警触发流程

```
后端检测到异常 (价格/成交量/新闻)
  → WebSocket 推送到前端
  → AlertBadge 数字+1 + 红色脉冲动画
  → 侧边栏「告警」Tab 闪烁高亮
  → Toast 弹出通知（5秒自动消失）
  → 同时飞书推送
```

### 4.3 添加持仓流程

```
点击「添加持仓」
  → Modal 弹出
  → 输入股票代码 → 实时验证（美股代码格式）
  → 自动查询现价（可选）
  → 输入持仓数量和成本价
  → 校验：数量>0，成本>0
  → 保存 → 成功Toast → Modal关闭 → 表格刷新
  → 保存失败 → 错误Toast + 保留表单内容
```

---

## 五、响应式策略

| 断点 | 宽度 | 布局变化 |
|------|------|----------|
| Desktop | ≥1024px | 完整侧边栏 + 多列卡片 |
| Tablet | 768-1023px | 收缩侧边栏（仅图标） + 2列 |
| Mobile | <768px | 汉堡菜单 + 单列 + 底部Tab |

---

## 六、可访问性

| 检查项 | 方案 |
|--------|------|
| 颜色对比度 | 深色背景#0F172A + 白色文字 ≥ 12:1 ✅ |
| 涨跌提示 | 颜色 + 图标双通道（📈📉） |
| 键盘导航 | Tab遍历全部交互元素，Enter确认，Esc关闭Modal |
| Focus可见 | `focus-visible:ring-2 ring-blue-500` |
| 表单标签 | 所有Input有`<label>`关联 |
| 图标按钮 | 全部有`aria-label` |
| 语义HTML | `<header> <nav> <main> <footer>` |
| 图表可访问 | Recharts 图表提供 `aria-label` + 数据表格备选 |

---

## 七、检查点确认

- [x] 所有状态已覆盖（loading, empty, error, success, disabled）
- [x] 移动端响应式策略明确
- [x] 可访问性要求满足 WCAG 2.1 AA
- [ ] 设计稿/原型已确认 ← 等待庭宇确认

---

## 八、下一步

→ Phase 3: 编码实现（后端 + 前端）
