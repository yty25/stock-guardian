import React from 'react';
import type { AlertRule } from '../services/api';

// ─── Types ───────────────────────────────────────────────────

interface AlertRuleCardProps {
  rule: AlertRule;
  onToggle?: (id: number | string, nextStatus: 'active' | 'disabled') => void;
  onDelete?: (id: number | string) => void;
}

// ─── Helpers ─────────────────────────────────────────────────

const typeIcons: Record<string, { icon: string; bg: string; color: string }> = {
  price: { icon: '$', bg: 'bg-accent/10', color: 'text-accent' },
  percent: { icon: '%', bg: 'bg-amber/10', color: 'text-amber' },
  volume: { icon: 'V', bg: 'bg-purple-400/10', color: 'text-purple-400' },
  news: { icon: '📋', bg: 'bg-gain/10', color: 'text-gain' },
};

const typeLabels: Record<string, string> = {
  price: '价格告警',
  percent: '波动告警',
  volume: '成交量告警',
  news: '新闻告警',
};

const conditionLabels: Record<string, string> = {
  above: '涨破',
  below: '跌破',
  gt: '超过',
  lt: '低于',
  percent_up: '涨超',
  percent_down: '跌超',
  volume_spike: '成交量激增',
};

function formatTimeAgo(dateStr: string): string {
  const diff = Date.now() - new Date(dateStr).getTime();
  const minutes = Math.floor(diff / 60000);
  if (minutes < 60) return `${minutes}分钟前`;
  const hours = Math.floor(minutes / 60);
  if (hours < 24) return `${hours}小时前`;
  return `${Math.floor(hours / 24)}天前`;
}

// ─── Component ───────────────────────────────────────────────

const AlertRuleCard: React.FC<AlertRuleCardProps> = ({
  rule,
  onToggle,
  onDelete,
}) => {
  const typeCfg = typeIcons[rule.type] ?? typeIcons.price;
  const isActive = rule.status === 'active';
  const isTriggered = rule.status === 'triggered';

  return (
    <div className="flex items-center gap-3 px-3 py-2.5 rounded-[10px] alert-item-hover group">
      {/* Icon */}
      <div
        className={`w-8 h-8 rounded-lg flex items-center justify-center text-sm font-bold ${typeCfg.bg} ${typeCfg.color}`}
      >
        {typeCfg.icon}
      </div>

      {/* Content */}
      <div className="flex-1 min-w-0">
        <div className="text-[13px] font-semibold truncate">
          {rule.symbol} {conditionLabels[rule.condition ?? ''] ?? rule.condition} ${rule.threshold}
        </div>
        <div className="text-[11px] text-text-muted mt-0.5">
          {typeLabels[rule.type]} · {rule.message}
          {rule.currentValue != null && (
            <span className="ml-1 text-text-dim">
              当前 ${rule.currentValue.toFixed(2)}
            </span>
          )}
        </div>
      </div>

      {/* Status & Actions */}
      <div className="flex items-center gap-2">
        <span
          className={`text-[10px] font-semibold px-2.5 py-1 rounded-lg ${
            isTriggered
              ? 'bg-loss/10 text-loss'
              : isActive
              ? 'bg-gain/10 text-gain'
              : 'bg-slate-500/10 text-text-muted'
          }`}
        >
          {isTriggered ? '已触发' : isActive ? '监控中' : '已停用'}
        </span>

        {/* Actions - show on hover */}
        <div className="hidden group-hover:flex items-center gap-1">
          <button
            className="text-[10px] px-2 py-1 rounded-md bg-accent/10 text-accent hover:bg-accent/20 transition-colors"
            onClick={(e) => {
              e.stopPropagation();
              onToggle?.(rule.id, isActive ? 'disabled' : 'active');
            }}
          >
            {isActive ? '暂停' : '启用'}
          </button>
          <button
            className="text-[10px] px-2 py-1 rounded-md bg-loss/10 text-loss hover:bg-loss/20 transition-colors"
            onClick={(e) => {
              e.stopPropagation();
              onDelete?.(rule.id);
            }}
          >
            删除
          </button>
        </div>
      </div>
    </div>
  );
};

export default AlertRuleCard;

// ─── Skeleton ────────────────────────────────────────────────

export const AlertRuleCardSkeleton: React.FC = () => (
  <div className="flex items-center gap-3 px-3 py-2.5">
    <div className="skeleton w-8 h-8 rounded-lg" />
    <div className="flex-1">
      <div className="skeleton h-4 w-48 rounded mb-1" />
      <div className="skeleton h-3 w-32 rounded" />
    </div>
    <div className="skeleton h-6 w-14 rounded-lg" />
  </div>
);
