import React, { useState, useEffect } from 'react';
import ReactQuill from 'react-quill';
import { CustomToolbar } from './CustomToolbar';

const EditCardModal = ({ card, isOpen, onClose, onSave }) => {
    const [content, setContent] = useState('');

    useEffect(() => {
        if (card) {
            setContent(card.content || '');
        }
    }, [card]);

    if (!isOpen || !card) {
        return null;
    }

    const handleSave = () => {
        onSave(card.id, content);
    };

    return (
        <div className="modal-backdrop">
            <div className="edit-card-modal-content">
                <div className="modal-header">
                    <h2>编辑卡片内容</h2>
                    <button onClick={onClose} className="close-btn">&times;</button>
                </div>
                <div className="edit-card-modal-body">
                    <CustomToolbar />
                    <div className="quill-editor-container">
                        <ReactQuill
                            theme={null}
                            value={content}
                            onChange={setContent}
                            modules={{ toolbar: { container: '#toolbar-container' } }}
                            placeholder="开始书写你的思想碎片..."
                        />
                    </div>
                </div>
                <div className="modal-footer">
                    <button type="button" className="btn btn-secondary" onClick={onClose}>取消</button>
                    <button type="button" className="btn btn-primary" onClick={handleSave}>保存更改</button>
                </div>
            </div>
        </div>
    );
};

export default EditCardModal;
