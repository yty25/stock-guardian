import React, { useMemo } from 'react';

// ─── Types ───────────────────────────────────────────────────

export interface Candle {
  time: string;  // ISO timestamp
  open: number;
  high: number;
  low: number;
  close: number;
}

export type ChartPeriod = '1d' | '1w' | '1m' | '3m';

interface CandlestickChartProps {
  data: Candle[];
  height?: number;
  period: ChartPeriod;
  onPeriodChange?: (period: ChartPeriod) => void;
}

// ─── Period labels ───────────────────────────────────────────

const periods: { value: ChartPeriod; label: string }[] = [
  { value: '1d', label: '1日' },
  { value: '1w', label: '1周' },
  { value: '1m', label: '1月' },
  { value: '3m', label: '3月' },
];

// ─── Component ───────────────────────────────────────────────

const CandlestickChart: React.FC<CandlestickChartProps> = ({
  data,
  height = 250,
  period,
  onPeriodChange,
}) => {
  const candles = useMemo(() => {
    if (!data.length) return [];

    const maxHigh = Math.max(...data.map((d) => d.high));
    const minLow = Math.min(...data.map((d) => d.low));
    const range = maxHigh - minLow || 1;

    return data.map((d) => {
      const bodyTop = ((maxHigh - Math.max(d.open, d.close)) / range) * 100;
      const bodyHeight = (Math.abs(d.close - d.open) / range) * 100;
      const wickTop = ((maxHigh - d.high) / range) * 100;
      const wickBottom = ((maxHigh - d.low) / range) * 100;
      const isUp = d.close >= d.open;

      return {
        time: d.time,
        isUp,
        bodyTop: Math.max(0, bodyTop),
        bodyHeight: Math.max(1.5, bodyHeight),
        wickTop: Math.max(0, wickTop),
        wickBottom: Math.min(100, wickBottom),
      };
    });
  }, [data]);

  // Format time label
  const formatTime = (t: string) => {
    const date = new Date(t);
    if (period === '1d') return date.toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' });
    if (period === '1w') return `${date.getMonth() + 1}/${date.getDate()}`;
    return `${date.getMonth() + 1}/${date.getDate()}`;
  };

  // Current symbol - derived from first candle time
  const currentSymbol = 'NVDA';

  return (
    <div className="bg-card border border-border rounded-2xl p-5 overflow-hidden">
      {/* Header */}
      <div className="flex items-center justify-between mb-4">
        <div>
          <span className="text-sm font-semibold">{currentSymbol}</span>
          <span className="text-xs text-text-muted ml-2">· 日内走势</span>
        </div>
        <div className="flex gap-0.5">
          {periods.map((p) => (
            <button
              key={p.value}
              className={`time-pill ${period === p.value ? 'active' : ''}`}
              onClick={() => onPeriodChange?.(p.value)}
            >
              {p.label}
            </button>
          ))}
        </div>
      </div>

      {/* Chart */}
      {data.length === 0 ? (
        <div className="flex items-center justify-center text-text-muted text-sm" style={{ height }}>
          暂无数据
        </div>
      ) : candles.length > 30 ? (
        /* Too many candles - show simplified line-like view */
        <div className="flex items-end gap-0.5" style={{ height }}>
          {candles.map((c, i) => (
            <div key={i} className="flex-1 flex flex-col items-center min-w-0">
              <div
                className={`w-[1.5px] rounded-sm ${c.isUp ? 'cb-green' : 'cb-red'}`}
                style={{ height: `${Math.max(1, c.bodyHeight)}%` }}
              />
            </div>
          ))}
        </div>
      ) : (
        <div className="flex items-end gap-1" style={{ height }}>
          {candles.map((c, i) => (
            <div key={i} className="flex-1 flex flex-col items-center min-w-0 h-full justify-end">
              {/* Upper Wick */}
              <div
                className="candle-wick w-[1.5px] rounded-sm"
                style={{ height: `${c.wickTop}%` }}
              />
              {/* Body */}
              <div
                className={`w-[65%] rounded-[2px] min-h-[3px] ${
                  c.isUp ? 'cb-green' : 'cb-red'
                }`}
                style={{ height: `${c.bodyHeight}%` }}
              />
              {/* Lower Wick */}
              <div
                className="candle-wick w-[1.5px] rounded-sm"
                style={{ height: `${100 - c.wickBottom}%` }}
              />
            </div>
          ))}
        </div>
      )}

      {/* Time labels */}
      {candles.length > 0 && (
        <div className="flex justify-between mt-2">
          <span className="text-[10px] text-text-muted">
            {formatTime(data[0].time)}
          </span>
          <span className="text-[10px] text-text-muted">
            {formatTime(data[data.length - 1].time)}
          </span>
        </div>
      )}
    </div>
  );
};

export default CandlestickChart;

// ─── Skeleton ────────────────────────────────────────────────

export const CandlestickChartSkeleton: React.FC = () => (
  <div className="bg-card border border-border rounded-2xl p-5 overflow-hidden">
    <div className="flex items-center justify-between mb-4">
      <div className="skeleton h-5 w-32" />
      <div className="flex gap-1">
        {[1, 2, 3, 4].map((i) => (
          <div key={i} className="skeleton h-7 w-12 rounded-md" />
        ))}
      </div>
    </div>
    <div className="skeleton h-[250px] w-full rounded-lg" />
  </div>
);
