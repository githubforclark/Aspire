import React, { useState, useEffect, useCallback } from 'react';
import Masonry from 'react-masonry-css';
import TextCard from './TextCard';
import LinkCard from './LinkCard';
import CreatePageModal from './CreatePageModal';
import InjectionEngine from './InjectionEngine';
import LoadingCard from './LoadingCard';
import FileCard from './FileCard';
import WelcomeGarden from './WelcomeGarden';
import EditCardModal from './EditCardModal';
import FileViewerModal from './FileViewerModal';
import CreateLinkModal from './CreateLinkModal';

// ✨ PageTree 的最终形态：一个被优雅约束的、最多两层的知识树
const PageTree = ({ pages, onSelect, selectedPageId, onDelete, onCreateSubPage, level = 0 }) => {
    if (!pages || pages.length === 0) { return null; }
    return (
        <ul className="page-tree-list" style={{ paddingLeft: `${level * 20}px` }}>
            {pages.map(page => (
                <li key={page.id} className="page-tree-item">
                    <div className={`page-link ${selectedPageId === page.id ? 'active' : ''}`} onClick={() => onSelect(page)}>
                        <span className="page-title">{page.title}</span>
                        <span className="page-actions">
                            {/* ✨ 军规一：只有第一层级 (level 0) 才有权创建子页面 */}
                            {level < 1 && (
                                <button className="action-btn add-subpage-btn" title="添加子页面" onClick={(e) => { e.stopPropagation(); onCreateSubPage(page.id, page.title); }}>+</button>
                            )}
                            <button className="action-btn delete-page-btn" title="删除页面" onClick={(e) => { e.stopPropagation(); onDelete(page.id, page.title); }}>×</button>
                        </span>
                    </div>
                    {/* ✨ 军规二：只递归渲染第一层级的子节点 */}
                    {level < 1 && page.children && (
                        <PageTree pages={page.children} onSelect={onSelect} selectedPageId={selectedPageId} onDelete={onDelete} onCreateSubPage={onCreateSubPage} level={level + 1} />
                    )}
                </li>
            ))}
        </ul>
    );
};

const KnowledgeWare = () => {
    const fileInputRef = React.useRef(null);
    const [viewingFile, setViewingFile] = useState(null);
    const [pages, setPages] = useState([]);
    const [selectedPage, setSelectedPage] = useState(null);
    const [isCreateModalOpen, setIsCreateModalOpen] = useState(false);
    const [modalContext, setModalContext] = useState({ parentId: null, parentTitle: '' });
    const [isCreatingPage, setIsCreatingPage] = useState(false);
    const [cards, setCards] = useState([]);
    const [isLoadingCards, setIsLoadingCards] = useState(false);
    const [error, setError] = useState(null);
    const [editingCard, setEditingCard] = useState(null);
    const [isCreateLinkModalOpen, setCreateLinkModalOpen] = useState(false);
    const [pendingTasks, setPendingTasks] = useState([]);

    const handleOpenFileViewer = (file) => setViewingFile(file);
    const handleCloseFileViewer = () => setViewingFile(null);

    const fetchPages = useCallback(async () => {
        try {
            setError(null);
            const response = await fetch('/api/Aspire/GetKnowledgepages/');
            if (!response.ok) throw new Error('无法加载卷宗列表');
            const data = await response.json();
            setPages(data.pages_tree || []);
        } catch (err) { setError(err.message); }
    }, []);

    const createPage = useCallback(async (title, parentId) => {
        setIsCreatingPage(true);
        try {
            const response = await fetch('/api/Aspire/CreateKnowledgepage/', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ title, parent_id: parentId }),
            });
            if (!response.ok) {
                const errData = await response.json();
                throw new Error(errData.error || '创建失败');
            }
            await fetchPages();
            handleCloseCreateModal();
        } catch (err) {
            alert(err.message);
        } finally {
            setIsCreatingPage(false);
        }
    }, [fetchPages]);

    const handleDeletePage = async (pageId, title) => {
        if (!window.confirm(`确定要删除卷宗 "${title}" 及其所有内容吗？\n此操作不可逆！`)) return;
        try {
            const response = await fetch(`/api/Aspire/DeleteKnowledgepage/`, {
                method: 'DELETE',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ page_id: pageId }),
            });
            if (!response.ok) {
                const errData = await response.json();
                throw new Error(errData.error || '删除失败');
            }
            await fetchPages();
            if (selectedPage && selectedPage.id === pageId) setSelectedPage(null);
        } catch (err) {
            alert(`删除失败: ${err.message}`);
        }
    };

    const handleSaveCard = async (cardId, newContent) => {
        setCards(currentCards => currentCards.map(c => (c.id === cardId ? { ...c, content: newContent } : c)));
        handleCloseEditModal();
        try {
            await fetch(`/api/Aspire/cards/${cardId}/update/`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ content: newContent })
            });
        } catch (err) { console.error("更新卡片失败:", err); }
    };

    const handleOpenEditModal = (card) => setEditingCard(card);
    const handleCloseEditModal = () => setEditingCard(null);
    const handleOpenCreateModal = (parentId, parentTitle = '') => {
        setModalContext({ parentId, parentTitle });
        setIsCreateModalOpen(true);
    };
    const handleCloseCreateModal = () => !isCreatingPage && setIsCreateModalOpen(false);
    const handleModalSubmit = (title) => createPage(title, modalContext.parentId);
    
    useEffect(() => { fetchPages(); }, [fetchPages]);

    useEffect(() => {
        if (!selectedPage) {
            setCards([]);
            return;
        }
        const fetchCards = async () => {
            setIsLoadingCards(true);
            try {
                const response = await fetch(`/api/Aspire/pages/${selectedPage.id}/cards/`);
                if (!response.ok) throw new Error('无法加载卡片');
                const data = await response.json();
                setCards(data);
            } catch (err) {
                console.error(err.message);
            } finally {
                setIsLoadingCards(false);
            }
        };
        fetchCards();
    }, [selectedPage]);
    
    useEffect(() => {
        if (!selectedPage) {
            setPendingTasks([]);
            return;
        }
        const storageKey = `pendingTasks_${selectedPage.id}`;
        const savedTasks = JSON.parse(localStorage.getItem(storageKey) || '[]');
        setPendingTasks(savedTasks);
    }, [selectedPage]);

    useEffect(() => {
        const tasksToPoll = pendingTasks.filter(task => !String(task.id).startsWith('temp_'));

        if (!selectedPage || tasksToPoll.length === 0) {
            return;
        }
        
        const storageKey = `pendingTasks_${selectedPage.id}`;

        const intervalId = setInterval(() => {
            const promises = tasksToPoll.map(task =>
                fetch(`/api/Aspire/tasks/${task.id}/status/`)
                    .then(res => res.ok ? res.json() : Promise.resolve({ status: 'polling_error' }))
                    .then(data => ({ ...data, taskId: task.id }))
                    .catch(() => ({ status: 'polling_error', taskId: task.id }))
            );

            Promise.all(promises).then(results => {
                setPendingTasks(currentTasks => {
                    const completedTaskIds = new Set();
                    let latestCards = null;

                    results.forEach(result => {
                        if (['success', 'failed', 'not_found'].includes(result.status)) {
                            completedTaskIds.add(result.taskId);
                            if (result.status === 'success' && result.cards) {
                                latestCards = result.cards;
                            }
                            if (result.status === 'failed') {
                                const originalTask = currentTasks.find(t => t.id === result.taskId);
                                if (originalTask) {
                                    alert(`一个链接处理失败: ${originalTask.payload.url}\n原因: ${result.result?.error || '未知错误'}`);
                                }
                            }
                        }
                    });

                    if (completedTaskIds.size > 0) {
                        const nextPendingTasks = currentTasks.filter(task => !completedTaskIds.has(task.id));
                        localStorage.setItem(storageKey, JSON.stringify(nextPendingTasks));
                        if (latestCards) {
                            setCards(latestCards);
                        }
                        return nextPendingTasks;
                    }
                    return currentTasks;
                });
            });
        }, 5000);

        return () => clearInterval(intervalId);

    }, [selectedPage, pendingTasks]);

    const handleCreateCard = async (cardType) => {
        if (!selectedPage) return;
        if (cardType === 'text') {
            try {
                const response = await fetch('/api/Aspire/cards/create/', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ page_id: selectedPage.id, card_type: 'text', content: '' })
                });
                if (!response.ok) throw new Error(`创建卡片失败: ${response.statusText}`);
                const newCard = await response.json();
                setCards(currentCards => [...currentCards, newCard]);
            } catch (err) { alert('创建笔记卡片失败。'); }
        } else if (cardType === 'link') {
            setCreateLinkModalOpen(true);
        } else if (cardType === 'file') {
            fileInputRef.current.click();
        }
    };
    
    const handleLinkSubmit = async (url) => {
        if (!selectedPage) return;
        setCreateLinkModalOpen(false);
    
        const storageKey = `pendingTasks_${selectedPage.id}`;
        const tempId = `temp_${Date.now()}`;
        const optimisticTask = { id: tempId, payload: { url } };
    
        setPendingTasks(currentTasks => [...currentTasks, optimisticTask]);
    
        try {
            const response = await fetch('/api/Aspire/cards/fetch-link-metadata/', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ url, page_id: selectedPage.id })
            });
    
            if (!response.ok) {
                throw new Error((await response.json()).error || '创建任务失败');
            }
            
            const { task_id } = await response.json();
    
            setPendingTasks(currentTasks => {
                const newTasks = currentTasks.map(task => 
                    task.id === tempId ? { id: task_id, payload: { url } } : task
                );
                localStorage.setItem(storageKey, JSON.stringify(newTasks));
                return newTasks;
            });
    
        } catch (err) {
            alert(`创建链接提取任务失败: ${err.message}`);
            setPendingTasks(currentTasks => {
                const remainingTasks = currentTasks.filter(t => t.id !== tempId);
                localStorage.setItem(storageKey, JSON.stringify(remainingTasks));
                return remainingTasks;
            });
        }
    };

    const handleFileSelected = async (event) => {
        const file = event.target.files[0];
        if (!file || !selectedPage) return;
        const formData = new FormData();
        formData.append('file', file);
        formData.append('page_id', selectedPage.id);
        try {
            const response = await fetch('/api/Aspire/cards/create-file/', { method: 'POST', body: formData });
            if (!response.ok) { throw new Error((await response.json()).error || '文件上传失败'); }
            const newCard = await response.json();
            setCards(currentCards => [...currentCards, newCard]);
        } catch (err) { alert(`上传失败：${err.message}`); }
        event.target.value = null; 
    };

    const handleDeleteCard = async (cardId) => {
        if (!window.confirm("确定要永久删除这张卡片吗？")) return;
        try {
            await fetch(`/api/Aspire/cards/${cardId}/delete/`, { method: 'DELETE' });
            setCards(currentCards => currentCards.filter(card => card.id !== cardId));
        } catch (err) { console.error("删除卡片失败:", err); }
    };
    
    const renderCard = (card) => {
        switch (card.type) {
            case 'text': return <TextCard key={card.id} card={card} onEdit={handleOpenEditModal} onDelete={handleDeleteCard} />;
            case 'link': return <LinkCard key={card.id} card={card} onDelete={handleDeleteCard} />;
            case 'file': return <FileCard key={card.id} card={card} onDelete={handleDeleteCard} onPreview={handleOpenFileViewer} />;
            default: return (
                <div key={card.id} className="knowledge-card placeholder-card">
                    <div className="card-actions-overlay"><button className="card-action-btn danger" onClick={() => handleDeleteCard(card.id)} title="删除卡片"><i className="bi bi-trash-fill"></i></button></div>
                    <div className="placeholder-content"><p>未知卡片类型: {card.type}</p><small>ID: {card.id}</small></div>
                </div>
            );
        }
    };

    const breakpointColumnsObj = { default: 3, 1600: 2, 1100: 1 };

    return (
        <>
            <div className="page-container knowledge-layout">
                <aside className="knowledge-sidebar">
                    <div className="pane-header"><h2>知识卷宗</h2><button className="add-btn" title="创建新根页面" onClick={() => handleOpenCreateModal(null)}>+</button></div>
                    <div className="page-tree-container">{error ? <p className="error-message">{error}</p> : <PageTree pages={pages} onSelect={setSelectedPage} selectedPageId={selectedPage?.id} onDelete={handleDeletePage} onCreateSubPage={handleOpenCreateModal} />}</div>
                </aside>
                <main className="knowledge-canvas">
                    { selectedPage ? (
                        <>
                            <InjectionEngine onAddCard={handleCreateCard} fileInputRef={fileInputRef} onFileSelected={handleFileSelected} />
                            <div className="card-container">
                                {isLoadingCards ? <div className="editor-placeholder"><p>正在加载思想碎片...</p></div> : (
                                    <Masonry breakpointCols={breakpointColumnsObj} className="my-masonry-grid" columnClassName="my-masonry-grid_column">
                                      {cards.map(renderCard)}
                                      {pendingTasks.map(task => <LoadingCard key={task.id} url={task.payload.url} />)}
                                    </Masonry>
                                )}
                            </div>
                        </>
                    ) : <WelcomeGarden />}
                </main>
            </div>
            <CreatePageModal isOpen={isCreateModalOpen} onClose={handleCloseCreateModal} onSubmit={handleModalSubmit} parentTitle={modalContext.parentTitle} isSubmitting={isCreatingPage}/>
            <EditCardModal isOpen={!!editingCard} onClose={handleCloseEditModal} onSave={handleSaveCard} card={editingCard}/>
            <CreateLinkModal isOpen={isCreateLinkModalOpen} onClose={() => setCreateLinkModalOpen(false)} onSubmit={handleLinkSubmit} isSubmitting={false}/>
            <FileViewerModal isOpen={!!viewingFile} onClose={handleCloseFileViewer} file={viewingFile}/>
        </>
    );
};

export default KnowledgeWare;