import React from 'react';

// ... (helper functions formatFileSize and getFileAppearance remain the same)
const formatFileSize = (bytes) => {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB', 'TB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
};

const getFileAppearance = (mimeType) => {
    if (!mimeType) return { icon: 'bi-file-earmark-binary', color: '#6c757d' };
    if (mimeType.startsWith('image/')) return { icon: 'bi-file-earmark-image', color: '#1d6efd' };
    if (mimeType.includes('pdf')) return { icon: 'bi-file-earmark-pdf-fill', color: '#dc3545' };
    if (mimeType.includes('word')) return { icon: 'bi-file-earmark-word-fill', color: '#0d6efd' };
    if (mimeType.includes('spreadsheet') || mimeType.includes('excel')) return { icon: 'bi-file-earmark-excel-fill', color: '#198754' };
    if (mimeType.includes('presentation') || mimeType.includes('powerpoint')) return { icon: 'bi-file-earmark-slides-fill', color: '#d64d26' };
    if (mimeType.startsWith('text/')) return { icon: 'bi-file-earmark-text-fill', color: '#6c757d' };
    return { icon: 'bi-file-earmark-binary', color: '#6c757d' };
};

const FileCard = ({ card, onDelete, onPreview }) => { 
    let fileMeta = {};
    try {
        fileMeta = JSON.parse(card.content);
    } catch (e) {
        return <div className="knowledge-card file-card broken-card"><p>文件数据损坏</p></div>;
    }
    
    // Using your corrected path logic
    const apiFileMeta = {
        ...fileMeta,
        url: `/api/Aspire/${fileMeta.url}`
    };

    const { icon, color } = getFileAppearance(apiFileMeta.type);
    
    const isOfficeDoc = apiFileMeta.type && (
        apiFileMeta.type.includes('word') ||
        apiFileMeta.type.includes('spreadsheet') ||
        apiFileMeta.type.includes('excel') ||
        apiFileMeta.type.includes('presentation') ||
        apiFileMeta.type.includes('powerpoint')
    );
    
    // ✨ 核心修正：将 isOfficeDoc 加入到 isPreviewable 的最终裁决中
    const isPreviewable = apiFileMeta.type && (
        apiFileMeta.type.startsWith('image/') ||
        apiFileMeta.type.includes('pdf') ||
        apiFileMeta.type.startsWith('text/') ||
        isOfficeDoc // 授权 Office 文档拥有预览能力
    );

    const handlePreviewClick = (e) => {
        e.stopPropagation();
        if (isPreviewable) {
            onPreview(apiFileMeta);
        }
    };

    return (
        <div className={`knowledge-card file-card ${isPreviewable ? 'previewable' : ''}`} onClick={handlePreviewClick}>
            <div className="card-actions-overlay">
                {isPreviewable && (
                    <button className="card-action-btn" title="预览" onClick={handlePreviewClick}>
                        <i className="bi bi-eye-fill"></i>
                    </button>
                )}
                <a href={apiFileMeta.url} download={apiFileMeta.name} className="card-action-btn" title="下载" onClick={(e) => e.stopPropagation()}>
                    <i className="bi bi-download"></i>
                </a>
                <button className="card-action-btn danger" onClick={(e) => { e.stopPropagation(); onDelete(card.id); }} title="删除卡片">
                    <i className="bi bi-trash-fill"></i>
                </button>
            </div>

            <div className="file-card-icon-container" style={{ backgroundColor: color }}>
                <i className={`bi ${icon}`}></i>
            </div>
            <div className="file-card-info">
                <p className="file-card-name" title={apiFileMeta.name}>{apiFileMeta.name}</p>
                <span className="file-card-meta">{formatFileSize(apiFileMeta.size)}</span>
            </div>
        </div>
    );
};

export default FileCard;