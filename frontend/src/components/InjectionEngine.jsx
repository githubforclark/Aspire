import React, { useState } from 'react';
import './../styles/injectionengine.css'; // ✨ 关键修正：引入“注入引擎”的专属宪法

// ✨ “注入引擎”现在被赋予了全新的形态与使命
const InjectionEngine = ({ onAddCard, fileInputRef, onFileSelected }) => {
    const [isMenuOpen, setMenuOpen] = useState(false);

    const handleMenuClick = (cardType) => {
        onAddCard(cardType);
        setMenuOpen(false);
    };

    return (
        <div className="injection-engine-container">
            {/* 这是那个唯一的、位于顶部的“+”按钮 */}
            <div className="main-add-button-wrapper">
                <button 
                    className={`main-add-button ${isMenuOpen ? 'open' : ''}`}
                    onClick={() => setMenuOpen(!isMenuOpen)}
                    title="注入新知识"
                >
                    <i className="bi bi-plus-lg"></i>
                </button>

                {/* 这是当按钮被点击时，向右展开的菜单 */}
                {isMenuOpen && (
                    <div className="main-add-menu">
                        <button onClick={() => handleMenuClick('text')} title="创建笔记">
                            <i className="bi bi-pencil-square"></i>
                            <span>笔记</span>
                        </button>
                        <button onClick={() => handleMenuClick('link')} title="收藏链接">
                             <i className="bi bi-link-45deg"></i>
                            <span>链接</span>
                        </button>
                        <button onClick={() => handleMenuClick('file')} title="上传文件">
                            <i className="bi bi-file-earmark-arrow-up"></i>
                            <span>文件</span>
                        </button>
                    </div>
                )}
            </div>

            {/* 文件上传所需的隐藏 input 元素，现在由注入引擎管理 */}
            <input 
                type="file" 
                ref={fileInputRef} 
                onChange={onFileSelected}
                style={{ display: 'none' }} 
            />
        </div>
    );
};

export default InjectionEngine;