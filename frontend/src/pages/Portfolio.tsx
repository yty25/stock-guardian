import React, { useState, useEffect, useCallback } from 'react';
import {
  getPositions,
  getPortfolioSummary,
  deletePosition,
  updatePosition,
  addPosition,
} from '../services/api';
import type { Position, PortfolioSummary } from '../services/api';
import AllocationBar, { AllocationBarSkeleton } from '../components/AllocationBar';
import SummaryCard, { SummaryCardSkeleton } from '../components/SummaryCard';

const Portfolio: React.FC = () => {
  const [positions, setPositions] = useState<Position[]>([]);
  const [summary, setSummary] = useState<PortfolioSummary | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [showAddModal, setShowAddModal] = useState(false);
  const [editingId, setEditingId] = useState<string | number | null>(null);
  const [toast, setToast] = useState<string | null>(null);

  // Form state
  const [formSymbol, setFormSymbol] = useState('');
  const [formShares, setFormShares] = useState('');
  const [formCost, setFormCost] = useState('');

  const showToast = (msg: string) => {
    setToast(msg);
    setTimeout(() => setToast(null), 3000);
  };

  const fetchData = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const [pos, sum] = await Promise.all([
        getPositions(),
        getPortfolioSummary(),
      ]);
      setPositions(pos);
      setSummary(sum);
    } catch {
      // Mock data
      setPositions([
        { id: '1', symbol: 'NVDA', name: 'NVIDIA Corp', shares: 3, avgCost: 201.550, currentPrice: 199.20, marketValue: 598, costBasis: 604.65, dayGain: 102.30, dayGainPercent: 2.33, totalGain: -6.65, totalGainPercent: -1.10, weight: 55, sector: '半导体', updatedAt: new Date().toISOString() },
        { id: '2', symbol: 'SPCX', name: '空间经济 ETF', shares: 3, avgCost: 156.110, currentPrice: 154.35, marketValue: 463, costBasis: 468.33, dayGain: 42.00, dayGainPercent: 1.47, totalGain: -5.33, totalGainPercent: -1.14, weight: 23, sector: '航天', updatedAt: new Date().toISOString() },
        { id: '3', symbol: 'MU', name: 'Micron Technology', shares: 1, avgCost: 1070.00, currentPrice: 1048.50, marketValue: 1049, costBasis: 1070.00, dayGain: -34.50, dayGainPercent: -1.19, totalGain: -21.00, totalGainPercent: -1.96, weight: 22, sector: '存储', updatedAt: new Date().toISOString() },
      ]);
      setSummary({
        totalValue: 12847.50, dayGain: 342.80, dayGainPercent: 2.74,
        totalGain: 1847.50, totalGainPercent: 16.8,
        totalPositions: 3, totalShares: 107, concentrationRisk: 78, concentrationWarning: true,
      });
    }
    setLoading(false);
  }, []);

  useEffect(() => {
    fetchData();
  }, [fetchData]);

  const handleDelete = async (id: number | string) => {
    try {
      await deletePosition(id);
      showToast('持仓已删除');
      fetchData();
    } catch {
      showToast('删除失败');
    }
  };

  const handleEdit = (pos: Position) => {
    setEditingId(pos.id);
    setFormShares(String(pos.shares));
    setFormCost(String(pos.avgCost));
  };

  const handleSaveEdit = async () => {
    if (!editingId) return;
    try {
      await updatePosition(editingId, {
        shares: Number(formShares),
        avgCost: Number(formCost),
      });
      showToast('持仓已更新');
      setEditingId(null);
      fetchData();
    } catch {
      showToast('更新失败');
    }
  };

  const handleAdd = async () => {
    if (!formSymbol || !formShares || !formCost) return;
    try {
      await addPosition({
        symbol: formSymbol.toUpperCase(),
        shares: Number(formShares),
        avgCost: Number(formCost),
      });
      showToast('持仓已添加');
      setShowAddModal(false);
      setFormSymbol('');
      setFormShares('');
      setFormCost('');
      fetchData();
    } catch {
      showToast('添加失败');
    }
  };

  const allocationItems = positions.map((p) => ({
    symbol: p.symbol,
    value: p.marketValue ?? 0,
    weight: p.weight,
    color:
      p.symbol === 'NVDA'
        ? 'linear-gradient(90deg, #3B82F6, #6366F1)'
        : p.symbol === 'SPCX'
        ? 'linear-gradient(90deg, #F59E0B, #FBBF24)'
        : 'linear-gradient(90deg, #8B5CF6, #A78BFA)',
  }));

  return (
    <div>
      <div className="flex items-center justify-between mb-6">
        <h1 className="text-[22px] font-bold tracking-[-0.3px]">持仓管理</h1>
        <button
          className="px-4 py-2 rounded-lg bg-accent text-white text-sm font-medium hover:bg-accent-dim transition-colors"
          onClick={() => setShowAddModal(true)}
        >
          + 添加持仓
        </button>
      </div>

      {/* Summary */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4 mb-5">
        {loading ? (
          <>
            <SummaryCardSkeleton />
            <SummaryCardSkeleton />
            <SummaryCardSkeleton />
          </>
        ) : summary ? (
          <>
            <SummaryCard
              label="总市值"
              value={`$${summary.totalValue.toLocaleString()}`}
              subLabel={`总持股数 ${summary.totalShares}`}
            />
            <SummaryCard
              label="今日盈亏"
              value={`$${summary.dayGain.toLocaleString()}`}
              subValue={`▲ ${summary.dayGainPercent.toFixed(2)}%`}
              variant={summary.dayGain >= 0 ? 'gain' : 'loss'}
            />
            <SummaryCard
              label="持仓总盈亏"
              value={`$${summary.totalGain.toLocaleString()}`}
              subValue={`▲ ${summary.totalGainPercent.toFixed(1)}%`}
              variant={summary.totalGain >= 0 ? 'gain' : 'loss'}
            />
          </>
        ) : null}
      </div>

      {/* Positions Table + Allocation */}
      <div className="grid grid-cols-1 xl:grid-cols-[2fr_1fr] gap-4">
        {/* Table */}
        <div className="bg-card border border-border rounded-2xl overflow-hidden">
          {loading ? (
            <div className="p-5 space-y-3">
              {[1, 2, 3].map((i) => (
                <div key={i} className="skeleton h-12 w-full rounded-lg" />
              ))}
            </div>
          ) : positions.length === 0 ? (
            <div className="p-8 text-center text-text-muted text-sm">
              暂无持仓数据
              <br />
              <button
                className="mt-3 text-accent font-medium hover:text-blue-300"
                onClick={() => setShowAddModal(true)}
              >
                + 添加第一笔持仓
              </button>
            </div>
          ) : (
            <div className="overflow-x-auto">
              <table className="w-full text-sm">
                <thead>
                  <tr className="border-b border-border text-text-muted text-xs uppercase tracking-wider">
                    <th className="text-left py-3 px-5 font-semibold">标的</th>
                    <th className="text-right py-3 px-5 font-semibold">持仓</th>
                    <th className="text-right py-3 px-5 font-semibold">成本价</th>
                    <th className="text-right py-3 px-5 font-semibold">现价</th>
                    <th className="text-right py-3 px-5 font-semibold">市值</th>
                    <th className="text-right py-3 px-5 font-semibold">盈亏</th>
                    <th className="text-right py-3 px-5 font-semibold">占比</th>
                    <th className="text-right py-3 px-5 font-semibold">操作</th>
                  </tr>
                </thead>
                <tbody>
                  {positions.map((pos) => (
                    <tr
                      key={pos.id}
                      className="border-b border-border hover:bg-card-hover transition-colors"
                    >
                      {editingId === pos.id ? (
                        <>
                          <td className="py-3 px-5 font-semibold">{pos.symbol}</td>
                          <td className="py-3 px-5 text-right">
                            <input
                              className="w-20 bg-deep border border-border rounded-md px-2 py-1 text-right text-sm text-white"
                              type="number"
                              value={formShares}
                              onChange={(e) => setFormShares(e.target.value)}
                            />
                          </td>
                          <td className="py-3 px-5 text-right">
                            <input
                              className="w-24 bg-deep border border-border rounded-md px-2 py-1 text-right text-sm text-white"
                              type="number"
                              step="0.01"
                              value={formCost}
                              onChange={(e) => setFormCost(e.target.value)}
                            />
                          </td>
                          <td className="py-3 px-5 text-right font-tabular">
                            ${pos.currentPrice?.toFixed(2) ?? '---'}
                          </td>
                          <td className="py-3 px-5 text-right font-tabular">
                            ${pos.marketValue?.toLocaleString() ?? '---'}
                          </td>
                          <td className="py-3 px-5 text-right" />
                          <td className="py-3 px-5 text-right">{pos.weight}%</td>
                          <td className="py-3 px-5 text-right space-x-1">
                            <button
                              className="text-[10px] px-2 py-1 rounded bg-accent/10 text-accent hover:bg-accent/20"
                              onClick={handleSaveEdit}
                            >
                              保存
                            </button>
                            <button
                              className="text-[10px] px-2 py-1 rounded bg-border text-text-muted hover:bg-border/50"
                              onClick={() => setEditingId(null)}
                            >
                              取消
                            </button>
                          </td>
                        </>
                      ) : (
                        <>
                          <td className="py-3 px-5">
                            <span className="font-semibold">{pos.symbol}</span>
                            <span className="text-text-muted text-xs ml-2">{pos.name}</span>
                          </td>
                          <td className="py-3 px-5 text-right font-tabular">{pos.shares}</td>
                          <td className="py-3 px-5 text-right font-tabular">
                            ${pos.avgCost.toFixed(2)}
                          </td>
                          <td className="py-3 px-5 text-right font-tabular">
                            ${pos.currentPrice?.toFixed(2) ?? '---'}
                          </td>
                          <td className="py-3 px-5 text-right font-tabular">
                            ${pos.marketValue?.toLocaleString() ?? '---'}
                          </td>
                          <td className="py-3 px-5 text-right font-tabular">
                            <span className={pos.totalGain != null && pos.totalGain >= 0 ? 'text-gain' : 'text-loss'}>
                              {pos.totalGain != null && pos.totalGain >= 0 ? '+' : ''}${pos.totalGain?.toLocaleString() ?? '---'}
                              <span className="text-xs ml-1">
                                ({pos.totalGainPercent?.toFixed(1) ?? '---'}%)
                              </span>
                            </span>
                          </td>
                          <td className="py-3 px-5 text-right">{pos.weight}%</td>
                          <td className="py-3 px-5 text-right space-x-1">
                            <button
                              className="text-[10px] px-2 py-1 rounded bg-accent/10 text-accent hover:bg-accent/20"
                              onClick={() => handleEdit(pos)}
                            >
                              编辑
                            </button>
                            <button
                              className="text-[10px] px-2 py-1 rounded bg-loss/10 text-loss hover:bg-loss/20"
                              onClick={() => handleDelete(pos.id)}
                            >
                              删除
                            </button>
                          </td>
                        </>
                      )}
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>

        {/* Allocation */}
        <div className="bg-card border border-border rounded-2xl p-5">
          <h3 className="text-sm font-semibold mb-4">仓位分布</h3>
          {loading ? (
            <AllocationBarSkeleton />
          ) : (
            <AllocationBar
              items={allocationItems}
              concentrationWarning={summary?.concentrationWarning}
              concentrationRisk={summary?.concentrationRisk}
            />
          )}
        </div>
      </div>

      {/* Add Modal */}
      {showAddModal && (
        <div className="modal-overlay" onClick={() => setShowAddModal(false)}>
          <div className="modal-content" onClick={(e) => e.stopPropagation()}>
            <h2 className="text-lg font-bold mb-4">添加持仓</h2>
            <div className="space-y-3">
              <div>
                <label className="text-xs text-text-muted mb-1 block">股票代码</label>
                <input
                  className="w-full bg-deep border border-border rounded-lg px-3 py-2 text-sm text-white focus:border-accent focus:outline-none"
                  placeholder="如 NVDA"
                  value={formSymbol}
                  onChange={(e) => setFormSymbol(e.target.value)}
                />
              </div>
              <div>
                <label className="text-xs text-text-muted mb-1 block">持股数量</label>
                <input
                  className="w-full bg-deep border border-border rounded-lg px-3 py-2 text-sm text-white focus:border-accent focus:outline-none"
                  type="number"
                  placeholder="100"
                  value={formShares}
                  onChange={(e) => setFormShares(e.target.value)}
                />
              </div>
              <div>
                <label className="text-xs text-text-muted mb-1 block">成本价 ($)</label>
                <input
                  className="w-full bg-deep border border-border rounded-lg px-3 py-2 text-sm text-white focus:border-accent focus:outline-none"
                  type="number"
                  step="0.01"
                  placeholder="0.00"
                  value={formCost}
                  onChange={(e) => setFormCost(e.target.value)}
                />
              </div>
            </div>
            <div className="flex justify-end gap-2 mt-5">
              <button
                className="px-4 py-2 rounded-lg border border-border text-text-dim text-sm hover:bg-card-hover transition-colors"
                onClick={() => setShowAddModal(false)}
              >
                取消
              </button>
              <button
                className="px-4 py-2 rounded-lg bg-accent text-white text-sm font-medium hover:bg-accent-dim transition-colors"
                onClick={handleAdd}
              >
                确认添加
              </button>
            </div>
          </div>
        </div>
      )}

      {/* Toast */}
      {toast && <div className="toast">{toast}</div>}
    </div>
  );
};

export default Portfolio;
