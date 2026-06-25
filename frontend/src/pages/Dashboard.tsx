import React, { useState, useEffect, useCallback } from 'react';
import { getQuotes, getPortfolioSummary, getPositions, getCandles, getNews, getAIInsight, getMarketStatus } from '../services/api';
import type { StockQuote, PortfolioSummary, Position, CandleData, NewsItem, AIInsight } from '../services/api';
import SummaryCard, { SummaryCardSkeleton } from '../components/SummaryCard';
import PriceCard, { PriceCardSkeleton } from '../components/PriceCard';
import CandlestickChart, { CandlestickChartSkeleton } from '../components/CandlestickChart';
import type { ChartPeriod } from '../components/CandlestickChart';
import NewsTimeline from '../components/NewsTimeline';
import AIPanel from '../components/AIPanel';
import AllocationBar, { AllocationBarSkeleton } from '../components/AllocationBar';

const WATCH_SYMBOLS = ['NVDA', 'SPCX', 'MU'];

const tagConfig: Record<string, { tag: string; color: 'blue' | 'amber' | 'purple' }> = {
  NVDA: { tag: 'AI 芯片', color: 'blue' },
  SPCX: { tag: '航天', color: 'amber' },
  MU: { tag: '存储', color: 'purple' },
};

const Dashboard: React.FC = () => {
  // State
  const [quotes, setQuotes] = useState<StockQuote[]>([]);
  const [portfolioSummary, setPortfolioSummary] = useState<PortfolioSummary | null>(null);
  const [positions, setPositions] = useState<Position[]>([]);
  const [candles, setCandles] = useState<CandleData[]>([]);
  const [newsItems, setNewsItems] = useState<NewsItem[]>([]);
  const [insight, setInsight] = useState<AIInsight | null>(null);
  const [chartPeriod, setChartPeriod] = useState<ChartPeriod>('1d');
  const [chartSymbol, setChartSymbol] = useState('NVDA');
  const [lastUpdate, setLastUpdate] = useState<string>('');

  // Loading states
  const [loadingQuotes, setLoadingQuotes] = useState(true);
  const [loadingSummary, setLoadingSummary] = useState(true);
  const [loadingPositions, setLoadingPositions] = useState(true);
  const [loadingCandles, setLoadingCandles] = useState(true);
  const [loadingNews, setLoadingNews] = useState(true);
  const [loadingInsight, setLoadingInsight] = useState(true);
  const [error, setError] = useState<string | null>(null);

  // Fetch all data
  const fetchData = useCallback(async () => {
    try {
      setError(null);

      const [
        quotesRes,
        summaryRes,
        positionsRes,
        candlesRes,
        newsRes,
        insightRes,
      ] = await Promise.allSettled([
        getQuotes(WATCH_SYMBOLS),
        getPortfolioSummary(),
        getPositions(),
        getCandles(chartSymbol, chartPeriod),
        getNews({ symbols: WATCH_SYMBOLS, limit: 5 }),
        getAIInsight(),
      ]);

      const q = quotesRes.status === 'fulfilled' ? quotesRes.value : [];
      const s = summaryRes.status === 'fulfilled' ? summaryRes.value : null;
      const p = positionsRes.status === 'fulfilled' ? positionsRes.value : [];
      const c = candlesRes.status === 'fulfilled' ? candlesRes.value : [];
      const n = newsRes.status === 'fulfilled' ? newsRes.value : { items: [], total: 0 };
      const i = insightRes.status === 'fulfilled' ? insightRes.value : null;

      // If ALL failed, use mock data
      const allEmpty = q.length === 0 && !s && p.length === 0 && c.length === 0 && n.items.length === 0 && !i;
      if (allEmpty) {
        setError('后端服务未连接，使用演示数据');
        useMockData();
        return;
      }

      setQuotes(q.length > 0 ? q : []);
      setPortfolioSummary(s);
      setPositions(p);
      setCandles(c);
      setNewsItems(n.items);
      setInsight(i);
      setLastUpdate(new Date().toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' }));

      setLoadingQuotes(false);
      setLoadingSummary(false);
      setLoadingPositions(false);
      setLoadingCandles(false);
      setLoadingNews(false);
      setLoadingInsight(false);
    } catch (err) {
      // Use mock data if API is not available
      setError('后端服务未连接，使用演示数据');
      useMockData();
    }
  }, [chartSymbol, chartPeriod]);

  const useMockData = () => {
    // Mock quotes — updated Jun 2026 realistic prices
    setQuotes([
      { symbol: 'NVDA', name: 'NVIDIA Corp', price: 199.20, change: 5.80, changePercent: 3.00, high: 201.50, low: 195.30, open: 196.40, prevClose: 193.40, volume: 38000000, updatedAt: new Date().toISOString() },
      { symbol: 'SPCX', name: '空间经济 ETF', price: 154.35, change: 2.15, changePercent: 1.41, high: 155.80, low: 152.10, open: 152.50, prevClose: 152.20, volume: 2200000, updatedAt: new Date().toISOString() },
      { symbol: 'MU', name: 'Micron Technology', price: 1048.50, change: 25.30, changePercent: 2.47, high: 1055.00, low: 1025.80, open: 1030.20, prevClose: 1023.20, volume: 12000000, updatedAt: new Date().toISOString() },
    ]);

    // Mock portfolio
    const nvdaVal = 3 * 199.20;
    const spcxVal = 3 * 154.35;
    const muVal = 1 * 1048.50;
    const totalVal = nvdaVal + spcxVal + muVal;
    const totalCost = 3 * 170 + 3 * 148 + 1 * 980; // roughly
    const totalPnL = totalVal - totalCost;

    setPortfolioSummary({
      totalValue: totalVal, dayGain: 106.55, dayGainPercent: 2.62,
      totalGain: totalPnL, totalGainPercent: Math.round(totalPnL / totalCost * 1000) / 10,
      totalPositions: 3, totalShares: 7, concentrationRisk: 78, concentrationWarning: true,
    });

    // Mock positions
    setPositions([
      { id: '1', symbol: 'NVDA', name: 'NVIDIA Corp', shares: 3, avgCost: 201.550, currentPrice: 199.20, marketValue: nvdaVal, costBasis: 604.65, dayGain: 17.40, dayGainPercent: 3.00, totalGain: -7.05, totalGainPercent: -1.17, weight: Math.round(nvdaVal / totalVal * 100), sector: '半导体', updatedAt: new Date().toISOString() },
      { id: '2', symbol: 'SPCX', name: '空间经济 ETF', shares: 3, avgCost: 156.110, currentPrice: 154.35, marketValue: spcxVal, costBasis: 468.33, dayGain: 6.45, dayGainPercent: 1.41, totalGain: -5.28, totalGainPercent: -1.13, weight: Math.round(spcxVal / totalVal * 100), sector: '航天', updatedAt: new Date().toISOString() },
      { id: '3', symbol: 'MU', name: 'Micron Technology', shares: 1, avgCost: 1070.00, currentPrice: 1048.50, marketValue: muVal, costBasis: 1070.00, dayGain: 25.30, dayGainPercent: 2.47, totalGain: -21.50, totalGainPercent: -2.01, weight: Math.round(muVal / totalVal * 100), sector: '存储', updatedAt: new Date().toISOString() },
    ]);

    // Mock candles
    setCandles(generateMockCandles(199.20, 20));

    // Mock news
    setNewsItems([
      { id: '1', title: 'NVIDIA 发布新一代 Blackwell Ultra GPU，性能提升 3 倍', summary: '', url: '#', source: 'Finnhub', publishedAt: new Date(Date.now() - 22 * 60000).toISOString(), sentiment: 'positive', symbols: ['NVDA'] },
      { id: '2', title: '美光科技宣布 HBM4 量产计划，2026 Q3 交付首批客户', summary: '', url: '#', source: 'Google News', publishedAt: new Date(Date.now() - 60 * 60000).toISOString(), sentiment: 'positive', symbols: ['MU'] },
      { id: '3', title: 'SpaceX 星舰商业任务获 NASA 批准，SPCX 航天板块受提振', summary: '', url: '#', source: 'Reuters', publishedAt: new Date(Date.now() - 120 * 60000).toISOString(), sentiment: 'positive', symbols: ['SPCX'] },
    ]);

    // Mock AI insight
    setInsight({
      summary: 'NVDA 受 Blackwell Ultra 发布提振，AI 芯片赛道持续强势，$200 关口值得关注；MU 受益于 HBM4 量产计划和存储周期回暖，已突破 $1000 大关；SPCX 获 NASA 商业航天政策利好。整体持仓科技集中度偏高（78%），其中 NVDA 占比最大，建议适当关注资金分配。',
      recommendations: ['关注 NVDA $200 心理关口突破', 'MU HBM4 量产是长期利好', 'SPCX 商业航天政策面改善'],
      riskLevel: 'medium',
      generatedAt: new Date().toISOString(),
      model: 'DeepSeek',
    });

    setLastUpdate(new Date().toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' }));
    setLoadingQuotes(false);
    setLoadingSummary(false);
    setLoadingPositions(false);
    setLoadingCandles(false);
    setLoadingNews(false);
    setLoadingInsight(false);
  };

  useEffect(() => {
    fetchData();
    // Auto refresh every 60 seconds
    const timer = setInterval(fetchData, 60000);
    return () => clearInterval(timer);
  }, [fetchData]);

  const totalValue = portfolioSummary?.totalValue?.toLocaleString('en-US', {
    minimumFractionDigits: 2,
  });
  const dayGain = portfolioSummary?.dayGain?.toLocaleString('en-US', {
    minimumFractionDigits: 2,
  });
  const totalGain = portfolioSummary?.totalGain?.toLocaleString('en-US', {
    minimumFractionDigits: 2,
  });

  const allocationItems = positions.map((p) => ({
    symbol: p.symbol,
    value: p.marketValue ?? 0,
    weight: p.weight,
    color:
      p.symbol === 'NVDA'
        ? 'linear-gradient(90deg, #3B82F6, #6366F1)'
        : p.symbol === 'SPCX'
        ? 'linear-gradient(90deg, #F59E0B, #FBBF24)'
        : 'linear-gradient(90deg, #8B5CF6, #A78BFA)',
  }));

  return (
    <div>
      {/* Welcome Row */}
      <div className="flex items-center justify-between mb-6">
        <div>
          <h1 className="text-[22px] font-bold tracking-[-0.3px]">投资仪表盘</h1>
          <p className="text-[13px] text-text-muted mt-0.5">
            最后更新 {lastUpdate} CST
            <span className="text-[11px] px-2.5 py-0.5 rounded bg-amber/10 text-amber font-medium ml-2.5">
              15min 延迟
            </span>
          </p>
        </div>
      </div>

      {/* Hero Stats */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4 mb-5">
        {loadingSummary ? (
          <>
            <SummaryCardSkeleton />
            <SummaryCardSkeleton />
            <SummaryCardSkeleton />
          </>
        ) : (
          <>
            <SummaryCard
              label="总市值"
              value={`${totalValue}`}
              subLabel={`${portfolioSummary?.totalShares} 股 · ${portfolioSummary?.totalPositions} 只标的`}
            />
            <SummaryCard
              label="今日盈亏"
              value={`${dayGain}`}
              subValue={`▲ ${(portfolioSummary?.dayGainPercent ?? 0).toFixed(2)}%`}
              variant={dayGain?.startsWith('-') ? 'loss' : 'gain'}
              prefix="$"
            />
            <SummaryCard
              label="持仓总盈亏"
              value={`${totalGain}`}
              subValue={`▲ ${(portfolioSummary?.totalGainPercent ?? 0).toFixed(1)}%`}
              variant={totalGain?.startsWith('-') ? 'loss' : 'gain'}
              prefix="$"
            />
          </>
        )}
      </div>

      {/* Stock Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4 mb-5">
        {loadingQuotes
          ? Array.from({ length: 3 }).map((_, i) => <PriceCardSkeleton key={i} />)
          : quotes.map((q) => {
              const cfg = tagConfig[q.symbol] ?? { tag: '股票', color: 'blue' as const };
              return (
                <PriceCard
                  key={q.symbol}
                  symbol={q.symbol}
                  name={q.name}
                  tag={cfg.tag}
                  tagColor={cfg.color}
                  price={q.price}
                  change={q.change}
                  changePercent={q.changePercent}
                  onClick={() => setChartSymbol(q.symbol)}
                />
              );
            })}
      </div>

      {/* Two Column: Chart + News */}
      <div className="grid grid-cols-1 xl:grid-cols-[1.6fr_1fr] gap-4 mb-5">
        {loadingCandles ? (
          <CandlestickChartSkeleton />
        ) : (
          <CandlestickChart
            data={candles}
            period={chartPeriod}
            onPeriodChange={setChartPeriod}
          />
        )}
        <div className="bg-card border border-border rounded-2xl p-5 overflow-hidden">
          <div className="flex items-center justify-between mb-4">
            <span className="text-sm font-semibold">情报流</span>
            <span className="text-xs text-accent cursor-pointer font-medium">
              全部 →
            </span>
          </div>
          <NewsTimeline items={newsItems} isLoading={loadingNews} maxItems={3} />
        </div>
      </div>

      {/* AI Insight */}
      <AIPanel
        summary={insight?.summary ?? ''}
        isLoading={loadingInsight}
        error={!loadingInsight && !insight ? '无法获取 AI 分析' : null}
        model={insight?.model}
      />

      {/* Bottom Row: Allocation + Alerts */}
      <div className="grid grid-cols-1 xl:grid-cols-2 gap-4 mt-5">
        {/* Allocation */}
        <div className="bg-card border border-border rounded-2xl p-5 overflow-hidden">
          <div className="flex items-center justify-between mb-4">
            <span className="text-sm font-semibold">仓位分布</span>
            {portfolioSummary?.concentrationWarning && (
              <span className="text-xs text-amber cursor-pointer font-medium">
                集中度 ⚠ {portfolioSummary.concentrationRisk}%
              </span>
            )}
          </div>
          {loadingPositions ? (
            <AllocationBarSkeleton />
          ) : (
            <AllocationBar
              items={allocationItems}
              concentrationWarning={portfolioSummary?.concentrationWarning}
              concentrationRisk={portfolioSummary?.concentrationRisk}
            />
          )}
        </div>

        {/* Alerts Preview */}
        <div className="bg-card border border-border rounded-2xl p-5 overflow-hidden">
          <div className="flex items-center justify-between mb-4">
            <span className="text-sm font-semibold">活跃告警</span>
            <span className="text-xs text-accent cursor-pointer font-medium">管理 →</span>
          </div>
          <div className="space-y-1">
            <AlertPreviewItem
              icon="$"
              iconBg="bg-accent/10"
              iconColor="text-accent"
              title="NVDA 跌破 $135"
              sub="价格告警 · 当前 $199.20"
              status="监控中"
              statusClass="bg-gain/10 text-gain"
            />
            <AlertPreviewItem
              icon="$"
              iconBg="bg-accent/10"
              iconColor="text-accent"
              title="MU 单日涨超 5%"
              sub="波动告警 · 今日 -1.19%"
              status="待触发"
              statusClass="bg-slate-500/10 text-text-muted"
            />
            <AlertPreviewItem
              icon="📋"
              iconBg="bg-amber/10"
              iconColor="text-amber"
              title="SPCX 突发新闻"
              sub="新闻告警 · 任何政策相关"
              status="待触发"
              statusClass="bg-slate-500/10 text-text-muted"
            />
          </div>
        </div>
      </div>
    </div>
  );
};

// ─── Alert Preview Item (inline) ─────────────────────────────

interface AlertPreviewProps {
  icon: string;
  iconBg: string;
  iconColor: string;
  title: string;
  sub: string;
  status: string;
  statusClass: string;
}

const AlertPreviewItem: React.FC<AlertPreviewProps> = ({
  icon,
  iconBg,
  iconColor,
  title,
  sub,
  status,
  statusClass,
}) => (
  <div className="flex items-center gap-3 px-3 py-2.5 rounded-[10px] alert-item-hover">
    <div className={`w-8 h-8 rounded-lg flex items-center justify-center text-sm font-bold ${iconBg} ${iconColor}`}>
      {icon}
    </div>
    <div className="flex-1 min-w-0">
      <div className="text-[13px] font-semibold">{title}</div>
      <div className="text-[11px] text-text-muted mt-0.5">{sub}</div>
    </div>
    <span className={`text-[10px] font-semibold px-2.5 py-1 rounded-lg ${statusClass}`}>
      {status}
    </span>
  </div>
);

// ─── Helpers ─────────────────────────────────────────────────

function generateMockCandles(basePrice: number, count: number): CandleData[] {
  const candles: CandleData[] = [];
  let price = basePrice * 0.97;
  const now = new Date();

  for (let i = 0; i < count; i++) {
    const change = (Math.random() - 0.48) * 2.5;
    const high = price + Math.random() * 1.5;
    const low = price - Math.random() * 1.5;
    const close = price + change;
    candles.push({
      time: new Date(now.getTime() - (count - i) * 30 * 60000).toISOString(),
      open: price,
      high: Math.max(high, close, price),
      low: Math.min(low, close, price),
      close,
      volume: Math.floor(Math.random() * 5000000) + 1000000,
    });
    price = close;
  }
  return candles;
}

export default Dashboard;
