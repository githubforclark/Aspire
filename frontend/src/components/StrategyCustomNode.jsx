import React, { useState, useCallback, useMemo } from 'react';
import { Handle, Position } from 'reactflow';
import './../styles/strategycustomnode.css';

// ✨ 智能重要度指示器 - 支持动画和悬停效果
const ImportanceMeter = ({ level, onUpdate, animated = true }) => {
    const [isHovered, setIsHovered] = useState(false);
    
    return (
        <div 
            className={`importance-meter ${animated ? 'animated' : ''} ${isHovered ? 'hovered' : ''}`}
            onMouseEnter={() => setIsHovered(true)}
            onMouseLeave={() => setIsHovered(false)}
        >
            {[1, 2, 3, 4].map(l => (
                <div 
                    key={l}
                    className={`meter-bar level-${l} ${level >= l ? 'filled' : ''}`}
                    title={`重要度: ${l} - ${['普通', '重要', '紧急', '关键'][l-1]}`}
                    onClick={(e) => {
                        e.stopPropagation();
                        onUpdate(l);
                    }}
                    style={{
                        animationDelay: `${l * 0.1}s`
                    }}
                />
            ))}
        </div>
    );
};

// ✨ 概率波动显示器 - 带有动态效果
const ProbabilityIndicator = ({ probability, nodeType }) => {
    const getIntensityClass = useCallback((prob) => {
        if (prob >= 80) return 'very-high';
        if (prob >= 60) return 'high';
        if (prob >= 40) return 'medium';
        if (prob >= 20) return 'low';
        return 'very-low';
    }, []);
    
    const intensityClass = useMemo(() => getIntensityClass(probability), [probability, getIntensityClass]);
    
    return (
        <div className={`probability-indicator ${intensityClass}`}>
            <div className="probability-icon">
                <i className="bi bi-activity"></i>
            </div>
            <div className="probability-text">
                <span className="probability-value">{probability}%</span>
                <span className="probability-label">概率</span>
            </div>
            <div className="probability-pulse" />
        </div>
    );
};

// ✨ 节点连接点增强
const EnhancedHandle = ({ type, position, isConnectable = true }) => (
    <Handle
        type={type}
        position={position}
        className={`strategy-handle enhanced ${type}`}
        isConnectable={isConnectable}
    >
        <div className="handle-indicator" />
    </Handle>
);

// ✨ 主节点组件
const StrategyCustomNode = ({ data, id, selected, dragging }) => {
    const [isExpanded, setIsExpanded] = useState(false);
    const [localImportance, setLocalImportance] = useState(data.importance || 2);
    
    // ✨ 智能样式计算
    const nodeStyle = useMemo(() => {
        const baseColor = data.style?.color || '#4682d0';
        const importance = data.importance || 2;
        const intensityMultiplier = 0.2 + (importance * 0.2);
        
        return {
            borderLeft: `4px solid ${baseColor}`,
            boxShadow: selected 
                ? `0 0 20px ${baseColor}40, inset 0 0 15px ${baseColor}20`
                : `0 4px 12px rgba(0,0,0,0.1)`,
            transform: dragging ? 'scale(1.05)' : 'scale(1)',
            transition: 'all 0.3s cubic-bezier(0.16, 1, 0.3, 1)',
            '--node-color': baseColor,
            '--intensity': intensityMultiplier
        };
    }, [data.style?.color, data.importance, selected, dragging]);
    
    // ✨ 节点类型图标映射
    const getNodeIcon = useCallback((nodeType) => {
        const iconMap = {
            '局势': 'bi-globe2',
            '处境': 'bi-geo-alt',
            '对策': 'bi-lightbulb',
            '目标': 'bi-bullseye'
        };
        return iconMap[nodeType] || 'bi-question-circle';
    }, []);
    
    const handleImportanceUpdate = useCallback((newLevel) => {
        setLocalImportance(newLevel);
        data.onUpdate(id, { importance: newLevel });
    }, [id, data]);
    
    const handleQuickEdit = useCallback((e) => {
        e.stopPropagation();
        setIsExpanded(!isExpanded);
    }, [isExpanded]);
    
    return (
        <div 
            className={`strategy-node ${data.node_type?.toLowerCase()} ${selected ? 'selected' : ''} ${isExpanded ? 'expanded' : ''}`}
            style={nodeStyle}
        >
            {/* ✨ 节点头部 */}
            <div className="node-header">
                <div className="node-type-section">
                    <div className="node-type-icon" style={{ color: data.style?.color || '#4682d0' }}>
                        <i className={`bi ${getNodeIcon(data.node_type)}`}></i>
                    </div>
                    <span className="node-type-name">{data.node_type}</span>
                </div>
                
                <div className="node-actions">
                    <button 
                        className="action-btn quick-edit"
                        onClick={handleQuickEdit}
                        title="快速编辑"
                    >
                        <i className="bi bi-pencil-square"></i>
                    </button>
                    <button 
                        className="action-btn create-child"
                        onClick={(event) => {
                            event.stopPropagation();
                            data.onCreate(id);
                        }} 
                        title="创建子节点"
                    >
                        <i className="bi bi-plus-circle"></i>
                    </button>
                    <button 
                        className="action-btn delete-node"
                        onClick={(event) => {
                            event.stopPropagation();
                            data.onDelete(id);
                        }} 
                        title="删除节点"
                    >
                        <i className="bi bi-x-circle"></i>
                    </button>
                </div>
            </div>

            {/* ✨ 节点内容区域 */}
            <div className="node-content">
                <div className="content-text">{data.label}</div>
                {data.description && (
                    <div className="content-description">{data.description}</div>
                )}
            </div>

            {/* ✨ 扩展信息区域 */}
            {isExpanded && (
                <div className="node-expansion">
                    <div className="expansion-content">
                        <div className="quick-stats">
                            <div className="stat-item">
                                <i className="bi bi-diagram-3"></i>
                                <span>子节点: {data.childrenCount || 0}</span>
                            </div>
                            <div className="stat-item">
                                <i className="bi bi-link-45deg"></i>
                                <span>链接: {data.linksCount || 0}</span>
                            </div>
                        </div>
                    </div>
                </div>
            )}

            {/* ✨ 节点页脚 - 指标显示 */}
            <div className="node-footer">
                <ImportanceMeter 
                    level={localImportance}
                    onUpdate={handleImportanceUpdate}
                    animated={true}
                />
                <ProbabilityIndicator 
                    probability={data.probability || 50}
                    nodeType={data.node_type}
                />
            </div>

            {/* ✨ 增强型连接点 */}
            <EnhancedHandle type="target" position={Position.Top} />
            <EnhancedHandle type="source" position={Position.Bottom} />
            
            {/* ✨ 节点状态指示器 */}
            {selected && <div className="selection-indicator" />}
            {dragging && <div className="drag-indicator" />}
        </div>
    );
};

export default React.memo(StrategyCustomNode);