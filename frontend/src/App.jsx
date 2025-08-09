import React, { useState, useEffect } from 'react';
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';

import Sidebar from './components/Sidebar';
import RealtimeInfo from './components/RealtimeInfo';
import Login from './components/Login';
import SettingsModal from './components/SettingsModal';
import KnowledgeWare from './components/KnowledgeWare'; // ✨ 1. 引入新组件
import StrategyWare from './components/StrategyWare'; // ✨ 1. 引入新指挥室

import './styles/sidebar.css';
import './styles/realtimeinfo.css';
import './styles/login.css';
import './styles/settings.css';
import './styles/knowledgeware.css'; // ✨ 2. 引入新样式
import './styles/createpagemodal.css'; // ✨ 引入新模态框的样式
import './styles/editcardmodal.css'; // ✨ 引入“熔炉”的专属宪法
import './styles/loadingcard.css'; // ✨ 引入“任务卡片”样式
import './styles/linkcard.css'; // ✨ 引入“信标”的专属宪法
import 'bootstrap-icons/font/bootstrap-icons.css';
import './styles/filecard.css'; // ✨ 引入“构件陈列柜”样式
import './styles/fileviewermodal.css'; // ✨ 引入“鉴赏室”样式
import './styles/quill-overrides.css'; // ✨ 启动“全局戒严法” ✨

const Placeholder = ({ title }) => <h1 style={{ padding: '40px', color: 'var(--theme-text)' }}>{title}</h1>;

function App() {
  // ✨ 核心升级 1：从 localStorage 读取初始登录状态 ✨
  // 我们不再默认是 false，而是去“记忆核心”里查找记录。
  // `localStorage.getItem('isAuthenticated') === 'true'` 会返回一个布尔值。
  const [isAuthenticated, setIsAuthenticated] = useState(
    () => localStorage.getItem('isAuthenticated') === 'true'
  );
  
  const [theme, setTheme] = useState(() => localStorage.getItem('theme') || 'dark');
  const [isSettingsOpen, setSettingsOpen] = useState(false);

  useEffect(() => {
    document.body.className = '';
    document.body.classList.add(`${theme}-theme`);
    localStorage.setItem('theme', theme);
  }, [theme]);

  const toggleTheme = () => {
    setTheme(prevTheme => prevTheme === 'dark' ? 'light' : 'dark');
  };

  const handleLoginSuccess = () => {
    // ✨ 核心升级 2：登录成功时，在“记忆核心”中刻下印记 ✨
    localStorage.setItem('isAuthenticated', 'true');
    setIsAuthenticated(true);
  };
  
  const handleLogout = () => {
    // ✨ 核心升级 3：登出时，从“记忆核心”中抹除印记 ✨
    localStorage.removeItem('isAuthenticated');
    setIsAuthenticated(false);
    // 关闭可能还开着的设置窗口
    setSettingsOpen(false);
  };
  
  const openSettings = () => setSettingsOpen(true);
  const closeSettings = () => setSettingsOpen(false);

  const MainLayoutWithProps = () => (
    <>
      <Sidebar onOpenSettings={openSettings} />
      <main className="content-area">
        <Routes>
          <Route path="/" element={<Navigate to="/realtimeinfo" replace />} />
          <Route path="/realtimeinfo" element={<RealtimeInfo />} />
          <Route path="/simulation" element={<Placeholder title="Simulation" />} />
          {/* ✨ 2. 部署新航线，替换旧的占位符 */}
          <Route path="/strategy" element={<StrategyWare />} />
          <Route path="/knowledgeware" element={<KnowledgeWare />} />
        </Routes>
      </main>
      <SettingsModal 
          isOpen={isSettingsOpen} 
          onClose={closeSettings}
          theme={theme}
          toggleTheme={toggleTheme}
          onLogout={handleLogout}
      />
    </>
  );

  return (
    <Router>
      <Routes>
        {isAuthenticated ? (
          <Route path="/*" element={<MainLayoutWithProps />} />
        ) : (
          <Route path="/*" element={<Login onLoginSuccess={handleLoginSuccess} />} />
        )}
      </Routes>
    </Router>
  );
}

export default App;