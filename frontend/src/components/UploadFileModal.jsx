import React, { useState, useCallback } from 'react';
import { useDropzone } from 'react-dropzone';

// 一个辅助组件，用于显示单个文件的上传状态
const FileUploadItem = ({ file, onRemove }) => {
    return (
        <li className="file-preview-item">
            <span className="file-preview-name" title={file.name}>{file.name}</span>
            <button className="file-remove-btn" onClick={() => onRemove(file)}>×</button>
        </li>
    );
};

const UploadFileModal = ({ isOpen, onClose, category, onUploadComplete }) => {
    const [files, setFiles] = useState([]);
    const [isLoading, setIsLoading] = useState(false);
    const [error, setError] = useState('');

    const onDrop = useCallback(acceptedFiles => {
        // 防止重复添加
        setFiles(prev => {
            const newFiles = acceptedFiles.filter(
                newFile => !prev.some(existingFile => existingFile.name === newFile.name && existingFile.size === newFile.size)
            );
            return [...prev, ...newFiles];
        });
    }, []);

    const { getRootProps, getInputProps, isDragActive } = useDropzone({ onDrop, multiple: true });

    if (!isOpen) return null;

    const removeFile = (fileToRemove) => {
        setFiles(prev => prev.filter(file => file !== fileToRemove));
    };

    const handleUpload = async () => {
        if (files.length === 0) return;
        setIsLoading(true);
        setError('');

        // 我们将使用 Promise.allSettled 来处理所有上传，即使其中一些失败了
        const uploadPromises = files.map(file => {
            const formData = new FormData();
            formData.append('file', file);
            formData.append('category_id', category.id);
            return fetch('/api/Aspire/UploadFile/', {
                method: 'POST',
                body: formData,
            }).then(response => {
                if (!response.ok) {
                    // 如果请求失败，我们尝试解析错误信息并抛出
                    return response.json().then(err => Promise.reject(err));
                }
                return response.json();
            });
        });
        
        try {
            const results = await Promise.allSettled(uploadPromises);
            const failedUploads = results.filter(res => res.status === 'rejected');

            if (failedUploads.length > 0) {
                 // 提取第一个错误信息进行显示
                const firstError = failedUploads[0].reason;
                throw new Error(firstError.error || `${failedUploads.length} 个文件上传失败`);
            }
            
            // 如果所有或部分文件上传成功，都执行完成回调
            onUploadComplete();
            handleClose();
        } catch(err) {
            setError(err.message);
        } finally {
            setIsLoading(false);
        }
    };

    const handleClose = () => {
        setFiles([]);
        setError('');
        onClose();
    };

    return (
        <div className="modal-overlay" onClick={handleClose}>
            <div className="modal-content" style={{ maxWidth: '600px', height: 'auto' }} onClick={e => e.stopPropagation()}>
                <div className="modal-header">
                    <h2>上传文件到 "{category.name}"</h2>
                    <button className="close-button" onClick={handleClose}>×</button>
                </div>
                <div className="modal-form">
                    {error && <p className="error-message">{error}</p>}
                    <div {...getRootProps()} className={`dropzone ${isDragActive ? 'active' : ''}`}>
                        <input {...getInputProps()} />
                        <p>拖拽文件到此处，或点击选择文件</p>
                        <small>支持 PDF, DOCX, XLSX, TXT, CSV 等格式</small>
                    </div>
                    {files.length > 0 && (
                        <ul className="file-preview-list">
                            {files.map((file, index) => (
                                <FileUploadItem key={index} file={file} onRemove={removeFile} />
                            ))}
                        </ul>
                    )}
                    <div className="modal-footer">
                        <button type="button" className="setting-button" onClick={handleClose}>取消</button>
                        <button type="button" className="upload-btn" onClick={handleUpload} disabled={isLoading || files.length === 0}>
                            {isLoading ? `上传中... (${files.length})` : `上传 ${files.length} 个文件`}
                        </button>
                    </div>
                </div>
            </div>
        </div>
    );
};

export default UploadFileModal;