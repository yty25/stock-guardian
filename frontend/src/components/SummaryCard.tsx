import React from 'react';

// ─── Types ───────────────────────────────────────────────────

interface SummaryCardProps {
  label: string;
  value: string;
  subValue?: string;
  subLabel?: string;
  variant?: 'default' | 'gain' | 'loss' | 'neutral';
  prefix?: string;
  onClick?: () => void;
}

// ─── Component ───────────────────────────────────────────────

const variantStyles = {
  default: { valueColor: 'text-white', subColor: 'text-text-dim' },
  gain: { valueColor: 'text-gain', subColor: 'text-gain' },
  loss: { valueColor: 'text-loss', subColor: 'text-loss' },
  neutral: { valueColor: 'text-text', subColor: 'text-text-dim' },
};

const SummaryCard: React.FC<SummaryCardProps> = ({
  label,
  value,
  subValue,
  subLabel,
  variant = 'default',
  prefix,
  onClick,
}) => {
  const styles = variantStyles[variant];

  return (
    <div
      className="card-hover bg-card border border-border rounded-2xl p-6 relative overflow-hidden"
      onClick={onClick}
    >
      {/* Top border glow on hover */}
      <div className="absolute top-0 left-0 right-0 h-px bg-gradient-to-r from-transparent via-accent/30 to-transparent opacity-0 group-hover:opacity-100 transition-opacity" />

      <div className="text-[11px] font-semibold uppercase tracking-[0.8px] text-text-muted mb-2">
        {label}
      </div>

      <div className={`text-[34px] font-bold tracking-[-1px] font-tabular ${styles.valueColor}`}>
        {prefix && (
          <span className={`text-lg ${variant === 'gain' ? 'opacity-70' : 'text-text-muted'}`}>
            {prefix}
          </span>
        )}
        {value}
      </div>

      {(subLabel || subValue) && (
        <div className={`text-[13px] mt-1 font-medium ${styles.subColor}`}>
          {subValue && subValue}
          {subLabel && <span className="text-text-muted ml-1">{subLabel}</span>}
        </div>
      )}
    </div>
  );
};

export default SummaryCard;

// ─── Skeleton ────────────────────────────────────────────────

export const SummaryCardSkeleton: React.FC = () => (
  <div className="border border-border rounded-2xl p-6 bg-card">
    <div className="skeleton h-3 w-20 mb-2" />
    <div className="skeleton h-10 w-36 mb-2" />
    <div className="skeleton h-4 w-28" />
  </div>
);
