import React from 'react';

// ✨ 新增：一个更强大的“内容为空”检查器
const isContentEmpty = (htmlString) => {
    if (!htmlString) return true;
    const tempDiv = document.createElement('div');
    tempDiv.innerHTML = htmlString;
    return tempDiv.textContent.trim().length === 0;
};

// ✨ “原子”被极大简化，现在只负责展示
const TextCard = ({ card, onEdit, onDelete }) => {
    return (
        // 我们不再需要区分 view 和 editing 状态
        <div className="knowledge-card">
            {/* ✨ 交互按钮现在并排出现 */}
            <div className="card-actions-overlay">
                <button className="card-action-btn" onClick={(e) => { e.stopPropagation(); onEdit(card); }} title="编辑卡片">
                    <i className="bi bi-pencil-fill"></i>
                </button>
                <button className="card-action-btn danger" onClick={(e) => { e.stopPropagation(); onDelete(card.id); }} title="删除卡片">
                    <i className="bi bi-trash-fill"></i>
                </button>
            </div>
            <div
                className="card-view-content ql-editor"
                dangerouslySetInnerHTML={{ __html: isContentEmpty(card.content) ? '<p class="placeholder-text">空空如也...</p>' : card.content }}
            />
        </div>
    );
};

export default TextCard;