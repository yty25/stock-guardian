import React from 'react';

// ─── Types ───────────────────────────────────────────────────

interface SparklinePoint {
  value: number;
  isUp: boolean;
}

interface PriceCardProps {
  symbol: string;
  name: string;
  tag: string;
  tagColor: 'blue' | 'amber' | 'purple';
  price: number;
  change: number;
  changePercent: number;
  sparkline?: number[]; // Array of price deltas (positive for green, negative for red)
  onClick?: () => void;
}

// ─── Constants ───────────────────────────────────────────────

const tagColorMap = {
  blue: 'bg-tag-blue text-blue-400',
  amber: 'bg-tag-amber text-yellow-400',
  purple: 'bg-tag-purple text-purple-400',
};

// ─── Component ───────────────────────────────────────────────

const PriceCard: React.FC<PriceCardProps> = ({
  symbol,
  name,
  tag,
  tagColor,
  price,
  change,
  changePercent,
  sparkline,
  onClick,
}) => {
  const isPositive = change >= 0;
  const changeColor = isPositive ? 'text-gain' : 'text-loss';
  const arrow = isPositive ? '▲' : '▼';

  // Generate sparkline bars from price data
  const bars = sparkline
    ? sparkline.map((v, i) => ({
        key: i,
        height: Math.max(2, Math.abs(v) * 100),
        isUp: v >= 0,
      }))
    : Array.from({ length: 20 }, () => ({
        key: Math.random(),
        height: Math.random() * 80 + 10,
        isUp: Math.random() > 0.4,
      }));

  return (
    <div className="stock-card border border-border rounded-2xl p-6" onClick={onClick}>
      {/* Header */}
      <div className="flex items-center justify-between mb-4">
        <div>
          <div className="text-xl font-bold tracking-[-0.3px]">{symbol}</div>
          <div className="text-[11px] text-text-muted mt-0.5">{name}</div>
        </div>
        <span
          className={`text-[10px] font-semibold px-2.5 py-1 rounded-md tracking-[0.3px] ${tagColorMap[tagColor]}`}
        >
          {tag}
        </span>
      </div>

      {/* Sparkline */}
      <div className="flex items-end gap-0.5 h-12 mb-4 opacity-70 group-hover:opacity-100 transition-opacity">
        {bars.map((bar) => (
          <div
            key={bar.key}
            className={`flex-1 rounded-[1px] min-h-[2px] transition-opacity ${
              bar.isUp ? 'bar-up' : 'bar-down'
            }`}
            style={{ height: `${bar.height}%` }}
          />
        ))}
      </div>

      {/* Price Row */}
      <div className="flex items-baseline justify-between">
        <span className="text-[26px] font-bold tracking-[-0.5px] font-tabular">
          ${price.toFixed(2)}
        </span>
        <span className={`text-[13px] font-semibold font-tabular ${changeColor}`}>
          {arrow} {changePercent.toFixed(2)}%
        </span>
      </div>
    </div>
  );
};

export default PriceCard;

// ─── Skeleton State ──────────────────────────────────────────

export const PriceCardSkeleton: React.FC = () => (
  <div className="border border-border rounded-2xl p-6 bg-card">
    <div className="flex items-center justify-between mb-4">
      <div>
        <div className="skeleton h-6 w-20 mb-1" />
        <div className="skeleton h-3 w-28" />
      </div>
      <div className="skeleton h-6 w-14 rounded-md" />
    </div>
    <div className="flex items-end gap-0.5 h-12 mb-4">
      {Array.from({ length: 20 }).map((_, i) => (
        <div key={i} className="skeleton flex-1" style={{ height: `${Math.random() * 80 + 10}%` }} />
      ))}
    </div>
    <div className="flex items-baseline justify-between">
      <div className="skeleton h-8 w-28" />
      <div className="skeleton h-5 w-20" />
    </div>
  </div>
);
