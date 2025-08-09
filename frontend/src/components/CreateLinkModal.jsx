import React, { useState } from 'react';
import './../styles/createlinkmodal.css';

const CreateLinkModal = ({ isOpen, onClose, onSubmit, isSubmitting }) => {
    const [url, setUrl] = useState('');

    if (!isOpen) return null;

    const handleSubmit = (e) => {
        e.preventDefault();
        if (url.trim()) {
            onSubmit(url.trim());
        }
    };

    return (
        <div className="modal-backdrop">
            <div className="modal-content createlink-modal">
                <form onSubmit={handleSubmit}>
                    <div className="modal-header">
                        <h2>收藏一个新链接</h2>
                        <button type="button" onClick={onClose} className="close-btn" disabled={isSubmitting}>&times;</button>
                    </div>
                    <div className="modal-body">
                        <label htmlFor="link-url-input">链接地址</label>
                        <input
                            id="link-url-input"
                            type="text"
                            value={url}
                            onChange={(e) => setUrl(e.target.value)}
                            placeholder="https://example.com"
                            autoFocus
                            required
                        />
                    </div>
                    <div className="modal-footer">
                        <button type="button" className="btn btn-secondary" onClick={onClose} disabled={isSubmitting}>取消</button>
                        <button type="submit" className="btn btn-primary" disabled={isSubmitting || !url.trim()}>
                            {isSubmitting ? '处理中...' : '创建链接卡片'}
                        </button>
                    </div>
                </form>
            </div>
        </div>
    );
};

export default CreateLinkModal;