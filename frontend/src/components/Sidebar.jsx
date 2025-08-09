import React from 'react';
import { NavLink } from 'react-router-dom';

// ... (navStructure array remains the same) ...
const navStructure = [
    { name: 'Simulation', path: '/simulation', icon: 'M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm-1 14H9v-2h2v2zm0-4H9v-2h2v2zm0-4H9V6h2v2zm4 8h-2v-2h2v2zm0-4h-2v-2h2v2zm0-4h-2V6h2v2z' },
    // ✨ 核心修正：将 name 从 "Strategy" 修改为 "策略集"，以匹配我们的新设计
    { name: '策略集', path: '/strategy', icon: 'M14.5 10.5C14.5 9.67 13.83 9 13 9H11V7h2c.55 0 1-.45 1-1s-.45-1-1-1h-2V3h2c.55 0 1-.45 1-1s-.45-1-1-1H11c-1.1 0-2 .9-2 2v2c0 1.1.9 2 2 2h2v2H9c-.55 0-1 .45-1 1s.45 1 1 1h2v2H9c-.55 0-1 .45-1 1s.45 1 1 1h2c1.1 0 2-.9 2-2v-2c0-1.1-.9-2-2-2zM5 21c1.1 0 2-.9 2-2v-2H5c-1.1 0-2 .9-2 2s.9 2 2 2zM3 7c0-1.1.9-2 2-2h2v2H5c-1.1 0-2 .9-2 2v2H1V9c0-1.1.9-2 2-2zm18 12c1.1 0 2-.9 2-2v-2h-2v2c0 1.1.9 2 2 2zm-2-8h2v-2c0-1.1-.9-2-2-2s-2 .9-2 2v2h2zm-4 8c1.1 0 2-.9 2-2v-2h-2v2c0 1.1.9 2 2 2z' },
    // ✨ 核心修正：将 name 从 "Knowledge" 修改为 "知识库"
    { name: '知识库', path: '/knowledgeware', icon: 'M4 6H2v14c0 1.1.9 2 2 2h14v-2H4V6zm16-4H8c-1.1 0-2 .9-2 2v12c0 1.1.9 2 2 2h12c1.1 0 2-.9 2-2V4c0-1.1-.9-2-2-2zM12 14H8v-2h4v2zm4-4H8V8h8v2zm0-4H8V4h8v2z' },
     // ✨ 核心修正：将 name 从 "RealtimeInfo" 修改为 "实时信息库"
    { name: '实时信息库', path: '/realtimeinfo', icon: 'M20 4H4c-1.1 0-2 .9-2 2v12c0 1.1.9 2 2 2h16c1.1 0 2-.9 2-2V6c0-1.1-.9-2-2-2zM8 16H6v-2h2v2zm0-4H6v-2h2v2zm0-4H6V6h2v2zm10 8h-8v-2h8v2zm0-4h-8v-2h8v2zm0-4h-8V6h8v2z' },
];

const currentUser = { username: 'Clark', avatar: 'https://i.pravatar.cc/150?u=clark' };

// ✨ Sidebar 现在接收 props 来控制主题 ✨
const Sidebar = ({ onOpenSettings }) => {
    const [isCollapsed, setIsCollapsed] = React.useState(false);

    const toggleSidebar = () => {
        setIsCollapsed(!isCollapsed);
    };

    return (
        <nav className={`sidebar ${isCollapsed ? 'collapsed' : ''}`}>
             <div className="sidebar-header">
                <span className="sidebar-title">Aspire</span>
                <button onClick={toggleSidebar} className="toggle-btn" aria-label="Toggle Sidebar">
                    <svg xmlns="http://www.w3.org/2000/svg" height="24" viewBox="0 -960 960 960" width="24" fill="currentColor"><path d="M400-80 0-480l400-400 56 57-343 343 343 343-56 57Z"/></svg>
                </button>
            </div>
            <div className="nav-menu">
                {navStructure.map((item) => (
                    <NavLink to={item.path} key={item.name} className="nav-item" title={item.name}>
                        <span className="nav-icon">
                           <svg xmlns="http://www.w3.org/2000/svg" height="24px" viewBox="0 0 24 24" width="24px" fill="currentColor"><path d="M0 0h24v24H0V0z" fill="none"/><path d={item.icon}/></svg>
                        </span>
                        <span className="nav-text">{item.name}</span>
                    </NavLink>
                ))}
            </div>
            
            <div className="sidebar-footer" onClick={onOpenSettings}>
                <img src={currentUser.avatar} alt="User Avatar" className="footer-avatar" />
                <span className="footer-username">{currentUser.username}</span>
            </div>
        </nav>
    );
};

export default Sidebar;