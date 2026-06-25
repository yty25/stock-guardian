import React, { useState, useEffect, useCallback } from 'react';
import { getReports, generateReport } from '../services/api';
import type { Report } from '../services/api';

const Reports: React.FC = () => {
  const [reports, setReports] = useState<Report[]>([]);
  const [loading, setLoading] = useState(true);
  const [generating, setGenerating] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [toast, setToast] = useState<string | null>(null);

  const showToast = (msg: string) => {
    setToast(msg);
    setTimeout(() => setToast(null), 3000);
  };

  const fetchReports = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const data = await getReports();
      setReports(data);
    } catch {
      // Mock
      setReports([
        { id: '1', title: '日度报告 - 2024年6月25日', type: 'daily', generatedAt: new Date(Date.now() - 3600000).toISOString(), period: '2024-06-25', status: 'ready', summary: 'NVDA 领涨，持仓总市值创新高。今日盈利 +2.74%' },
        { id: '2', title: '周度报告 - 2024年第26周', type: 'weekly', generatedAt: new Date(Date.now() - 86400000).toISOString(), period: '2024-W26', status: 'ready', summary: '本周整体收益 +3.2%，MU 存储周期反弹明显' },
        { id: '3', title: '月度报告 - 2024年6月', type: 'monthly', generatedAt: new Date(Date.now() - 172800000).toISOString(), period: '2024-06', status: 'ready', summary: '本月总盈亏 +16.8%，超额收益来自 NVDA AI 行情' },
      ]);
    }
    setLoading(false);
  }, []);

  useEffect(() => {
    fetchReports();
  }, [fetchReports]);

  const handleGenerate = async (type: Report['type']) => {
    setGenerating(true);
    try {
      const report = await generateReport(type);
      setReports((prev) => [report, ...prev]);
      showToast('报告生成成功');
    } catch {
      // Mock generation
      const mockReport: Report = {
        id: String(Date.now()),
        title: `${type === 'daily' ? '日度' : type === 'weekly' ? '周度' : '月度'}报告 - ${new Date().toLocaleDateString('zh-CN')}`,
        type,
        generatedAt: new Date().toISOString(),
        period: new Date().toISOString().split('T')[0],
        status: 'ready',
        summary: 'AI 生成的持仓分析报告',
      };
      setReports((prev) => [mockReport, ...prev]);
      showToast('报告生成成功（演示）');
    }
    setGenerating(false);
  };

  const typeLabel = (t: string | undefined) => {
    if (!t) return '日度';
    const map: Record<string, string> = { daily: '日度', weekly: '周度', monthly: '月度', custom: '自定义' };
    return map[t] ?? t;
  };

  const typeColor = (t: string | undefined) => {
    if (!t) return 'bg-accent/10 text-accent';
    const map: Record<string, string> = {
      daily: 'bg-accent/10 text-accent',
      weekly: 'bg-purple-400/10 text-purple-400',
      monthly: 'bg-amber/10 text-amber',
      custom: 'bg-gain/10 text-gain',
    };
    return map[t] ?? 'bg-slate-500/10 text-text-muted';
  };

  return (
    <div>
      <div className="flex items-center justify-between mb-6">
        <h1 className="text-[22px] font-bold tracking-[-0.3px]">分析报告</h1>
      </div>

      {/* Generate Buttons */}
      <div className="flex flex-wrap gap-3 mb-6">
        {(['daily', 'weekly', 'monthly'] as Report['type'][]).map((type) => (
          <button
            key={type}
            disabled={generating}
            className="px-4 py-2.5 rounded-xl border border-border bg-card text-sm font-medium text-white hover:border-accent hover:bg-card-hover transition-all duration-200 disabled:opacity-50 disabled:cursor-not-allowed"
            onClick={() => handleGenerate(type)}
          >
            {generating ? (
              <span className="flex items-center gap-2">
                <span className="w-3 h-3 border border-accent border-t-transparent rounded-full animate-spin" />
                生成中...
              </span>
            ) : (
              `生成${typeLabel(type)}报告`
            )}
          </button>
        ))}
      </div>

      {/* Report List */}
      {loading ? (
        <div className="space-y-3">
          {[1, 2, 3].map((i) => (
            <div key={i} className="bg-card border border-border rounded-xl p-5">
              <div className="skeleton h-5 w-48 mb-3 rounded" />
              <div className="skeleton h-4 w-full mb-2 rounded" />
              <div className="flex gap-2">
                <div className="skeleton h-4 w-16 rounded-lg" />
                <div className="skeleton h-4 w-20 rounded" />
              </div>
            </div>
          ))}
        </div>
      ) : reports.length === 0 ? (
        <div className="text-center py-12 text-text-muted text-sm">
          暂无报告数据
          <br />
          <span className="text-xs mt-1 block">点击上方按钮生成你的第一份分析报告</span>
        </div>
      ) : (
        <div className="space-y-3">
          {reports.map((report) => (
            <div
              key={report.id}
              className="bg-card border border-border rounded-xl p-5 hover:border-border-glow hover:-translate-y-0.5 transition-all duration-200 cursor-pointer group"
            >
              <div className="flex items-start justify-between">
                <div className="flex-1 min-w-0">
                  <div className="flex items-center gap-2 mb-2">
                    <h3 className="text-sm font-semibold text-white">{report.title}</h3>
                    <span
                      className={`text-[10px] font-semibold px-2 py-0.5 rounded-lg ${typeColor(report.type)}`}
                    >
                      {typeLabel(report.type)}
                    </span>
                    {report.status === 'ready' && (
                      <span className="text-[10px] font-semibold px-2 py-0.5 rounded-lg bg-gain/10 text-gain">
                        已完成
                      </span>
                    )}
                    {report.status === 'generating' && (
                      <span className="text-[10px] font-semibold px-2 py-0.5 rounded-lg bg-amber/10 text-amber flex items-center gap-1">
                        <span className="w-2 h-2 border border-amber border-t-transparent rounded-full animate-spin" />
                        生成中
                      </span>
                    )}
                    {report.status === 'failed' && (
                      <span className="text-[10px] font-semibold px-2 py-0.5 rounded-lg bg-loss/10 text-loss">
                        失败
                      </span>
                    )}
                  </div>
                  <p className="text-[13px] text-text-dim leading-relaxed mb-2">{report.summary}</p>
                  <div className="flex items-center gap-3 text-[11px] text-text-muted">
                    <span>{new Date(report.generatedAt).toLocaleString('zh-CN')}</span>
                    <span>{report.period}</span>
                  </div>
                </div>

                {/* Actions */}
                <div className="hidden group-hover:flex items-center gap-2 ml-4">
                  {report.status === 'ready' && (
                    <button className="text-[11px] px-3 py-1.5 rounded-lg bg-accent/10 text-accent hover:bg-accent/20 transition-colors">
                      下载
                    </button>
                  )}
                  <button className="text-[11px] px-3 py-1.5 rounded-lg bg-card-hover text-text-dim hover:text-white transition-colors">
                    查看
                  </button>
                </div>
              </div>
            </div>
          ))}
        </div>
      )}

      {error && (
        <div className="mt-4 p-3 rounded-lg bg-loss/5 border border-loss/10 text-loss text-sm">
          {error}
        </div>
      )}

      {/* Toast */}
      {toast && <div className="toast">{toast}</div>}
    </div>
  );
};

export default Reports;
