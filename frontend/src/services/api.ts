// ============================================================
// StockGuardian API Client — aligned with backend endpoints
// ============================================================

const API_BASE = '/api';

// ─── Types ───────────────────────────────────────────────────

export interface StockQuote {
  symbol: string;
  name: string;
  price: number;
  change: number;
  changePercent: number;
  high: number;
  low: number;
  open: number;
  prevClose: number;
  volume: number;
  marketCap?: number;
  updatedAt: string;
}

export interface Position {
  id: number | string;
  symbol: string;
  name: string;
  shares: number;
  avgCost: number;
  currentPrice: number | null;
  marketValue: number | null;
  costBasis: number;
  dayGain: number | null;
  dayGainPercent: number | null;
  totalGain: number | null;
  totalGainPercent: number | null;
  weight: number;
  sector: string;
  updatedAt: string;
}

export interface PortfolioSummary {
  totalValue: number;
  dayGain: number;
  dayGainPercent: number;
  totalGain: number;
  totalGainPercent: number;
  totalPositions: number;
  totalShares: number;
  concentrationRisk: number;
  concentrationWarning: boolean;
}

export interface CandleData {
  time: string;
  open: number;
  high: number;
  low: number;
  close: number;
  volume: number;
}

export interface NewsItem {
  id: number | string;
  title: string;
  summary: string;
  url: string;
  source: string;
  publishedAt: string;
  sentiment: 'positive' | 'negative' | 'neutral';
  symbols: string[];
  sentimentScore?: number;
}

export interface AlertRule {
  id: number | string;
  symbol: string;
  type: 'price_up' | 'price_down' | 'volume' | 'news' | 'price' | 'percent';
  threshold: number;
  direction?: 'above' | 'below';
  condition?: string;
  currentValue?: number;
  status: 'active' | 'triggered' | 'disabled';
  message?: string;
  triggered?: boolean;
  triggeredAt?: string | null;
  createdAt: string;
}

export interface AIInsight {
  summary: string;
  recommendations: string[];
  riskLevel: 'low' | 'medium' | 'high';
  generatedAt: string;
  model: string;
}

export interface Report {
  id: number | string;
  reportType?: 'daily' | 'weekly' | 'on_demand';
  type?: 'daily' | 'weekly' | 'monthly' | 'on_demand';
  title?: string;
  content?: string;
  summary?: string;
  symbols?: string[];
  period?: string;
  status?: 'ready' | 'completed' | 'generating' | 'failed';
  sentiment?: 'bullish' | 'bearish' | 'neutral';
  generatedAt: string;
}

export interface MarketStatus {
  status: 'open' | 'closed' | 'pre-market' | 'after-hours';
  nextOpen?: string;
  nextClose?: string;
  message: string;
}

// ─── Raw Backend Response Types (for mapping) ─────────────────

interface PortfolioResponse {
  id: number;
  symbol: string;
  name: string | null;
  quantity: number;
  avg_cost: number;
  currency: string;
  current_price: number | null;
  market_value: number | null;
  total_cost: number;
  pnl: number | null;
  pnl_pct: number | null;
  change_pct: number | null;
  created_at: string;
  updated_at: string;
}

interface PortfolioSummaryResponse {
  total_cost: number;
  total_market_value: number;
  total_pnl: number;
  total_pnl_pct: number;
  position_count: number;
  positions: PortfolioResponse[];
}

interface BatchStockResponse {
  quotes: StockQuote[];
  updated_at: string;
}

interface StockHistoryResponse {
  symbol: string;
  interval: string;
  data: CandleData[];
}

interface NewsItemRaw {
  id: number;
  symbol: string;
  title: string;
  summary: string | null;
  url: string | null;
  source: string | null;
  sentiment: 'positive' | 'negative' | 'neutral' | null;
  sentiment_score: number | null;
  published_at: string;
  created_at: string;
}

interface ReportRaw {
  id: number;
  report_type: 'daily' | 'weekly' | 'on_demand';
  content: string;
  symbols: string[];
  sentiment: 'bullish' | 'bearish' | 'neutral' | null;
  generated_at: string;
}

// ─── API Client ──────────────────────────────────────────────

class ApiError extends Error {
  status: number;
  constructor(message: string, status: number) {
    super(message);
    this.name = 'ApiError';
    this.status = status;
  }
}

async function request<T>(path: string, options?: RequestInit): Promise<T> {
  const url = `${API_BASE}${path}`;
  const res = await fetch(url, {
    headers: { 'Content-Type': 'application/json', ...options?.headers },
    ...options,
  });
  if (!res.ok) {
    const text = await res.text().catch(() => 'Unknown error');
    throw new ApiError(text, res.status);
  }
  return res.json();
}

// ─── Helpers ──────────────────────────────────────────────────

function mapPortfolioResponse(p: PortfolioResponse): Position {
  return {
    id: p.id,
    symbol: p.symbol,
    name: p.name || p.symbol,
    shares: p.quantity,
    avgCost: p.avg_cost,
    currentPrice: p.current_price,
    marketValue: p.market_value,
    costBasis: p.total_cost,
    dayGain: p.pnl, // approximate
    dayGainPercent: p.pnl_pct,
    totalGain: p.pnl,
    totalGainPercent: p.pnl_pct,
    weight: 0, // calculated client-side
    sector: '',
    updatedAt: p.updated_at,
  };
}

function mapNewsItem(n: NewsItemRaw): NewsItem {
  return {
    id: n.id,
    title: n.title,
    summary: n.summary || '',
    url: n.url || '#',
    source: n.source || 'Unknown',
    publishedAt: n.published_at,
    sentiment: n.sentiment || 'neutral',
    symbols: n.symbol ? [n.symbol] : [],
    sentimentScore: n.sentiment_score || undefined,
  };
}

// ─── Market / Stocks ─────────────────────────────────────────

export async function getMarketStatus(): Promise<MarketStatus> {
  // Try to get a quote to check if market is open
  try {
    await getQuote('NVDA');
    return { status: 'open', message: '美股交易中' };
  } catch {
    return { status: 'closed', message: '美股已收盘' };
  }
}

function mapStockQuote(raw: Record<string, unknown>): StockQuote {
  return {
    symbol: (raw.symbol as string) || '',
    name: (raw.symbol as string) || '',
    price: (raw.price as number) ?? 0,
    change: (raw.change as number) ?? 0,
    changePercent: (raw.change_pct as number) ?? 0,
    high: (raw.high as number) ?? 0,
    low: (raw.low as number) ?? 0,
    open: (raw.open as number) ?? 0,
    prevClose: (raw.previous_close as number) ?? 0,
    volume: (raw.volume as number) ?? 0,
    updatedAt: (raw.recorded_at as string) || new Date().toISOString(),
  };
}

export async function getQuote(symbol: string): Promise<StockQuote> {
  const raw = await request<Record<string, unknown>>(`/stocks/${symbol}`);
  return mapStockQuote(raw);
}

export async function getQuotes(symbols: string[]): Promise<StockQuote[]> {
  const res = await request<{ quotes: Record<string, unknown>[] }>(
    `/stocks/batch?symbols=${symbols.join(',')}`
  );
  return (res.quotes || []).map(mapStockQuote);
}

function mapCandle(raw: Record<string, unknown>): CandleData {
  return {
    time: (raw.date as string) || (raw.time as string) || '',
    open: (raw.open as number) ?? 0,
    high: (raw.high as number) ?? 0,
    low: (raw.low as number) ?? 0,
    close: (raw.close as number) ?? 0,
    volume: (raw.volume as number) ?? 0,
  };
}

export async function getCandles(
  symbol: string,
  period: string = '1mo'
): Promise<CandleData[]> {
  const interval = period === '1d' ? '5m' : period === '1w' ? '1h' : '1d';
  const res = await request<{ data: Record<string, unknown>[] }>(
    `/stocks/${symbol}/history?period=${period}&interval=${interval}`
  );
  return (res.data || []).map(mapCandle);
}

// ─── Portfolio ───────────────────────────────────────────────

export async function getPortfolioSummary(): Promise<PortfolioSummary> {
  const res = await request<PortfolioSummaryResponse>('/portfolio/summary');
  const positions = res.positions.map(mapPortfolioResponse);

  // Calculate weights
  const totalMarket = res.total_market_value || 1;
  positions.forEach((p) => {
    p.weight = p.marketValue ? Math.round((p.marketValue / totalMarket) * 100) : 0;
  });

  // Check concentration
  const maxWeight = Math.max(...positions.map((p) => p.weight), 0);
  const semiPositions = positions.filter((p) =>
    ['NVDA', 'MU'].includes(p.symbol) || p.sector === '半导体'
  );
  const semiWeight = semiPositions.reduce((s, p) => s + p.weight, 0);

  return {
    totalValue: res.total_market_value,
    dayGain: res.total_pnl,
    dayGainPercent: res.total_pnl_pct,
    totalGain: res.total_pnl,
    totalGainPercent: res.total_pnl_pct,
    totalPositions: res.position_count,
    totalShares: positions.reduce((s, p) => s + p.shares, 0),
    concentrationRisk: semiWeight,
    concentrationWarning: semiWeight > 60,
  };
}

export async function getPositions(): Promise<Position[]> {
  const positions = await request<PortfolioResponse[]>('/portfolio');
  const mapped = positions.map(mapPortfolioResponse);

  // Calculate weights
  const totalMarket = mapped.reduce((s, p) => s + (p.marketValue || 0), 0) || 1;
  mapped.forEach((p) => {
    p.weight = p.marketValue ? Math.round((p.marketValue / totalMarket) * 100) : 0;
  });

  return mapped;
}

export async function addPosition(data: {
  symbol: string;
  shares: number;
  avgCost: number;
}): Promise<Position> {
  const res = await request<PortfolioResponse>('/portfolio', {
    method: 'POST',
    body: JSON.stringify({
      symbol: data.symbol.toUpperCase(),
      quantity: data.shares,
      avg_cost: data.avgCost,
    }),
  });
  return mapPortfolioResponse(res);
}

export async function updatePosition(
  id: number | string,
  data: { shares?: number; avgCost?: number }
): Promise<Position> {
  const body: Record<string, unknown> = {};
  if (data.shares !== undefined) body.quantity = data.shares;
  if (data.avgCost !== undefined) body.avg_cost = data.avgCost;

  const res = await request<PortfolioResponse>(`/portfolio/${id}`, {
    method: 'PUT',
    body: JSON.stringify(body),
  });
  return mapPortfolioResponse(res);
}

export async function deletePosition(id: number | string): Promise<void> {
  await fetch(`${API_BASE}/portfolio/${id}`, { method: 'DELETE' });
}

// ─── News ────────────────────────────────────────────────────

export async function getNews(params: {
  symbols?: string[];
  sentiment?: string;
  limit?: number;
  offset?: number;
}): Promise<{ items: NewsItem[]; total: number }> {
  const qs = new URLSearchParams();
  if (params.symbols?.length) qs.set('symbols', params.symbols.join(','));
  if (params.sentiment) qs.set('sentiment', params.sentiment);
  if (params.limit) qs.set('limit', String(params.limit));
  if (params.offset) qs.set('offset', String(params.offset));

  const path = `/news${qs.toString() ? '?' + qs.toString() : ''}`;
  const raw = await request<NewsItemRaw[]>(path);
  const items = raw.map(mapNewsItem);
  return { items, total: items.length };
}

// ─── Alerts ──────────────────────────────────────────────────

export async function getAlertRules(): Promise<AlertRule[]> {
  return request<AlertRule[]>('/alerts');
}

export async function createAlertRule(data: {
  symbol: string;
  type: AlertRule['type'];
  threshold: number;
  direction?: 'above' | 'below';
  condition?: string;
  message?: string;
}): Promise<AlertRule> {
  return request<AlertRule>('/alerts', {
    method: 'POST',
    body: JSON.stringify(data),
  });
}

export async function deleteAlertRule(id: number | string): Promise<void> {
  await fetch(`${API_BASE}/alerts/${id}`, { method: 'DELETE' });
}

export async function toggleAlertRule(
  id: number | string,
  status: 'active' | 'disabled'
): Promise<AlertRule> {
  return request<AlertRule>(`/alerts/${id}`, {
    method: 'PATCH',
    body: JSON.stringify({ triggered: status === 'disabled' }),
  });
}

// ─── AI Insight — uses reports API ────────────────────────────

export async function getAIInsight(): Promise<AIInsight | null> {
  try {
    const report = await request<ReportRaw>('/reports/latest');
    // Parse AI content
    const content = report.content || '';
    const lines = content.split('\n').filter((l) => l.trim());

    return {
      summary: content.replace(/\*\*/g, '').trim(),
      recommendations: lines
        .filter((l) => l.includes('建议') || l.includes('关注') || l.includes('机会'))
        .slice(0, 3),
      riskLevel: (report.sentiment === 'bearish' ? 'high' : report.sentiment === 'bullish' ? 'low' : 'medium') as AIInsight['riskLevel'],
      generatedAt: report.generated_at,
      model: 'DeepSeek',
    };
  } catch {
    return null;
  }
}

// ─── Reports ─────────────────────────────────────────────────

export async function getReports(): Promise<Report[]> {
  const raw = await request<ReportRaw[]>('/reports');
  return raw.map((r) => ({
    id: r.id,
    reportType: r.report_type,
    content: r.content,
    symbols: r.symbols,
    sentiment: r.sentiment || 'neutral',
    generatedAt: r.generated_at,
  }));
}

export async function generateReport(
  type: string = 'daily'
): Promise<Report> {
  const raw = await request<ReportRaw>('/reports/generate', {
    method: 'POST',
    body: JSON.stringify({ report_type: type }),
  });
  return {
    id: raw.id,
    reportType: raw.report_type,
    content: raw.content,
    symbols: raw.symbols,
    sentiment: raw.sentiment || 'neutral',
    generatedAt: raw.generated_at,
  };
}

// ─── Export ──────────────────────────────────────────────────

export { ApiError };
