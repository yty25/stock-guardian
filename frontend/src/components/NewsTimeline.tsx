import React from 'react';
import type { NewsItem } from '../services/api';

// ─── Types ───────────────────────────────────────────────────

interface NewsTimelineProps {
  items: NewsItem[];
  isLoading?: boolean;
  onItemClick?: (item: NewsItem) => void;
  maxItems?: number;
}

// ─── Helpers ─────────────────────────────────────────────────

const sentimentConfig = {
  positive: {
    barColor: 'bg-gain shadow-[0_0_8px_rgba(34,197,94,0.4)]',
    badgeColor: 'bg-gain/10 text-gain',
    label: '利好',
  },
  negative: {
    barColor: 'bg-loss shadow-[0_0_8px_rgba(239,68,68,0.4)]',
    badgeColor: 'bg-loss/10 text-loss',
    label: '利空',
  },
  neutral: {
    barColor: 'bg-text-muted',
    badgeColor: 'bg-text-muted/10 text-text-muted',
    label: '中性',
  },
};

function formatTimeAgo(dateStr: string): string {
  const diff = Date.now() - new Date(dateStr).getTime();
  const minutes = Math.floor(diff / 60000);
  if (minutes < 60) return `${minutes}min`;
  const hours = Math.floor(minutes / 60);
  if (hours < 24) return `${hours}h`;
  return `${Math.floor(hours / 24)}d`;
}

// ─── Component ───────────────────────────────────────────────

const NewsTimeline: React.FC<NewsTimelineProps> = ({
  items,
  isLoading = false,
  onItemClick,
  maxItems,
}) => {
  const displayItems = maxItems ? items.slice(0, maxItems) : items;

  if (isLoading) return <NewsTimelineSkeleton />;

  if (items.length === 0) {
    return (
      <div className="flex items-center justify-center h-40 text-text-muted text-sm">
        暂无新闻数据
      </div>
    );
  }

  return (
    <div className="flex flex-col gap-3">
      {displayItems.map((item) => {
        const cfg = sentimentConfig[item.sentiment];
        return (
          <div
            key={item.id}
            className="flex gap-3 px-3 py-2.5 rounded-[10px] news-item-hover"
            onClick={() => onItemClick?.(item)}
          >
            {/* Sentiment bar */}
            <div className={`w-[3px] rounded-sm flex-shrink-0 ${cfg.barColor}`} />

            {/* Content */}
            <div className="flex-1 min-w-0">
              <div className="text-[13px] font-semibold leading-[1.4] mb-1 line-clamp-2">
                {item.title}
              </div>
              <div className="flex items-center gap-2 text-[11px] text-text-muted">
                <span className={`text-[10px] font-semibold px-2 py-0.5 rounded-lg ${cfg.badgeColor}`}>
                  {cfg.label}
                </span>
                <span>{formatTimeAgo(item.publishedAt)}</span>
                <span>{item.source}</span>
                {item.symbols.length > 0 && (
                  <span className="text-accent">{item.symbols.join(', ')}</span>
                )}
              </div>
            </div>
          </div>
        );
      })}
    </div>
  );
};

export default NewsTimeline;

// ─── Skeleton ────────────────────────────────────────────────

const NewsTimelineSkeleton: React.FC = () => (
  <div className="flex flex-col gap-3">
    {[1, 2, 3].map((i) => (
      <div key={i} className="flex gap-3 px-3 py-2.5">
        <div className="skeleton w-[3px] rounded-sm" />
        <div className="flex-1">
          <div className="skeleton h-4 w-full mb-2 rounded" />
          <div className="skeleton h-4 w-2/3 mb-2 rounded" />
          <div className="flex gap-2">
            <div className="skeleton h-4 w-10 rounded-lg" />
            <div className="skeleton h-4 w-12 rounded" />
            <div className="skeleton h-4 w-16 rounded" />
          </div>
        </div>
      </div>
    ))}
  </div>
);
