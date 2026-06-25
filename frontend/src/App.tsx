import React, { Suspense, lazy } from 'react';
import { BrowserRouter, Routes, Route } from 'react-router-dom';
import Layout from './components/Layout';
import Dashboard from './pages/Dashboard';

// Lazy-load pages for better performance
const Portfolio = lazy(() => import('./pages/Portfolio'));
const NewsFeed = lazy(() => import('./pages/NewsFeed'));
const Alerts = lazy(() => import('./pages/Alerts'));
const Reports = lazy(() => import('./pages/Reports'));

// Loading fallback
const PageLoader: React.FC = () => (
  <div className="flex items-center justify-center h-64">
    <div className="flex flex-col items-center gap-3">
      <div className="w-8 h-8 border-2 border-accent border-t-transparent rounded-full animate-spin" />
      <span className="text-sm text-text-muted">加载中...</span>
    </div>
  </div>
);

const App: React.FC = () => {
  return (
    <BrowserRouter>
      <Layout>
        <Suspense fallback={<PageLoader />}>
          <Routes>
            <Route path="/" element={<Dashboard />} />
            <Route path="/portfolio" element={<Portfolio />} />
            <Route path="/news" element={<NewsFeed />} />
            <Route path="/alerts" element={<Alerts />} />
            <Route path="/reports" element={<Reports />} />
            {/* 404 */}
            <Route
              path="*"
              element={
                <div className="flex flex-col items-center justify-center h-64 text-center">
                  <div className="text-4xl mb-4">🔭</div>
                  <h2 className="text-xl font-bold mb-2">页面未找到</h2>
                  <p className="text-text-muted text-sm">你寻找的页面不存在或已被移除</p>
                </div>
              }
            />
          </Routes>
        </Suspense>
      </Layout>
    </BrowserRouter>
  );
};

export default App;
