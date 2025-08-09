import React, { useState, useEffect } from 'react';

const CreatePageModal = ({ isOpen, onClose, onSubmit, parentTitle, isSubmitting }) => {
    const [title, setTitle] = useState('');

    useEffect(() => {
        if (isOpen) {
            setTitle('');
        }
    }, [isOpen]);

    if (!isOpen) {
        return null;
    }

    const handleSubmit = (e) => {
        e.preventDefault();
        // 阻止在提交过程中重复提交
        if (title.trim() && !isSubmitting) {
            onSubmit(title.trim());
        }
    };

    return (
        <div className="modal-backdrop" onClick={isSubmitting ? undefined : onClose}>
            <div className="modal-content" onClick={e => e.stopPropagation()}>
                <div className="modal-header">
                    <h2>{parentTitle ? `在 "${parentTitle}" 下创建` : '创建新卷宗'}</h2>
                    <button onClick={onClose} className="close-btn" disabled={isSubmitting}>&times;</button>
                </div>
                <form onSubmit={handleSubmit}>
                    <div className="modal-body">
                        <div className="form-group">
                            <label htmlFor="pageTitle">卷宗标题</label>
                            <input
                                type="text"
                                id="pageTitle"
                                value={title}
                                onChange={(e) => setTitle(e.target.value)}
                                placeholder="为您的思想赋予一个标题"
                                required
                                autoFocus
                                disabled={isSubmitting}
                            />
                        </div>
                    </div>
                    <div className="modal-footer">
                        <button type="button" className="btn btn-secondary" onClick={onClose} disabled={isSubmitting}>
                            取消
                        </button>
                        <button type="submit" className="btn btn-primary" disabled={!title.trim() || isSubmitting}>
                            {isSubmitting ? '正在创建...' : '创建卷宗'}
                        </button>
                    </div>
                </form>
            </div>
        </div>
    );
};

export default CreatePageModal;