import React from 'react';

// ─── Types ───────────────────────────────────────────────────

export interface AllocationItem {
  symbol: string;
  name?: string;
  value: number;
  weight: number;
  color: string;
}

interface AllocationBarProps {
  items: AllocationItem[];
  concentrationWarning?: boolean;
  concentrationRisk?: number; // percentage, e.g., 78
  total?: number;
}

// ─── Helpers ─────────────────────────────────────────────────

function formatCurrency(value: number): string {
  return `$${value.toLocaleString('en-US', {
    minimumFractionDigits: 0,
    maximumFractionDigits: 0,
  })}`;
}

// ─── Component ───────────────────────────────────────────────

const AllocationBar: React.FC<AllocationBarProps> = ({
  items,
  concentrationWarning = false,
  concentrationRisk,
  total,
}) => {
  if (items.length === 0) {
    return (
      <div className="flex items-center justify-center h-32 text-text-muted text-sm">
        暂无仓位数据
      </div>
    );
  }

  return (
    <div className="flex flex-col gap-2.5">
      {items.map((item) => (
        <div key={item.symbol} className="flex items-center gap-3 py-2.5">
          {/* Symbol */}
          <span className="text-[13px] font-semibold w-12">{item.symbol}</span>

          {/* Value */}
          <span className="text-[13px] text-text-dim w-20">{formatCurrency(item.value)}</span>

          {/* Bar */}
          <div className="flex-1 h-2 rounded bg-border overflow-hidden">
            <div
              className="h-full rounded transition-[width] duration-600 ease-in-out"
              style={{
                width: `${item.weight}%`,
                background: item.color,
              }}
            />
          </div>

          {/* Percentage */}
          <span className="text-xs text-text-muted w-[42px] text-right">
            {item.weight.toFixed(0)}%
          </span>
        </div>
      ))}

      {/* Concentration Warning */}
      {concentrationWarning && concentrationRisk != null && (
        <div className="mt-2 flex items-center gap-2 text-xs text-amber bg-amber/5 border border-amber/10 rounded-lg px-3 py-2">
          ⚠️ 持仓集中度 {concentrationRisk}%，建议分散化配置以降低风险
        </div>
      )}
    </div>
  );
};

export default AllocationBar;

// ─── Skeleton ────────────────────────────────────────────────

export const AllocationBarSkeleton: React.FC = () => (
  <div className="flex flex-col gap-3">
    {[1, 2, 3].map((i) => (
      <div key={i} className="flex items-center gap-3 py-2.5">
        <div className="skeleton h-5 w-12 rounded" />
        <div className="skeleton h-5 w-20 rounded" />
        <div className="skeleton h-2 flex-1 rounded" />
        <div className="skeleton h-4 w-10 rounded" />
      </div>
    ))}
  </div>
);
