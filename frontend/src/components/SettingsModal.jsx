import React, { useState } from 'react';

const currentUser = {
    username: 'Clark',
    email: 'clark_y_zhengda@protonmail.com',
    avatar: 'https://i.pravatar.cc/150?u=clark'
};

const SettingsModal = ({ isOpen, onClose, theme, toggleTheme, onLogout }) => {
    const [activeTab, setActiveTab] = useState('account');

    if (!isOpen) {
        return null;
    }

    const renderContent = () => {
        // ... (内部逻辑不变)
        switch (activeTab) {
            case 'account':
                return (
                    <div className="settings-section">
                        <div className="setting-item">
                            <div className="setting-item-content">
                                <img src={currentUser.avatar} alt="User Avatar" className="setting-avatar"/>
                                <div>
                                    <span className="setting-item-title">{currentUser.username}</span>
                                    <span className="setting-item-subtitle">{currentUser.email}</span>
                                </div>
                            </div>
                            <button className="setting-button">管理</button>
                        </div>
                    </div>
                );
            case 'appearance':
                return (
                    <div className="settings-section">
                        <div className="setting-item">
                            <div className="setting-item-content">
                                <span className="setting-item-title">主题</span>
                                <span className="setting-item-subtitle">
                                    在“白昼”与“黑夜”模式间切换
                                </span>
                            </div>
                            <button className="setting-button" onClick={toggleTheme}>
                                切换为 {theme === 'dark' ? '白昼' : '黑夜'}
                            </button>
                        </div>
                    </div>
                );
            case 'logout':
                 return (
                    <div className="settings-section">
                        <div className="setting-item">
                            <div className="setting-item-content">
                                <span className="setting-item-title">登出</span>
                                <span className="setting-item-subtitle">
                                    结束当前会话并返回登录页面
                                </span>
                            </div>
                            <button className="setting-button danger" onClick={onLogout}>确认登出</button>
                        </div>
                    </div>
                );
            default:
                return null;
        }
    };

    return (
        // ✨ 使用全新的、专属的类名
        <div className="settings-modal-overlay" onClick={onClose}>
            <div className="settings-modal-content" onClick={e => e.stopPropagation()}>
                <div className="settings-modal-header">
                    <h2>设置</h2>
                    <button className="settings-modal-close-btn" onClick={onClose}>&times;</button>
                </div>
                <div className="settings-modal-body">
                    <nav className="settings-nav">
                        <a className={activeTab === 'account' ? 'active' : ''} onClick={() => setActiveTab('account')}>账户</a>
                        <a className={activeTab === 'appearance' ? 'active' : ''} onClick={() => setActiveTab('appearance')}>外观</a>
                        <a className={activeTab === 'logout' ? 'active' : ''} onClick={() => setActiveTab('logout')}>登出</a>
                    </nav>
                    <main className="settings-content">
                        {renderContent()}
                    </main>
                </div>
            </div>
        </div>
    );
};

export default SettingsModal;