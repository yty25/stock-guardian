import React, { useState, useEffect, useCallback } from 'react';
import { getNews } from '../services/api';
import type { NewsItem } from '../services/api';

const SENTIMENT_OPTIONS = [
  { value: '', label: '全部' },
  { value: 'positive', label: '利好' },
  { value: 'negative', label: '利空' },
  { value: 'neutral', label: '中性' },
];

const NewsFeed: React.FC = () => {
  const [items, setItems] = useState<NewsItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [sentimentFilter, setSentimentFilter] = useState('');
  const [symbolFilter, setSymbolFilter] = useState('');
  const [error, setError] = useState<string | null>(null);

  const fetchNews = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const res = await getNews({
        sentiment: sentimentFilter || undefined,
        symbols: symbolFilter ? [symbolFilter] : undefined,
        limit: 50,
      });
      setItems(res.items);
    } catch {
      // Mock
      setItems([
        { id: '1', title: 'NVIDIA 发布新一代 Blackwell Ultra GPU 产品线，性能提升 300%', summary: '', url: '#', source: 'Finnhub', publishedAt: new Date(Date.now() - 22 * 60000).toISOString(), sentiment: 'positive', symbols: ['NVDA'] },
        { id: '2', title: '美光科技预计 2026 下半年 DRAM 需求强劲复苏，HBM 产能满载', summary: '', url: '#', source: 'Google News', publishedAt: new Date(Date.now() - 60 * 60000).toISOString(), sentiment: 'positive', symbols: ['MU'] },
        { id: '3', title: '国防预算不确定下，空间经济 ETF 短期承压但长期趋势不变', summary: '', url: '#', source: 'Seeking Alpha', publishedAt: new Date(Date.now() - 120 * 60000).toISOString(), sentiment: 'negative', symbols: ['SPCX'] },
        { id: '4', title: 'NVIDIA 获多家投行上调目标价至 $180，AI 数据中心需求旺盛', summary: '', url: '#', source: 'Bloomberg', publishedAt: new Date(Date.now() - 180 * 60000).toISOString(), sentiment: 'positive', symbols: ['NVDA'] },
        { id: '5', title: '全球存储芯片价格触底反弹，美光库存周转天数降至正常水平', summary: '', url: '#', source: 'Reuters', publishedAt: new Date(Date.now() - 240 * 60000).toISOString(), sentiment: 'positive', symbols: ['MU'] },
        { id: '6', title: 'SpaceX 新一轮融资估值达 3500 亿美元，航天概念或受益', summary: '', url: '#', source: 'CNBC', publishedAt: new Date(Date.now() - 300 * 60000).toISOString(), sentiment: 'positive', symbols: ['SPCX'] },
        { id: '7', title: '美国半导体出口管制新规或将影响 NVDA 中国市场销售', summary: '', url: '#', source: 'Reuters', publishedAt: new Date(Date.now() - 360 * 60000).toISOString(), sentiment: 'negative', symbols: ['NVDA'] },
        { id: '8', title: '美联储维持利率不变，科技股全线反弹', summary: '', url: '#', source: 'WSJ', publishedAt: new Date(Date.now() - 420 * 60000).toISOString(), sentiment: 'positive', symbols: [] },
      ]);
    }
    setLoading(false);
  }, [sentimentFilter, symbolFilter]);

  useEffect(() => {
    fetchNews();
  }, [fetchNews]);

  const sentimentBadge = (s: string) => {
    const map: Record<string, { bg: string; text: string; label: string }> = {
      positive: { bg: 'bg-gain/10', text: 'text-gain', label: '利好' },
      negative: { bg: 'bg-loss/10', text: 'text-loss', label: '利空' },
      neutral: { bg: 'bg-slate-500/10', text: 'text-text-muted', label: '中性' },
    };
    const c = map[s] ?? map.neutral;
    return (
      <span className={`text-[10px] font-semibold px-2.5 py-1 rounded-lg ${c.bg} ${c.text}`}>
        {c.label}
      </span>
    );
  };

  function timeAgo(d: string) {
    const diff = Date.now() - new Date(d).getTime();
    const min = Math.floor(diff / 60000);
    if (min < 60) return `${min}分钟前`;
    const hrs = Math.floor(min / 60);
    if (hrs < 24) return `${hrs}小时前`;
    return `${Math.floor(hrs / 24)}天前`;
  }

  return (
    <div>
      <h1 className="text-[22px] font-bold tracking-[-0.3px] mb-6">情报流</h1>

      {/* Filters */}
      <div className="flex flex-wrap items-center gap-3 mb-5">
        <div className="flex gap-0.5 bg-card border border-border rounded-lg p-1">
          {SENTIMENT_OPTIONS.map((opt) => (
            <button
              key={opt.value}
              className={`px-3 py-1.5 rounded-md text-xs font-medium transition-colors ${
                sentimentFilter === opt.value
                  ? 'bg-accent/10 text-accent'
                  : 'text-text-muted hover:text-text-dim'
              }`}
              onClick={() => setSentimentFilter(opt.value)}
            >
              {opt.label}
            </button>
          ))}
        </div>

        <input
          className="bg-card border border-border rounded-lg px-3 py-1.5 text-xs text-white w-32 focus:border-accent focus:outline-none"
          placeholder="筛选代码..."
          value={symbolFilter}
          onChange={(e) => setSymbolFilter(e.target.value.toUpperCase())}
        />
      </div>

      {/* News List */}
      {loading ? (
        <div className="space-y-3">
          {[1, 2, 3, 4, 5].map((i) => (
            <div key={i} className="bg-card border border-border rounded-xl p-4">
              <div className="skeleton h-5 w-3/4 mb-2 rounded" />
              <div className="flex gap-2">
                <div className="skeleton h-4 w-10 rounded-lg" />
                <div className="skeleton h-4 w-12 rounded" />
                <div className="skeleton h-4 w-20 rounded" />
              </div>
            </div>
          ))}
        </div>
      ) : items.length === 0 ? (
        <div className="text-center py-12 text-text-muted text-sm">
          {symbolFilter || sentimentFilter ? '没有匹配的新闻' : '暂无新闻数据'}
        </div>
      ) : (
        <div className="space-y-2">
          {items.map((item) => (
            <a
              key={item.id}
              href={item.url}
              target="_blank"
              rel="noopener noreferrer"
              className="block bg-card border border-border rounded-xl p-4 hover:border-border-glow hover:-translate-y-0.5 transition-all duration-200 no-underline"
            >
              <div className="flex items-start gap-3">
                {/* Sentiment bar */}
                <div
                  className={`w-[3px] h-full min-h-[40px] rounded-sm flex-shrink-0 mt-0.5 ${
                    item.sentiment === 'positive'
                      ? 'bg-gain shadow-[0_0_8px_rgba(34,197,94,0.4)]'
                      : item.sentiment === 'negative'
                      ? 'bg-loss shadow-[0_0_8px_rgba(239,68,68,0.4)]'
                      : 'bg-text-muted'
                  }`}
                />
                <div className="flex-1 min-w-0">
                  <div className="text-sm font-semibold leading-relaxed mb-2 text-white">
                    {item.title}
                  </div>
                  <div className="flex items-center gap-2 flex-wrap">
                    {sentimentBadge(item.sentiment)}
                    <span className="text-[11px] text-text-muted">{timeAgo(item.publishedAt)}</span>
                    <span className="text-[11px] text-text-muted">{item.source}</span>
                    {item.symbols.map((s) => (
                      <span key={s} className="text-[11px] text-accent bg-accent/5 px-1.5 py-0.5 rounded">
                        {s}
                      </span>
                    ))}
                  </div>
                </div>
              </div>
            </a>
          ))}
        </div>
      )}

      {error && (
        <div className="mt-4 p-3 rounded-lg bg-loss/5 border border-loss/10 text-loss text-sm">
          {error}
        </div>
      )}
    </div>
  );
};

export default NewsFeed;
