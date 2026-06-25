import React from 'react';
import TopNav from './TopNav';

interface LayoutProps {
  children: React.ReactNode;
}

const Layout: React.FC<LayoutProps> = ({ children }) => {
  return (
    <div className="min-h-screen bg-deep">
      {/* Ambient Glow Orbs */}
      <div className="glow-orb blue" />
      <div className="glow-orb green" />

      <TopNav />

      <main className="max-w-[1440px] mx-auto px-4 md:px-8 py-7 md:pb-12">
        {children}
      </main>

      {/* Footer Disclaimer */}
      <footer className="border-t border-border py-4 px-8 text-center">
        <p className="text-[11px] text-text-muted">
          ⚠️ 本系统仅供信息参考，不构成任何投资建议。数据存在 15 分钟延迟。
          投资有风险，入市需谨慎。· StockGuardian · 由 OpenClaw 驱动
        </p>
      </footer>
    </div>
  );
};

export default Layout;
