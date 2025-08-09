import React, { useState, useEffect } from 'react';

const FileViewerModal = ({ file, isOpen, onClose }) => {
    const [textContent, setTextContent] = useState('');
    const [isLoadingText, setIsLoadingText] = useState(false);

    useEffect(() => {
        if (isOpen && file && file.type && file.type.startsWith('text/')) {
            setIsLoadingText(true);
            fetch(file.url)
                .then(response => response.text())
                .then(text => {
                    setTextContent(text);
                    setIsLoadingText(false);
                })
                .catch(err => {
                    console.error("Error fetching text content:", err);
                    setTextContent("无法加载文件内容。");
                    setIsLoadingText(false);
                });
        }
    }, [isOpen, file]);

    if (!isOpen || !file) {
        return null;
    }

    const renderContent = () => {
        const fileType = file.type || '';

        // 方案一：原生渲染 (图片, PDF, 纯文本)
        if (fileType.startsWith('image/')) {
            return <img src={file.url} alt={file.name} className="file-viewer-image" />;
        }
        if (fileType.includes('pdf')) {
            return <iframe src={file.url} title={file.name} className="file-viewer-iframe"></iframe>;
        }
        if (fileType.startsWith('text/')) {
            return (
                <div className="file-viewer-text-container">
                    {isLoadingText ? <p>加载中...</p> : <pre>{textContent}</pre>}
                </div>
            );
        }

        // 方案二：Office 文档的“智能环境判断”渲染策略
        const isOfficeDoc = fileType.includes('word') || 
                            fileType.includes('excel') || 
                            fileType.includes('spreadsheet') ||
                            fileType.includes('powerpoint') ||
                            fileType.includes('presentation');
        
        if (isOfficeDoc) {
            // ✨ 核心逻辑：判断当前是否处于本地开发环境
            const isLocalhost = window.location.hostname === 'localhost' || window.location.hostname === '127.0.0.1';

            if (isLocalhost) {
                // 在本地环境，执行“优雅降级”策略
                return (
                    <div className="file-viewer-unsupported">
                        <i className="bi bi-info-circle-fill"></i>
                        <p>Office 文档在线预览在生产环境中可用。</p>
                        <p>在本地开发时，请直接下载文件查看。</p>
                        <a href={file.url} download={file.name} className="btn btn-primary mt-3">
                           <i className="bi bi-download me-2"></i> 下载 {file.name}
                        </a>
                    </div>
                );
            } else {
                // 在生产环境，使用功能强大的微软在线预览
                const absoluteFileUrl = `${window.location.origin}${file.url}`;
                const viewerUrl = `https://view.officeapps.live.com/op/embed.aspx?src=${encodeURIComponent(absoluteFileUrl)}`;
                return <iframe src={viewerUrl} title={file.name} className="file-viewer-iframe" frameBorder="0"></iframe>;
            }
        }

        // 方案三：其他不支持的类型
        return (
            <div className="file-viewer-unsupported">
                <i className="bi bi-exclamation-triangle-fill"></i>
                <p>此文件类型不支持预览。</p>
                <a href={file.url} download={file.name} className="btn btn-primary">点击下载</a>
            </div>
        );
    };

    return (
        <div className="modal-backdrop">
            <div className="file-viewer-modal-content">
                <div className="modal-header">
                    <h2 title={file.name}>{file.name}</h2>
                    <button onClick={onClose} className="close-btn">&times;</button>
                </div>
                <div className="file-viewer-modal-body">
                    {renderContent()}
                </div>
            </div>
        </div>
    );
};

export default FileViewerModal;