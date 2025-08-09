import React, { useState, useEffect, useCallback } from 'react';
import CreateCategoryModal from './CreateCategoryModal';
import UploadFileModal from './UploadFileModal';
import FileViewerModal from './FileViewerModal'; // ✨ 1. 引入新组件


// 一个辅助函数，用于格式化文件大小
const formatFileSize = (bytes) => {
    if (bytes === 0) return '0 B';
    const k = 1024;
    const sizes = ['B', 'KB', 'MB', 'GB', 'TB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
};

const RealtimeInfo = () => {
    // 状态管理：存储类别、文件、选中项、加载和错误状态
    const [categories, setCategories] = useState([]);
    const [files, setFiles] = useState([]);
    const [selectedCategory, setSelectedCategory] = useState(null);
    const [isLoadingCategories, setIsLoadingCategories] = useState(true);
    const [isLoadingFiles, setIsLoadingFiles] = useState(false);
    const [error, setError] = useState(null);

    // 新增状态：控制两个模态框的显示与隐藏
    const [isCreateCategoryModalOpen, setCreateCategoryModalOpen] = useState(false);
    const [isUploadModalOpen, setUploadModalOpen] = useState(false);
    // ✨ 2. 新增状态来控制文件阅览室 ✨
    const [isViewerOpen, setViewerOpen] = useState(false);
    const [viewingFileId, setViewingFileId] = useState(null);

    // 数据获取：获取所有数据类别
    const fetchCategories = useCallback(async () => {
        // 在重新获取类别时不清空旧数据，以获得更好的用户体验
        // setIsLoadingCategories(true); 
        try {
            const response = await fetch('/api/Aspire/GetCategories/');
            if (!response.ok) throw new Error('无法获取数据类别');
            const data = await response.json();
            setCategories(data.categories);
            
            if (data.categories.length > 0) {
                // 如果当前没有选中项，或选中项已被删除，则默认选中第一个
                if (!selectedCategory || !data.categories.find(c => c.id === selectedCategory.id)) {
                    setSelectedCategory(data.categories[0]);
                }
            } else {
                // 如果没有类别了，清空所有内容
                setSelectedCategory(null);
                setFiles([]);
            }
        } catch (err) {
            setError(err.message);
        } finally {
            setIsLoadingCategories(false);
        }
    }, [selectedCategory]); // 依赖 selectedCategory 以便在刷新后能保持或更新选中状态

    // 数据获取：根据选中的类别，获取文件列表
    const fetchFiles = useCallback(async () => {
        if (!selectedCategory) return;
        setIsLoadingFiles(true);
        setError(null); // 清除旧的错误信息
        try {
            const response = await fetch(`/api/Aspire/GetFiles/?category_id=${selectedCategory.id}`);
            if (!response.ok) throw new Error(`无法获取 "${selectedCategory.name}" 的文件列表`);
            const data = await response.json();
            setFiles(data.data.files);
        } catch (err) {
            setError(err.message);
            setFiles([]);
        } finally {
            setIsLoadingFiles(false);
        }
    }, [selectedCategory]); // 依赖于 selectedCategory

    // Effect 1: 组件首次加载时，获取一次数据类别
    useEffect(() => {
        fetchCategories();
    }, []); // 空依赖数组，只运行一次

    // Effect 2: 当 fetchFiles 函数（即其依赖 selectedCategory）变化时，执行文件获取
    useEffect(() => {
        fetchFiles();
    }, [fetchFiles]);

    // ✨ 3. 定义打开阅览室的函数 ✨
    const handleViewFile = (fileId) => {
        setViewingFileId(fileId);
        setViewerOpen(true);
    };

    // 文件操作：下载
    const handleDownloadFile = (fileId) => {
        // 使用 window.open 来触发浏览器下载
        window.open(`/api/Aspire/DownloadFile/?file_id=${fileId}`);
    };

    // 文件操作：删除
    const handleDeleteFile = async (fileId, fileName) => {
        if (!window.confirm(`确定要永久删除文件 "${fileName}" 吗？`)) return;

        try {
            const response = await fetch('/api/Aspire/DeleteFile/', {
                method: 'DELETE',
                headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
                body: `file_id=${fileId}`
            });
            if (!response.ok) {
                const errData = await response.json();
                throw new Error(errData.error || '删除失败');
            }
            // ✨ 核心修正：使用函数式更新来确保状态的正确性 ✨
            // 我们直接从当前的文件列表中，过滤掉被删除的文件。
            setFiles(prevFiles => prevFiles.filter(file => file.id !== fileId));
            // 之后再异步刷新类别信息（文件数量）
            fetchCategories(); 
        } catch (err) {
            alert(err.message);
        }
    };

    if (isLoadingCategories) {
        return <div className="loading-message">正在加载数据金库...</div>;
    }

    return (
        <>
            <div className="page-container">
                <header className="page-header">
                    <h1>Realtime Info</h1>
                    <p>The Data Vault for your strategic assets</p>
                </header>
                <div className="data-vault-layout">
                    {/* 左侧面板：类别 */}
                    <aside className="categories-pane">
                        <div className="pane-header">
                            <h2>Data Categories</h2>
                            <button className="add-btn" title="Add new category" onClick={() => setCreateCategoryModalOpen(true)}>+</button>
                        </div>
                        <ul className="categories-list">
                            {categories.map(category => (
                                <li 
                                    key={category.id}
                                    className={`category-item ${selectedCategory?.id === category.id ? 'active' : ''}`}
                                    onClick={() => setSelectedCategory(category)}
                                >
                                    {category.name}
                                    <span className="category-file-count">{category.file_count}</span>
                                </li>
                            ))}
                        </ul>
                    </aside>

                    {/* 中间面板：文件列表 */}
                    <main className="file-list-pane">
                         <div className="pane-header">
                            <h2>{selectedCategory ? selectedCategory.name : '请选择类别'}</h2>
                            {selectedCategory && (
                                <div className="actions">
                                    <input type="search" placeholder="Search files..." className="search-input"/>
                                    <button className="upload-btn" onClick={() => setUploadModalOpen(true)}>Upload File</button>
                                </div>
                            )}
                        </div>
                        <div className="file-list-table-container">
                            {isLoadingFiles ? (
                                <div className="loading-message">正在加载文件...</div>
                            ) : error ? (
                                <div className="error-message">{error}</div>
                            ) : (
                                <table className="file-table">
                                    <thead>
                                        <tr>
                                            <th>文件名</th>
                                            <th>类型</th>
                                            <th>大小</th>
                                            <th>更新时间</th>
                                            <th>操作</th>
                                        </tr>
                                    </thead>
                                    <tbody>
                                        {files.length > 0 ? files.map(file => (
                                            <tr key={file.id}>
                                                <td>
                                                    <div className="file-name-cell" title={file.name}>
                                                        <i className="file-icon bi bi-file-earmark-text"></i>
                                                        {/* ✨ 核心修正 1：用 span 包裹文件名以实现精确的省略 ✨ */}
                                                        <span>{file.name}</span>
                                                    </div>
                                                </td>
                                                <td><span className="type-badge">{file.type}</span></td>
                                                <td>{formatFileSize(file.size)}</td>
                                                <td>{new Date(file.update_time).toLocaleString()}</td>
                                                <td>
                                                    <div className="action-buttons">
                                                        {/* ✨ 核心修正 2：使用 Bootstrap Icons 替换 Emoji ✨ */}
                                                        <button className="table-action-btn" title="查看" onClick={() => handleViewFile(file.id)}>
                                                            <i className="bi bi-eye"></i>
                                                        </button>
                                                        <button className="table-action-btn" title="下载" onClick={() => handleDownloadFile(file.id)}>
                                                            <i className="bi bi-download"></i>
                                                        </button>
                                                        <button className="table-action-btn" title="删除" onClick={() => handleDeleteFile(file.id, file.name)}>
                                                            <i className="bi bi-trash"></i>
                                                        </button>
                                                    </div>
                                                </td>
                                            </tr>
                                        )) : (
                                            <tr>
                                                <td colSpan="5" className="empty-message">
                                                    {selectedCategory ? '该类别下没有文件。' : '请先创建一个数据类别。'}
                                                </td>
                                            </tr>
                                        )}
                                    </tbody>
                                </table>
                            )}
                        </div>
                    </main>

                    {/* 右侧面板：详情 */}
                    <aside className="details-pane">
                         <div className="pane-header">
                            <h2>Details</h2>
                        </div>
                        <div className="details-content">
                            <p>Select a file to see details.</p>
                        </div>
                    </aside>
                </div>
            </div>

            {/* ✨ 5. 渲染文件阅览室模态框 ✨ */}
            <FileViewerModal 
                isOpen={isViewerOpen}
                onClose={() => setViewerOpen(false)}
                fileId={viewingFileId}
            />

            {/* 模态框渲染 */}
            <CreateCategoryModal
                isOpen={isCreateCategoryModalOpen}
                onClose={() => setCreateCategoryModalOpen(false)}
                onCategoryCreated={fetchCategories}
            />
            {selectedCategory && (
                 <UploadFileModal
                    isOpen={isUploadModalOpen}
                    onClose={() => setUploadModalOpen(false)}
                    category={selectedCategory}
                    // ✨ 核心修正：上传完成后，直接调用 fetchFiles 来获取最新的完整列表 ✨
                    onUploadComplete={fetchFiles}
                />
            )}
        </>
    );
};

export default RealtimeInfo;