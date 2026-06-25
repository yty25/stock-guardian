import React, { useState, useEffect, useCallback } from 'react';
import {
  getAlertRules,
  createAlertRule,
  deleteAlertRule,
  toggleAlertRule,
} from '../services/api';
import type { AlertRule } from '../services/api';
import AlertRuleCard, { AlertRuleCardSkeleton } from '../components/AlertRuleCard';

const Alerts: React.FC = () => {
  const [rules, setRules] = useState<AlertRule[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [showModal, setShowModal] = useState(false);
  const [toast, setToast] = useState<string | null>(null);

  // New rule form
  const [newSymbol, setNewSymbol] = useState('');
  const [newType, setNewType] = useState<AlertRule['type']>('price');
  const [newCondition, setNewCondition] = useState('below');
  const [newThreshold, setNewThreshold] = useState('');
  const [newMessage, setNewMessage] = useState('');

  const showToastMsg = (msg: string) => {
    setToast(msg);
    setTimeout(() => setToast(null), 3000);
  };

  const fetchRules = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const data = await getAlertRules();
      setRules(data);
    } catch {
      // Mock
      setRules([
        { id: '1', symbol: 'NVDA', type: 'price', condition: 'below', threshold: 135, currentValue: 199.20, status: 'active', message: '跌破关键支撑位', createdAt: new Date().toISOString() },
        { id: '2', symbol: 'MU', type: 'percent', condition: 'percent_up', threshold: 5, currentValue: -1.19, status: 'active', message: '单日涨幅超5%', createdAt: new Date().toISOString() },
        { id: '3', symbol: 'SPCX', type: 'news', condition: 'any', threshold: 0, status: 'active', message: '任何政策相关新闻', createdAt: new Date().toISOString() },
      ]);
    }
    setLoading(false);
  }, []);

  useEffect(() => {
    fetchRules();
  }, [fetchRules]);

  const handleToggle = async (id: number | string, nextStatus: 'active' | 'disabled') => {
    try {
      await toggleAlertRule(id, nextStatus);
      setRules((prev) =>
        prev.map((r) => (r.id === id ? { ...r, status: nextStatus } : r))
      );
      showToastMsg(nextStatus === 'active' ? '告警已启用' : '告警已暂停');
    } catch {
      showToastMsg('操作失败');
    }
  };

  const handleDelete = async (id: number | string) => {
    try {
      await deleteAlertRule(id);
      setRules((prev) => prev.filter((r) => r.id !== id));
      showToastMsg('告警已删除');
    } catch {
      showToastMsg('删除失败');
    }
  };

  const handleCreate = async () => {
    if (!newSymbol || !newThreshold) return;
    try {
      await createAlertRule({
        symbol: newSymbol.toUpperCase(),
        type: newType,
        condition: newCondition,
        threshold: Number(newThreshold),
        message: newMessage || `${newSymbol} 告警`,
      });
      showToastMsg('告警规则已创建');
      setShowModal(false);
      resetForm();
      fetchRules();
    } catch {
      showToastMsg('创建失败');
    }
  };

  const resetForm = () => {
    setNewSymbol('');
    setNewType('price');
    setNewCondition('below');
    setNewThreshold('');
    setNewMessage('');
  };

  // Stats
  const activeCount = rules.filter((r) => r.status === 'active').length;
  const triggeredCount = rules.filter((r) => r.status === 'triggered').length;

  return (
    <div>
      <div className="flex items-center justify-between mb-6">
        <div>
          <h1 className="text-[22px] font-bold tracking-[-0.3px]">告警管理</h1>
          <p className="text-[13px] text-text-muted mt-0.5">
            {activeCount} 个活跃 · {triggeredCount} 个已触发
          </p>
        </div>
        <button
          className="px-4 py-2 rounded-lg bg-accent text-white text-sm font-medium hover:bg-accent-dim transition-colors"
          onClick={() => setShowModal(true)}
        >
          + 新建告警
        </button>
      </div>

      {/* Alert List */}
      <div className="bg-card border border-border rounded-2xl divide-y divide-border overflow-hidden">
        {loading ? (
          <div className="p-4 space-y-2">
            {[1, 2, 3].map((i) => (
              <AlertRuleCardSkeleton key={i} />
            ))}
          </div>
        ) : rules.length === 0 ? (
          <div className="p-8 text-center text-text-muted text-sm">
            暂无告警规则
            <br />
            <button
              className="mt-3 text-accent font-medium hover:text-blue-300"
              onClick={() => setShowModal(true)}
            >
              + 创建第一条告警
            </button>
          </div>
        ) : (
          rules.map((rule) => (
            <AlertRuleCard
              key={rule.id}
              rule={rule}
              onToggle={handleToggle}
              onDelete={handleDelete}
            />
          ))
        )}
      </div>

      {/* Error */}
      {error && (
        <div className="mt-4 p-3 rounded-lg bg-loss/5 border border-loss/10 text-loss text-sm">
          {error}
        </div>
      )}

      {/* Create Modal */}
      {showModal && (
        <div className="modal-overlay" onClick={() => setShowModal(false)}>
          <div className="modal-content !max-w-md" onClick={(e) => e.stopPropagation()}>
            <h2 className="text-lg font-bold mb-4">新建告警规则</h2>
            <div className="space-y-3">
              {/* Symbol */}
              <div>
                <label className="text-xs text-text-muted mb-1 block">股票代码</label>
                <input
                  className="w-full bg-deep border border-border rounded-lg px-3 py-2 text-sm text-white focus:border-accent focus:outline-none"
                  placeholder="如 NVDA"
                  value={newSymbol}
                  onChange={(e) => setNewSymbol(e.target.value)}
                />
              </div>

              {/* Type */}
              <div>
                <label className="text-xs text-text-muted mb-1 block">告警类型</label>
                <select
                  className="w-full bg-deep border border-border rounded-lg px-3 py-2 text-sm text-white focus:border-accent focus:outline-none"
                  value={newType}
                  onChange={(e) => setNewType(e.target.value as AlertRule['type'])}
                >
                  <option value="price">价格告警</option>
                  <option value="percent">涨跌告警</option>
                  <option value="volume">成交量告警</option>
                  <option value="news">新闻告警</option>
                </select>
              </div>

              {/* Condition */}
              <div>
                <label className="text-xs text-text-muted mb-1 block">触发条件</label>
                <select
                  className="w-full bg-deep border border-border rounded-lg px-3 py-2 text-sm text-white focus:border-accent focus:outline-none"
                  value={newCondition}
                  onChange={(e) => setNewCondition(e.target.value)}
                >
                  <option value="above">涨破</option>
                  <option value="below">跌破</option>
                  <option value="percent_up">涨幅超过</option>
                  <option value="percent_down">跌幅超过</option>
                  <option value="volume_spike">成交量激增</option>
                </select>
              </div>

              {/* Threshold */}
              <div>
                <label className="text-xs text-text-muted mb-1 block">阈值 ($)</label>
                <input
                  className="w-full bg-deep border border-border rounded-lg px-3 py-2 text-sm text-white focus:border-accent focus:outline-none"
                  type="number"
                  step="0.01"
                  placeholder="0.00"
                  value={newThreshold}
                  onChange={(e) => setNewThreshold(e.target.value)}
                />
              </div>

              {/* Message */}
              <div>
                <label className="text-xs text-text-muted mb-1 block">备注信息</label>
                <input
                  className="w-full bg-deep border border-border rounded-lg px-3 py-2 text-sm text-white focus:border-accent focus:outline-none"
                  placeholder="触发时发送的提示信息"
                  value={newMessage}
                  onChange={(e) => setNewMessage(e.target.value)}
                />
              </div>
            </div>

            <div className="flex justify-end gap-2 mt-5">
              <button
                className="px-4 py-2 rounded-lg border border-border text-text-dim text-sm hover:bg-card-hover transition-colors"
                onClick={() => {
                  setShowModal(false);
                  resetForm();
                }}
              >
                取消
              </button>
              <button
                className="px-4 py-2 rounded-lg bg-accent text-white text-sm font-medium hover:bg-accent-dim transition-colors"
                onClick={handleCreate}
              >
                创建告警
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

export default Alerts;
