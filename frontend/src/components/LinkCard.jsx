import React from 'react';

const LinkCard = ({ card, onDelete }) => {
    let data = {};
    try {
        data = JSON.parse(card.content);
    } catch (e) {
        console.error("无法解析链接卡片内容:", e);
        return (
            <div className="knowledge-card link-card broken-card">
                <div className="card-actions-overlay">
                    <button className="card-action-btn danger" onClick={(e) => { e.stopPropagation(); onDelete(card.id); }} title="删除卡片">
                        <i className="bi bi-trash-fill"></i>
                    </button>
                </div>
                <p>链接数据损坏</p>
                <small>{card.content}</small>
            </div>
        );
    }

    const { url, title, description, image_url, favicon_url, source_name } = data;

    const handleCardClick = () => {
        window.open(url, '_blank', 'noopener,noreferrer');
    };

    return (
        <div className="knowledge-card link-card" onClick={handleCardClick} title={`${title}\n${url}`}>
            <div className="card-actions-overlay">
                 <button className="card-action-btn danger" onClick={(e) => { e.stopPropagation(); onDelete(card.id); }} title="删除卡片">
                    <i className="bi bi-trash-fill"></i>
                </button>
            </div>
            
            {image_url && (
                <div className="link-card-image" style={{ backgroundImage: `url(${image_url})` }}></div>
            )}

            <div className="link-card-content">
                {/* ✨ 核心修正：添加 title 属性，以便鼠标悬浮时显示完整标题 */}
                <h3 className="link-card-title" title={title || '无标题'}>
                    {title || '无标题'}
                </h3>
                {description && (
                    <p className="link-card-description">{description}</p>
                )}
                <div className="link-card-source">
                    {favicon_url && <img src={favicon_url} alt="" className="link-card-favicon" onError={(e) => e.target.style.display='none'} />}
                    <span>{source_name || url}</span>
                </div>
            </div>
        </div>
    );
};

export default LinkCard;