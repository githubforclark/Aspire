import React, { useState } from 'react';

const CreateCategoryModal = ({ isOpen, onClose, onCategoryCreated }) => {
    const [name, setName] = useState('');
    const [description, setDescription] = useState('');
    const [isLoading, setIsLoading] = useState(false);
    const [error, setError] = useState('');

    if (!isOpen) return null;

    const handleSubmit = async (e) => {
        e.preventDefault();
        setIsLoading(true);
        setError('');

        const formData = new FormData();
        formData.append('name', name);
        formData.append('description', description);

        try {
            const response = await fetch('/api/Aspire/CreateCategory/', {
                method: 'POST',
                body: formData,
            });

            if (!response.ok) {
                const errData = await response.json();
                throw new Error(errData.error || '创建失败');
            }

            const data = await response.json();
            onCategoryCreated(); // 通知父组件刷新列表
            handleClose();
        } catch (err) {
            setError(err.message);
        } finally {
            setIsLoading(false);
        }
    };

    const handleClose = () => {
        setName('');
        setDescription('');
        setError('');
        onClose();
    };

    return (
        <div className="modal-overlay" onClick={handleClose}>
            <div className="modal-content" style={{ maxWidth: '500px', height: 'auto' }} onClick={e => e.stopPropagation()}>
                <div className="modal-header">
                    <h2>创建新的数据类别</h2>
                    <button className="close-button" onClick={handleClose}>×</button>
                </div>
                <form onSubmit={handleSubmit} className="modal-form">
                    {error && <p className="error-message">{error}</p>}
                    <div className="input-group">
                        <label htmlFor="category-name">类别名称</label>
                        <input
                            id="category-name"
                            type="text"
                            value={name}
                            onChange={(e) => setName(e.target.value)}
                            required
                        />
                    </div>
                    <div className="input-group">
                        <label htmlFor="category-description">描述 (可选)</label>
                        <textarea
                            id="category-description"
                            value={description}
                            onChange={(e) => setDescription(e.target.value)}
                            rows="3"
                        />
                    </div>
                    <div className="modal-footer">
                        <button type="button" className="setting-button" onClick={handleClose}>取消</button>
                        <button type="submit" className="upload-btn" disabled={isLoading}>
                            {isLoading ? '创建中...' : '确认创建'}
                        </button>
                    </div>
                </form>
            </div>
        </div>
    );
};

export default CreateCategoryModal;