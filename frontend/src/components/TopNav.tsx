import React from 'react';
import { Link, useLocation } from 'react-router-dom';

interface NavItem {
  label: string;
  path: string;
  badge?: number;
}

const navItems: NavItem[] = [
  { label: '总览', path: '/' },
  { label: '持仓', path: '/portfolio' },
  { label: '情报', path: '/news' },
  { label: '告警', path: '/alerts', badge: 2 },
  { label: '报告', path: '/reports' },
];

interface TopNavProps {
  marketStatus?: 'open' | 'closed' | 'pre-market' | 'after-hours';
}

const marketStatusConfig: Record<string, { label: string; className: string }> = {
  open: { label: '美股交易中', className: 'market-pill' },
  closed: { label: '美股已收盘', className: 'market-pill closed' },
  'pre-market': { label: '盘前交易', className: 'market-pill pre' },
  'after-hours': { label: '盘后交易', className: 'market-pill pre' },
};

const TopNav: React.FC<TopNavProps> = ({ marketStatus = 'open' }) => {
  const location = useLocation();
  const statusCfg = marketStatusConfig[marketStatus] ?? marketStatusConfig.open;

  return (
    <nav className="flex items-center h-14 px-6 bg-deep/85 backdrop-blur-[20px] border-b border-border sticky top-0 z-50 gap-6">
      {/* Brand */}
      <Link to="/" className="flex items-center gap-2.5 no-underline">
        <div className="w-6 h-6 rounded-md bg-gradient-to-br from-accent to-indigo-400 shadow-[0_0_16px_rgba(59,130,246,0.4)]" />
        <span className="font-bold text-[17px] tracking-[-0.3px] text-white">
          StockGuardian
        </span>
      </Link>

      {/* Nav Links - Desktop */}
      <div className="hidden md:flex gap-0.5 ml-8">
        {navItems.map((item) => {
          const isActive = location.pathname === item.path;
          return (
            <Link
              key={item.path}
              to={item.path}
              className={`tn-link ${isActive ? 'active' : ''}`}
            >
              {item.label}
              {item.badge != null && (
                <span className="ml-1.5 bg-loss text-white text-[10px] font-bold px-1.5 py-px rounded-lg">
                  {item.badge}
                </span>
              )}
            </Link>
          );
        })}
      </div>

      {/* Mobile Nav - simplified */}
      <div className="flex md:hidden gap-1 ml-4 overflow-x-auto">
        {navItems.map((item) => {
          const isActive = location.pathname === item.path;
          return (
            <Link
              key={item.path}
              to={item.path}
              className={`text-xs px-3 py-1.5 rounded-md font-medium whitespace-nowrap ${
                isActive
                  ? 'bg-accent/10 text-accent'
                  : 'text-text-muted'
              }`}
            >
              {item.label}
            </Link>
          );
        })}
      </div>

      {/* Right Side */}
      <div className="ml-auto flex items-center gap-4">
        <div className={statusCfg.className}>
          <span className="mp-dot" />
          {statusCfg.label}
        </div>
      </div>
    </nav>
  );
};

export default TopNav;
