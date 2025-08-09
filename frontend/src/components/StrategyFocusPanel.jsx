import React, { useState, useEffect } from 'react';
import './../styles/focuspanel.css';

const StrategyFocusPanel = ({ node, nodeTypes, onSave, onClose }) => {
    const [content, setContent] = useState('');
    const [selectedTypeId, setSelectedTypeId] = useState('');
    const [importance, setImportance] = useState(2); // ✨ 新状态：重要度
    const [probability, setProbability] = useState(1);  // ✨ 新状态：概率，默认为1
    const [activeTab, setActiveTab] = useState('content');

    // ✨ 重要度选项的定义
    const importanceLevels = [
        { id: 1, label: '低' },
        { id: 2, label: '中' },
        { id: 3, label: '高' },
        { id: 4, label: '关键' },
    ];

    useEffect(() => {
        if (node) {
            setContent(node.data.label);
            setImportance(node.data.importance);
            setProbability(node.data.probability);
            const currentNodeType = nodeTypes.find(t => t.name === node.data.node_type);
            if (currentNodeType) {
                setSelectedTypeId(currentNodeType.id);
            }
        }
    }, [node, nodeTypes]);

    if (!node) return null;

    const handleSubmit = (e) => {
        e.preventDefault();
        onSave(node.id, {
            content: content,
            node_type_id: parseInt(selectedTypeId, 10),
            importance: importance,
            probability: parseFloat(probability),
        });
    };

    return (
        <div className="focus-panel-backdrop" onClick={onClose}>
            <div className="focus-panel" onClick={e => e.stopPropagation()}>
                <div className="panel-header">
                    <h3>编辑节点</h3>
                    <button type="button" onClick={onClose} className="close-btn">&times;</button>
                </div>

                {/* ✨ 核心升级：引入标签页导航 */}
                <div className="panel-tabs">
                    <button 
                        className={`tab-btn ${activeTab === 'content' ? 'active' : ''}`}
                        onClick={() => setActiveTab('content')}
                    >
                        节点内容
                    </button>
                    <button 
                        className={`tab-btn ${activeTab === 'knowledge' ? 'active' : ''}`}
                        onClick={() => setActiveTab('knowledge')}
                    >
                        知识链接
                    </button>
                </div>

                <form onSubmit={handleSubmit} className="panel-form">
                    <div className="panel-body">
                        {/* 根据激活的标签页，渲染不同的内容 */}
                        {activeTab === 'content' ? (
                            <>
                                <div className="form-group">
                                    <label htmlFor="node-content">内容</label>
                                    <textarea id="node-content" value={content} onChange={e => setContent(e.target.value)} rows="6" />
                                </div>
                                <div className="form-group">
                                    <label htmlFor="node-type">类型</label>
                                    <select id="node-type" value={selectedTypeId} onChange={e => setSelectedTypeId(e.target.value)}>
                                        {nodeTypes.map(type => (
                                            <option key={type.id} value={type.id}>{type.name}</option>
                                        ))}
                                    </select>
                                </div>
                                {/* ✨ 核心升级 1：重要度按钮组 */}
                                <div className="form-group">
                                    <label>重要度</label>
                                    <div className="importance-group">
                                        {importanceLevels.map(level => (
                                            <button
                                                key={level.id}
                                                type="button"
                                                className={`importance-btn level-${level.id} ${importance === level.id ? 'active' : ''}`}
                                                onClick={() => setImportance(level.id)}
                                            >
                                                {level.label}
                                            </button>
                                        ))}
                                    </div>
                                </div>

                                {/* ✨ 核心升级 2：概率滑动输入条 */}
                                <div className="form-group">
                                    <label htmlFor="node-probability">概率</label>
                                    <div className="probability-slider">
                                        <input 
                                            id="node-probability"
                                            type="range"
                                            value={probability}
                                            onChange={e => setProbability(e.target.value)}
                                            min="1"
                                            max="100"
                                            step="1"
                                        />
                                        <span className="probability-value">{probability}%</span>
                                    </div>
                                </div>
                            </>
                        ) : (
                            <div className="knowledge-link-placeholder">
                                <i className="bi bi-stars"></i>
                                <p>“星门”链接功能将在下一阶段开启。</p>
                                <span>此处将用于关联知识库卡片与信息来源。</span>
                            </div>
                        )}
                    </div>
                    <div className="panel-footer">
                        <button type="button" className="btn btn-secondary" onClick={onClose}>取消</button>
                        <button type="submit" className="btn btn-primary">保存</button>
                    </div>
                </form>
            </div>
        </div>
    );
};

export default StrategyFocusPanel;