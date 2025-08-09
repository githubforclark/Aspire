import React from 'react';

const LoadingCard = ({ url }) => {
    let domain = '解析中...';
    try {
        domain = new URL(url).hostname;
    } catch (e) {
        // 如果 URL 格式不完整，也优雅处理
        domain = url;
    }

    return (
        <div className="knowledge-card loading-card">
            <div className="loading-spinner"></div>
            <div className="loading-content">
                <div className="loading-title">正在解析链接...</div>
                <div className="loading-url">{domain}</div>
            </div>
        </div>
    );
};

export default LoadingCard;