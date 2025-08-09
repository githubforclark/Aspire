import React, { useState, useEffect, useCallback, useRef } from 'react'; // ✨ 引入 useRef
import ReactFlow, { 
    useNodesState, 
    useEdgesState, 
    Background, 
    Controls,
    ReactFlowProvider
} from 'reactflow';

import 'reactflow/dist/style.css';
import './../styles/strategyware.css';
import StrategyCustomNode from './StrategyCustomNode';
import FocusPanel from './StrategyFocusPanel'; // ✨ 1. 引入我们的"手术刀"

const nodeTypes = { custom: StrategyCustomNode };

const StrategyWare = () => {
    const [sets, setSets] = useState([]);
    const [selectedSet, setSelectedSet] = useState(null);
    const [error, setError] = useState(null);
    const [nodes, setNodes, onNodesChange] = useNodesState([]);
    const [edges, setEdges, onEdgesChange] = useEdgesState([]);
    const [nodeTypesList, setNodeTypesList] = useState([]);
    const [focusedNode, setFocusedNode] = useState(null);

    // ✨ 1. 创建"记忆增强器"：useRef 将始终持有最新的指令函数
    const handleCreateChildNodeRef = useRef();
    const handleDeleteNodeRef = useRef();
    const handleUpdateNodeRef = useRef();
    
    // ✨ 2. 确保"记忆增强器"中的指令永远是最新版本
    useEffect(() => {
        handleCreateChildNodeRef.current = handleCreateChildNode;
        handleDeleteNodeRef.current = handleDeleteNode;
        handleUpdateNodeRef.current = handleUpdateNode;
    });

    // ✨ 简化的智能位置计算 - 直接针对问题本质
    const calculateNextPosition = useCallback((parentNode, allNodes) => {
        console.log('🔍 计算位置 - 父节点:', parentNode);
        console.log('🔍 计算位置 - 所有节点:', allNodes.length);
        
        if (!parentNode?.position) {
            console.log('❌ 父节点无位置信息');
            return { x: 100, y: 100 };
        }

        const parentPos = parentNode.position;
        console.log('📍 父节点位置:', parentPos);
        
        // 找到该父节点的所有子节点
        const siblings = allNodes.filter(node => {
            // 检查边连接来确定父子关系
            const parentEdgeExists = edges.some(edge => 
                edge.source === parentNode.id && edge.target === node.id
            );
            return parentEdgeExists;
        });
        
        console.log(`👥 找到 ${siblings.length} 个兄弟节点`);
        
        // 基础布局：垂直间距150px，水平间距350px
        const verticalSpacing = 150;
        const horizontalSpacing = 350;
        
        if (siblings.length === 0) {
            // 第一个子节点：直接放在父节点正下方
            const newPos = {
                x: parentPos.x,
                y: parentPos.y + verticalSpacing
            };
            console.log('✨ 第一个子节点位置:', newPos);
            return newPos;
        }
        
        if (siblings.length === 1) {
            // 第二个子节点：放在左侧
            const newPos = {
                x: parentPos.x - horizontalSpacing,
                y: parentPos.y + verticalSpacing
            };
            console.log('✨ 第二个子节点位置:', newPos);
            return newPos;
        }
        
        if (siblings.length === 2) {
            // 第三个子节点：放在右侧
            const newPos = {
                x: parentPos.x + horizontalSpacing,
                y: parentPos.y + verticalSpacing
            };
            console.log('✨ 第三个子节点位置:', newPos);
            return newPos;
        }
        
        // 更多子节点：交替左右，逐渐增加距离
        const isEven = siblings.length % 2 === 0;
        const offset = Math.floor((siblings.length + 1) / 2);
        
        const newPos = {
            x: parentPos.x + (isEven ? -1 : 1) * horizontalSpacing * offset,
            y: parentPos.y + verticalSpacing + Math.floor(siblings.length / 4) * verticalSpacing
        };
        
        console.log('✨ 多个子节点位置:', newPos);
        return newPos;
    }, [edges]);

    const fetchSets = useCallback(async () => {
        try {
            setError(null);
            const response = await fetch('/api/Aspire/strategy-sets/');
            if (!response.ok) throw new Error('无法加载策略集列表');
            setSets(await response.json());
        } catch (err) { setError(err.message); }
    }, []);

    const fetchNodeTypes = useCallback(async () => {
        try {
            const response = await fetch('/api/Aspire/strategy-node-types/');
            if (!response.ok) throw new Error('无法加载节点类型');
            setNodeTypesList(await response.json());
        } catch(err) { console.error(err.message); }
    }, []);

    useEffect(() => {
        fetchSets();
        fetchNodeTypes();
    }, [fetchSets, fetchNodeTypes]);

    const fetchNodesAndEdges = useCallback(async (setId) => {
        try {
            const response = await fetch(`/api/Aspire/strategy-sets/${setId}/nodes/`);
            if (!response.ok) throw new Error('获取节点失败');
            const data = await response.json();

            console.log('🗂️ 从后端获取的数据:', data);

            const interactiveNodes = data.nodes.map(node => ({
                ...node,
                data: {
                    ...node.data,
                    // 指令通过"记忆增强器"下达，永远不会过时
                    onUpdate: (id, updates) => handleUpdateNodeRef.current(id, updates),
                    onCreate: (id, event) => handleCreateChildNodeRef.current(id, event),
                    onDelete: (id, event) => handleDeleteNodeRef.current(id, event),
                }
            }));

            setNodes(interactiveNodes);
            setEdges(data.edges || []);
            
            console.log('✅ 节点和边设置完成');
        } catch (err) {
            console.error(err);
            alert("无法加载此策略集的节点。");
        }
    }, [setNodes, setEdges]);

    useEffect(() => {
        if (selectedSet) {
            fetchNodesAndEdges(selectedSet.id);
        } else {
            setNodes([]);
            setEdges([]);
        }
    }, [selectedSet, fetchNodesAndEdges]);

    const handleCreateSet = async () => {
        const title = window.prompt("请输入新的策略集标题：");
        if (!title || !title.trim()) return;

        try {
            const response = await fetch('/api/Aspire/strategy-sets/create/', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ title: title.trim() }),
            });
            if (!response.ok) {
                const errData = await response.json();
                throw new Error(errData.error || '创建策略集失败');
            }
            await fetchSets();
        } catch (err) {
            alert(`创建失败: ${err.message}`);
        }
    };

    const handleDeleteSet = async (setId, setTitle) => {
        if (!window.confirm(`确定要永久删除策略集 "${setTitle}" 吗？此操作不可逆！`)) return;

        try {
            const response = await fetch(`/api/Aspire/strategy-sets/${setId}/delete/`, {
                method: 'DELETE',
            });
            if (response.status !== 204) {
                 const errData = await response.json();
                 throw new Error(errData.error || '删除失败');
            }
            if (selectedSet && selectedSet.id === setId) {
                setSelectedSet(null);
            }
            await fetchSets();
        } catch (err) {
            alert(`删除失败: ${err.message}`);
        }
    };

    const onNodeDragStop = useCallback((_, node) => {
        fetch(`/api/Aspire/strategy-nodes/${node.id}/update/`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ position: node.position }),
        }).catch(err => console.error("保存位置失败:", err));
    }, []);
    
    // ✨ 简化的节点创建 - 直接解决重叠问题
    const handleCreateChildNode = useCallback(async (parentId) => {
        console.log('🚀 创建子节点，父节点ID:', parentId);
        
        const parentNode = nodes.find(n => n.id === parentId);
        if (!parentNode || !selectedSet) {
            console.error('❌ 未找到父节点或策略集');
            return;
        }
        
        const defaultType = nodeTypesList.find(t => t.name === '处境') || nodeTypesList[0];
        if (!defaultType) {
            alert("未找到可用的节点类型。");
            return;
        }

        // ✨ 使用简化的位置计算
        const newPosition = calculateNextPosition(parentNode, nodes);
        
        console.log(`🌟 新节点将放置在:`, newPosition);

        const newNodeData = {
            strategy_set_id: selectedSet.id,
            parent_id: parentId,
            node_type_id: defaultType.id,
            content: "新节点",
            position: newPosition,
        };

        try {
            const response = await fetch('/api/Aspire/strategy-nodes/create/', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(newNodeData)
            });
            if (!response.ok) throw new Error('创建节点失败');
            
            console.log('✅ 节点创建成功，重新加载');
            await fetchNodesAndEdges(selectedSet.id);
        } catch(err) {
            console.error('❌ 创建失败:', err);
            alert(err.message);
        }
    }, [nodes, selectedSet, nodeTypesList, fetchNodesAndEdges, calculateNextPosition]);

    const handleDeleteNode = useCallback(async (nodeId) => {
        if (!window.confirm("确定要删除此节点及其所有子节点吗？")) return;
        try {
            const response = await fetch(`/api/Aspire/strategy-nodes/${nodeId}/delete/`, {
                method: 'DELETE',
            });
            if (!response.ok) throw new Error('删除节点失败');
            setNodes(nds => nds.filter(n => n.id !== nodeId));
        } catch(err) {
            alert(err.message);
        }
    }, [setNodes]);

    // ✨ 3. 新指挥官：当节点被点击时，将其设为"聚焦"状态
    const onNodeClick = useCallback((_, node) => {
        setFocusedNode(node);
    }, []);

    // ✨ 4. 新指挥官：负责保存"焦点面板"中的修改
    const handleUpdateNode = useCallback(async (nodeId, updates) => {
        try {
            const response = await fetch(`/api/Aspire/strategy-nodes/${nodeId}/update/`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(updates),
            });
            if (!response.ok) throw new Error("更新节点失败");

            // 前端乐观更新
            setNodes(nds => nds.map(node => {
                if (node.id === nodeId) {
                    const newNode = { ...node };
                    if (updates.content !== undefined) newNode.data.label = updates.content;
                    if (updates.importance !== undefined) newNode.data.importance = updates.importance;
                    if (updates.probability !== undefined) newNode.data.probability = updates.probability;
                    if (updates.node_type_id !== undefined) {
                        const updatedNodeType = nodeTypesList.find(t => t.id === updates.node_type_id);
                        if(updatedNodeType) {
                            newNode.data.node_type = updatedNodeType.name;
                            newNode.data.style = updatedNodeType.style;
                        }
                    }
                    return newNode;
                }
                return node;
            }));
            
            if (focusedNode && focusedNode.id === nodeId) {
                 setFocusedNode(null);
            }
        } catch (err) { alert(err.message); }
    }, [nodeTypesList, setNodes, focusedNode]);
    
    return (
        <div className="page-container strategy-layout">
            <aside className="strategy-sidebar">
                <div className="pane-header">
                    <h2>策略集</h2>
                    <button className="add-btn" title="创建新策略集" onClick={handleCreateSet}>+</button>
                </div>
                <div className="set-list-container">
                    {error && <p className="error-message">{error}</p>}
                    <ul>
                        {sets.map(set => (
                            <li 
                                key={set.id}
                                className={`set-list-item ${selectedSet?.id === set.id ? 'active' : ''}`}
                                onClick={() => setSelectedSet(set)}
                            >
                                <span className="set-title" title={set.title}>{set.title}</span>
                                <button 
                                    className="delete-btn" 
                                    title="删除策略集"
                                    onClick={(e) => {
                                        e.stopPropagation();
                                        handleDeleteSet(set.id, set.title);
                                    }}
                                >
                                    ×
                                </button>
                            </li>
                        ))}
                    </ul>
                </div>
            </aside>
            <main className="strategy-canvas">
                <ReactFlow
                    nodes={nodes}
                    edges={edges}
                    onNodesChange={onNodesChange}
                    onEdgesChange={onEdgesChange}
                    onNodeDragStop={onNodeDragStop}
                    onNodeClick={onNodeClick}
                    nodeTypes={nodeTypes}
                    fitView
                    className="react-flow-canvas"
                >
                    <Background />
                    <Controls />
                </ReactFlow>
            </main>
            <FocusPanel 
                node={focusedNode}
                nodeTypes={nodeTypesList}
                onSave={handleUpdateNode}
                onClose={() => setFocusedNode(null)}
            />
        </div>
    );
};

// ✨ 9. 最终，用ReactFlowProvider包裹我们的指挥室，确保一切正常运转
const StrategyWareWrapper = () => (
    <ReactFlowProvider>
        <StrategyWare />
    </ReactFlowProvider>
);

export default StrategyWare;