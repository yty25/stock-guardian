import React from 'react';

// ─── Types ───────────────────────────────────────────────────

interface AIPanelProps {
  summary: string;
  isLoading?: boolean;
  error?: string | null;
  onRefresh?: () => void;
  model?: string;
}

// ─── Component ───────────────────────────────────────────────

const AIPanel: React.FC<AIPanelProps> = ({
  summary,
  isLoading = false,
  error = null,
  onRefresh,
  model = 'DeepSeek',
}) => {
  if (error) {
    return (
      <div className="ai-panel-glow relative rounded-2xl p-5 md:p-6 overflow-hidden">
        <div className="relative z-10 flex items-center gap-2 text-loss text-sm">
          ⚠️ AI 分析暂时不可用: {error}
        </div>
      </div>
    );
  }

  if (isLoading) {
    return (
      <div className="ai-panel-glow relative rounded-2xl p-5 md:p-6 overflow-hidden">
        <div className="relative z-10">
          <div className="flex items-center gap-2 mb-3">
            <div className="skeleton w-7 h-7 rounded-lg" />
            <div className="skeleton h-5 w-32 rounded" />
            <div className="skeleton h-4 w-24 rounded ml-auto" />
          </div>
          <div className="space-y-2">
            <div className="skeleton h-4 w-full rounded" />
            <div className="skeleton h-4 w-11/12 rounded" />
            <div className="skeleton h-4 w-3/4 rounded" />
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="ai-panel-glow relative rounded-2xl p-5 md:p-6 overflow-hidden">
      {/* Header */}
      <div className="relative z-10 flex items-center gap-2 mb-2.5">
        <div className="w-7 h-7 rounded-lg bg-gradient-to-br from-accent to-indigo-400 flex items-center justify-center text-sm shadow-[0_0_12px_rgba(59,130,246,0.3)]">
          ✦
        </div>
        <span className="text-sm font-semibold">AI 投资洞察</span>
        <span className="ml-auto text-[11px] text-text-muted flex items-center gap-1.5">
          <span className="w-1.5 h-1.5 rounded-full bg-accent shadow-[0_0_6px_rgba(59,130,246,0.5)]" />
          {model}
        </span>
        {onRefresh && (
          <button
            className="text-[10px] text-accent hover:text-blue-300 transition-colors px-2 py-0.5 rounded-md hover:bg-accent/10"
            onClick={onRefresh}
          >
            刷新
          </button>
        )}
      </div>

      {/* Content */}
      <p className="relative z-10 text-[13px] leading-[1.8] text-text-dim">
        {summary}
      </p>
    </div>
  );
};

export default AIPanel;
