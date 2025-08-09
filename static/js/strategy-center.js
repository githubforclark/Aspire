
class FileManager {
    constructor(options = {}) {
        this.files = new Map();
        this.uploadQueue = [];
        this.isUploading = false;
        this.currentCategory = null;
        this.currentCategoryId = null;
        this.currentPage = 1;
        this.pageSize = 10;
        this.selectedFiles = new Set();
        this.editingCategoryId = null; // 追踪正在编辑的类别
        this.searchDebounceTimer = null;  // 用于防抖
        this.SEARCH_DELAY = 3000;  // 3秒延迟

        this.createCategory = this.createCategory.bind(this);
        this.setCurrentCategory = this.setCurrentCategory.bind(this);
        this.loadCategories = this.loadCategories.bind(this);
        this.renderCategories = this.renderCategories.bind(this);
        this.getCategoryIcon = this.getCategoryIcon.bind(this);


        // 先加载类别列表
        this.loadCategories();
        
        console.log('FileManager constructor is being called');
    }

    // 初始化全局事件监听
    initEventListeners() {
        // 模态内创建类别按钮
        document.getElementById('createCategoryBtn')?.addEventListener('click', () => {
            this.createCategory();
        });

        // 上传文件按钮
        const uploadBtn = document.getElementById('upload-btn');
        if (uploadBtn) {
            uploadBtn.addEventListener('click', () => {
                this.showUploadModal();
            });
        }

        // 搜索输入
        const searchInput = document.querySelector('.search-input');
        if (!searchInput) return;
        searchInput.addEventListener('input', (e) => {
            // 清除之前的定时器
            if (this.searchDebounceTimer) {
                clearTimeout(this.searchDebounceTimer);
            }
            const keyword = e.target.value.trim();
            this.searchDebounceTimer = setTimeout(() => {
                this.searchFiles(keyword);
            }, this.SEARCH_DELAY);
        });
        // 处理回车事件
        searchInput.addEventListener('keypress', (e) => {
            if (e.key === 'Enter') {
                // 取消之前的定时器
                if (this.searchDebounceTimer) {
                    clearTimeout(this.searchDebounceTimer);
                }
                
                const keyword = e.target.value.trim();
                this.searchFiles(keyword);
            }
        });

        // 全选checkbox
        document.getElementById('selectAllMain')?.addEventListener('change', (e) => {
            this.handleSelectAll(e.target.checked);
        });

        // 监听类别点击事件
        const categoryItems = document.querySelectorAll('.category-item');
        categoryItems.forEach(item => {
            // 类别点击事件
            item.addEventListener('click', (e) => {
                const actionsContainer = e.target.closest('.category-actions');
                if (actionsContainer) {
                    return; // 如果点击的是操作按钮区域，不处理
                }
                this.setCurrentCategory(item);
            });

            // 编辑按钮点击事件
            const editBtn = item.querySelector('.action-btn.edit-btn');
            editBtn?.addEventListener('click', (e) => {
                e.stopPropagation();
                const categoryId = item.id.replace('category-', '');  // 修改这里
                // 或者用 split
                // const categoryId = item.id.split('category-')[1];
                this.editCategory(categoryId);
            });

            // 删除按钮点击事件也需要修改
            const deleteBtn = item.querySelector('.action-btn.delete-btn');
            deleteBtn?.addEventListener('click', (e) => {
                e.stopPropagation();
                const categoryId = item.id.replace('category-', '');  // 修改这里
                console.log(categoryId,'categoryId');
                this.deleteCategory(categoryId);
            });
        });

        // 监听模态框事件
        const newCategoryModal = document.getElementById('newCategoryModal');
        if (newCategoryModal) {
            // 模态框显示时
            newCategoryModal.addEventListener('shown.bs.modal', () => {
                const nameInput = document.getElementById('categoryName');
                if (nameInput) {
                    nameInput.focus();
                }
            });

            // 模态框隐藏前
            newCategoryModal.addEventListener('hide.bs.modal', () => {
                // 在模态框隐藏前，将焦点移到一个安全的元素
                const safeButton = document.querySelector('.add-category-btn');
                if (safeButton) {
                    safeButton.focus();
                }
            });

            // 模态框隐藏后
            newCategoryModal.addEventListener('hidden.bs.modal', () => {
                // 清空输入内容
                const nameInput = document.getElementById('categoryName');
                const descInput = document.getElementById('categoryDescription');
                if (nameInput) nameInput.value = '';
                if (descInput) descInput.value = '';
                
                // 移除所有的 aria-hidden 属性
                document.querySelectorAll('[aria-hidden]').forEach(el => {
                    el.removeAttribute('aria-hidden');
                });
            });
        }
    }
    // 加载类别列表
    async loadCategories() {
        try {
            const response = await fetch('http://127.0.0.1:8111/Aspire/GetCategories/');
            if (!response.ok) {
                throw new Error('Failed to fetch categories');
            }
            
            const data = await response.json();
            this.renderCategories(data.categories);
        } catch (error) {
            console.error('Error loading categories:', error);
            showToast('加载类别列表失败', 'error');
        }
    }
    // 设置当前类别并加载文件
    setCurrentCategory(categoryItem) {
        // 移除其他类别的激活状态
        document.querySelectorAll('.category-item').forEach(item => {
            item.classList.remove('active');
        });
        
        // 设置当前类别为激活状态
        categoryItem.classList.add('active');
        
        // 更新当前类别ID
        this.currentCategoryId = categoryItem.id.replace('category-', '');
        
        // 更新顶部标题和文件数量
        const categoryName = categoryItem.querySelector('.category-content span').textContent;
        const fileCount = categoryItem.querySelector('.badge-data-count').textContent;
        
        // 更新显示
        document.getElementById('category_name').textContent = categoryName;
        document.getElementById('category_file_count').textContent = `共 ${fileCount} 个文件`;
        
        // 重置页码并加载文件
        this.currentPage = 1;
        this.loadFiles();
    }

    // 渲染类别列表
    renderCategories(categories) {
        const categoriesList = document.querySelector('.categories-list');
        if (!categoriesList) return;

        // 清空现有列表
        categoriesList.innerHTML = '';

        // 渲染每个类别
        categories.forEach((category, index) => {
            const categoryHtml = `
                <div class="category-item ${index === 0 ? 'active' : ''}" id="category-${category.id}">
                    <div class="category-content">
                        <i class="bi ${this.getCategoryIcon(category.name)}"></i>
                        <span>${category.name}</span>
                        <span class="badge bg-primary badge-data-count">${category.file_count || 0}</span>
                    </div>
                    <div class="category-actions">
                        <button class="action-btn edit-btn" title="编辑" data-category-id="${category.id}">
                            <i class="bi bi-pencil"></i>
                        </button>
                        <button class="action-btn delete-btn" title="删除" data-category-id="${category.id}">
                            <i class="bi bi-trash"></i>
                        </button>
                    </div>
                </div>
            `;
            categoriesList.insertAdjacentHTML('beforeend', categoryHtml);
        });

        // 初始化事件监听
        this.initEventListeners();

        // 如果有类别，设置第一个为当前类别并更新显示
        if (categories.length > 0) {
            const firstCategory = categories[0];
            this.currentCategoryId = firstCategory.id;
            
            // 更新顶部显示
            document.getElementById('category_name').textContent = firstCategory.name;
            document.getElementById('category_file_count').textContent = `共 ${firstCategory.file_count || 0} 个文件`;
            
            // 加载文件列表
            this.currentPage = 1;
            this.loadFiles();
        } else {
            // 没有类别时的显示
            document.getElementById('category_name').textContent = '数据文件列表';
            document.getElementById('category_file_count').textContent = '共 0 个文件';
            showToast('暂无类别', 'info');
        }
    }
    // 获取类别图标
    getCategoryIcon(categoryName) {
        // 默认图标
        return 'bi-folder';
    }
    // 更新类别文件数量的方法也需要更新顶部显示
    updateCategoryFileCount(categoryId, count) {
        const badge = document.querySelector(`#category-${categoryId} .badge-data-count`);
        if (badge) {
            badge.textContent = count;
            
            // 如果是当前选中的类别，同时更新顶部显示
            if (this.currentCategoryId === categoryId) {
                document.getElementById('category_file_count').textContent = `共 ${count} 个文件`;
            }
        }
    }
    // 刷新单个类别
    async refreshCategory(categoryId) {
        try {
            const response = await fetch(`/api/categories/${categoryId}`);
            if (!response.ok) throw new Error('Failed to fetch category');
            
            const category = await response.json();
            
            // 更新文件数量
            this.updateCategoryFileCount(categoryId, category.file_count);
            
        } catch (error) {
            console.error('Error refreshing category:', error);
        }
    }
    // 进入编辑模式
    editCategory(categoryId) {
        if (this.editingCategoryId) {
            this.cancelEdit(); // 如果有其他正在编辑的类别，先取消
        }

        const categoryItem = document.getElementById(`category-${categoryId}`);
        if (!categoryItem) return;

        this.editingCategoryId = categoryId;
        const nameSpan = categoryItem.querySelector('.category-content span');
        const currentName = nameSpan.textContent;
        const badge = categoryItem.querySelector('.badge');  // 获取 badge 元素
        // 隐藏 badge
        if (badge) {
            badge.style.display = 'none';
        }


        // 替换文本为输入框
        nameSpan.innerHTML = `
            <input type="text" class="edit-input" value="${currentName}">
        `;

        // 替换按钮
        const actionsDiv = categoryItem.querySelector('.category-actions');
        actionsDiv.innerHTML = `
            <button class="action-btn save-btn" title="保存">
                <i class="bi bi-check-lg"></i>
            </button>
            <button class="action-btn cancel-btn" title="取消">
                <i class="bi bi-x-lg"></i>
            </button>
        `;

        // 添加新按钮的事件监听
        const saveBtn = actionsDiv.querySelector('.save-btn');
        const cancelBtn = actionsDiv.querySelector('.cancel-btn');
        const input = nameSpan.querySelector('.edit-input');

        saveBtn.addEventListener('click', (e) => {
            e.stopPropagation();
            this.saveCategory(categoryId, input.value);
        });

        cancelBtn.addEventListener('click', (e) => {
            e.stopPropagation();
            this.cancelEdit();
        });

        // 自动聚焦到输入框
        input.focus();
    }
    // 取消编辑
    cancelEdit() {
        if (!this.editingCategoryId) return;

        const categoryItem = document.getElementById(`category-${this.editingCategoryId}`);
        if (!categoryItem) return;

        // 获取原始名称（从输入框中获取，这样即使用户输入了内容也能恢复）
        const input = categoryItem.querySelector('.edit-input');
        const originalName = input.defaultValue;  // 使用defaultValue获取初始值

        const badge = categoryItem.querySelector('.badge');
        // 显示badge
        if (badge) {
            badge.style.display = '';
        }
        
        // 恢复名称显示
        const nameSpan = categoryItem.querySelector('.category-content span:not(.badge)');
        nameSpan.innerHTML = originalName;
        
        // 恢复操作按钮
        const actionsDiv = categoryItem.querySelector('.category-actions');
        actionsDiv.innerHTML = `
            <button class="action-btn edit-btn" title="编辑">
                <i class="bi bi-pencil"></i>
            </button>
            <button class="action-btn delete-btn" title="删除">
                <i class="bi bi-trash"></i>
            </button>
        `;

        // 再初始化事件监听
        this.initEventListeners();
        
        // 清除编辑状态
        this.editingCategoryId = null;
    }

    // 保存类别修改
    async saveCategory(categoryId, newName) {
        if (!newName.trim()) {
            showToast('类别名称不能为空', 'warning');
            return;
        }
        try {
            const response = $.ajax({
                type: "POST",
                url: `http://127.0.0.1:8111/Aspire/EditCategory/`,
                data: {
                    'category_id': categoryId,
                    'new_name': newName.trim()
                },
                dataType: 'json',
                contentType: "application/x-www-form-urlencoded; charset=utf-8"
            });

            const data = await response;

            const categoryItem = document.getElementById(`category-${this.editingCategoryId}`);
            if (!categoryItem) return;
            // 恢复名称显示
            const nameSpan = categoryItem.querySelector('.category-content span:not(.badge)');
            nameSpan.innerHTML = newName.trim();
            
            const badge = categoryItem.querySelector('.badge');
            // 显示badge
            if (badge) {
                badge.style.display = '';
            }

            // 恢复操作按钮
            const actionsDiv = categoryItem.querySelector('.category-actions');
            actionsDiv.innerHTML = `
                <button class="action-btn edit-btn" title="编辑">
                    <i class="bi bi-pencil"></i>
                </button>
                <button class="action-btn delete-btn" title="删除">
                    <i class="bi bi-trash"></i>
                </button>
            `;

            // 再初始化事件监听
            this.initEventListeners();
            this.editingCategoryId = null;

            showToast('修改类别成功', 'success');

        } catch (error) {
            console.error('更新类别失败:', error);
            showToast(error.message, 'error');
        }
    }
    // 删除类别
    async deleteCategory(categoryId) {
        try {
            // 获取类别名称用于显示
            const categoryElement = document.getElementById(`category-${categoryId}`);
            const categoryName = categoryElement?.querySelector('.category-content span')?.textContent || '此类别';

            // 确认删除
            if (!confirm(`确定要删除类别"${categoryName}"吗？\n注意：该类别下的所有文件也将被删除！`)) {
                return;
            }

            // 发送删除请求
            const response = await $.ajax({
                type: "DELETE",
                url: `http://127.0.0.1:8111/Aspire/DeleteCategory/`,
                data: {
                    'category_id': categoryId
                },
                dataType: 'json',
                contentType: "application/x-www-form-urlencoded; charset=utf-8"
            });

            // 检查响应状态
            if (response.code === 200) {
                // 从DOM中移除类别
                categoryElement?.remove();

                // 如果删除的是当前选中的类别，选择第一个类别
                if (this.currentCategoryId === categoryId) {
                    const firstCategory = document.querySelector('.category-item');
                    if (firstCategory) {
                        this.setCurrentCategory(firstCategory);
                    } else {
                        this.currentCategoryId = null;
                        // 清空文件列表
                        const fileList = document.querySelector('.main-data-table tbody');
                        if (fileList) {
                            fileList.innerHTML = '';
                        }
                    }
                }

                showToast('类别删除成功', 'success');
            } else {
                throw new Error(response.error || '删除失败');
            }

        } catch (error) {
            console.error('删除类别失败:', error);
            showToast(error.message || '删除类别失败，请稍后重试', 'error');
            
            // 如果是网络错误或服务器错误，给出更详细的提示
            if (error.status === 404) {
                showToast('类别不存在或已被删除', 'error');
            } else if (error.status === 500) {
                showToast('服务器错误，请联系管理员', 'error');
            }
        }
    }

    // 加载文件列表
    loadFiles() {
        $.ajax({
            url: `http://127.0.0.1:8111/Aspire/GetFiles/`,
            type: 'GET',
            data: {
                'category_id': this.currentCategoryId,
                'page': this.currentPage,
                'page_size': this.pageSize
            },
            dataType: 'json',
            success: (response) => {
                if (response.code === 200) {
                    this.renderFiles(response.data);
                } else {
                    showToast(response.error || '加载失败', 'error');
                }
            },
            error: (xhr, status, error) => {
                console.error('加载文件列表失败:', error);
                showToast('加载失败', 'error');
            }
        });
    }
    // 渲染文件列表
    renderFiles(data) {
        const tbody = document.querySelector('.main-data-table tbody');
        tbody.innerHTML = '';  // 清空现有内容

        data.files.forEach(file => {
            const tr = `
                <tr>
                    <td class="checkbox-col">
                        <div class="checkbox-wrapper">
                            <input type="checkbox" class="form-check-input" data-file-id="${file.id}">
                        </div>
                    </td>
                    <td>
                        <div class="file-info">
                            <i class="bi bi-file-earmark-text text-primary"></i>
                            <div class="file-details">
                                <span class="file-name">${file.name}</span>
                                <span class="file-description">${file.description || ''}</span>
                            </div>
                        </div>
                    </td>
                    <td><span class="type-badge ${file.type.toLowerCase()}">${file.type}</span></td>
                    <td>${this.formatFileSize(file.size)}</td>
                    <td>${file.source}</td>
                    <td>${file.update_time}</td>
                    <td>
                        <div class="action-buttons">
                            <button class="table-action-btn" title="查看" data-file-id="${file.id}" onclick="fileManager.viewFile(${file.id})">
                                <i class="bi bi-eye"></i>
                            </button>
                            <button class="table-action-btn" title="下载" data-file-id="${file.id}" onclick="fileManager.downloadFile('${file.id}','${file.name}')">
                                <i class="bi bi-download"></i>
                            </button>
                            <button class="table-action-btn" title="删除" data-file-id="${file.id}" onclick="fileManager.deleteFile('${file.id}','${file.name}')">
                                <i class="bi bi-trash"></i>
                            </button>
                        </div>
                    </td>
                </tr>
            `;
            tbody.insertAdjacentHTML('beforeend', tr);
        });

        // 更新分页信息
        this.updatePagination(data.total, data.page, data.page_size);
    }

    // 格式化文件大小
    formatFileSize(bytes) {
        if (bytes === 0) return '0 B';
        const k = 1024;
        const sizes = ['B', 'KB', 'MB', 'GB', 'TB'];
        const i = Math.floor(Math.log(bytes) / Math.log(k));
        return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
    }
    // 更新分页控件
    updatePagination(total, currentPage, pageSize) {
        const totalPages = Math.ceil(total / pageSize);
        const startItem = (currentPage - 1) * pageSize + 1;
        const endItem = Math.min(currentPage * pageSize, total);

        // 更新页码信息
        document.querySelector('.page-info').textContent = 
            `显示 ${startItem}-${endItem} 条，共 ${total} 条`;

        // 更新分页按钮
        const pagination = document.querySelector('.pagination');
        let paginationHtml = `
            <button class="page-btn" ${currentPage === 1 ? 'disabled' : ''}>
                <i class="bi bi-chevron-left"></i>
            </button>
        `;

        // 生成页码按钮
        for (let i = 1; i <= totalPages; i++) {
            paginationHtml += `
                <button class="page-btn ${i === currentPage ? 'active' : ''}">${i}</button>
            `;
        }

        paginationHtml += `
            <button class="page-btn" ${currentPage === totalPages ? 'disabled' : ''}>
                <i class="bi bi-chevron-right"></i>
            </button>
        `;

        pagination.innerHTML = paginationHtml;

        // 绑定分页事件
        this.initPaginationListeners();
    }
    // 初始化分页事件监听
    initPaginationListeners() {
        const pagination = document.querySelector('.pagination');
        if (!pagination) return;

        // 监听所有分页按钮的点击事件
        pagination.querySelectorAll('.page-btn').forEach(btn => {
            btn.addEventListener('click', (e) => {
                // 如果按钮被禁用，不处理
                if (btn.hasAttribute('disabled')) {
                    return;
                }

                const isLeftArrow = btn.querySelector('.bi-chevron-left');
                const isRightArrow = btn.querySelector('.bi-chevron-right');

                if (isLeftArrow) {
                    // 上一页
                    this.currentPage--;
                } else if (isRightArrow) {
                    // 下一页
                    this.currentPage++;
                } else {
                    // 具体页码
                    this.currentPage = parseInt(btn.textContent);
                }

                // 重新加载文件列表
                this.loadFiles();
            });
        });

        // 监听全选框
        const selectAllCheckbox = document.getElementById('selectAllMain');
        if (selectAllCheckbox) {
            selectAllCheckbox.addEventListener('change', (e) => {
                // 获取所有文件的复选框
                const checkboxes = document.querySelectorAll('.main-data-table tbody .form-check-input');
                // 设置所有复选框的状态与全选框一致
                checkboxes.forEach(checkbox => {
                    checkbox.checked = e.target.checked;
                });
            });
        }

        // 监听单个文件的复选框
        const fileCheckboxes = document.querySelectorAll('.main-data-table tbody .form-check-input');
        fileCheckboxes.forEach(checkbox => {
            checkbox.addEventListener('change', () => {
                // 检查是否所有复选框都被选中
                const allChecked = Array.from(fileCheckboxes).every(cb => cb.checked);
                // 更新全选框状态
                if (selectAllCheckbox) {
                    selectAllCheckbox.checked = allChecked;
                }
            });
        });
    }

    // 显示上传模态框
    showUploadModal() {
        // 检查是否选择了类别
        if (!this.currentCategoryId) {
            showToast('请先选择一个类别', 'warning');
            return;
        }

        // 获取当前选中类别的名称
        const currentCategory = document.querySelector(`.category-item.active .category-content span`);
        const categoryName = currentCategory ? currentCategory.textContent : '';

        // 创建模态框 HTML
        const modalHtml = `
            <div class="modal fade" id="uploadModal" tabindex="-1">
                <div class="modal-dialog modal-lg">
                    <div class="modal-content">
                        <div class="modal-header">
                            <h5 class="modal-title">上传文件</h5>
                            <button type="button" class="btn-close-custom" data-bs-dismiss="modal" aria-label="Close">
                                <i class="bi bi-x-lg"></i>
                            </button>
                        </div>
                        <div class="modal-body">
                            <div class="upload-area mb-4">
                                <div class="upload-dropzone" id="uploadDropzone">
                                    <input type="file" id="fileInput" multiple class="file-input" />
                                    <div class="upload-message">
                                        <i class="bi bi-cloud-arrow-up"></i>
                                        <p>拖拽文件到此处或点击选择文件</p>
                                        <small class="text-muted">支持常见文档、图片等格式</small>
                                    </div>
                                </div>
                            </div>
                            <div class="upload-list">
                                <div class="table-responsive">
                                    <table class="table table-hover align-middle">
                                        <thead>
                                            <tr>
                                                <th scope="col">文件名</th>
                                                <th scope="col" width="100">大小</th>
                                                <th scope="col" width="150">状态</th>
                                                <th scope="col" width="80">操作</th>
                                            </tr>
                                        </thead>
                                        <tbody id="fileList">
                                        </tbody>
                                    </table>
                                </div>
                            </div>
                        </div>
                        <div class="modal-footer justify-content-between">
                            <div class="upload-stats">
                                已选择 <span id="fileCount">0</span> 个文件
                            </div>
                            <div class="modal-actions">
                                <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">取消</button>
                                <button type="button" class="btn btn-primary" id="startUploadBtn">
                                    开始上传
                                </button>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        `;

        // 添加模态框到 body
        document.body.insertAdjacentHTML('beforeend', modalHtml);

        // 获取模态框元素
        const modalElement = document.getElementById('uploadModal');

        // 初始化模态框事件
        this.initializeUploadEvents(modalElement);

        // 显示模态框
        const modal = new bootstrap.Modal(modalElement);
        modal.show();

        // 模态框关闭时清理
        modalElement.addEventListener('hidden.bs.modal', () => {
            this.files.clear();
            this.uploadQueue = [];
            modalElement.remove();
        });
    }

    // 初始化上传相关事件
    initializeUploadEvents(modal) {
        const dropzone = modal.querySelector('#uploadDropzone');
        const fileInput = modal.querySelector('#fileInput');
        const startUploadBtn = modal.querySelector('#startUploadBtn');
        const fileList = modal.querySelector('#fileList');

        fileInput.addEventListener('change', (e) => {
            this.handleFileSelect(e.target.files);
        });

        dropzone.addEventListener('dragover', (e) => {
            e.preventDefault();
            dropzone.closest('.upload-area').classList.add('dragover');
        });

        dropzone.addEventListener('dragleave', (e) => {
            e.preventDefault();
            dropzone.closest('.upload-area').classList.remove('dragover');
        });

        dropzone.addEventListener('drop', (e) => {
            e.preventDefault();
            dropzone.closest('.upload-area').classList.remove('dragover');
            this.handleFileSelect(e.dataTransfer.files);
        });

        startUploadBtn.addEventListener('click', () => this.startUpload());

        // 添加文件列表的点击事件委托
        fileList.addEventListener('click', (e) => {
            const removeBtn = e.target.closest('.btn-remove-file');
            if (removeBtn) {
                const fileId = removeBtn.dataset.fileId;
                this.removeFile(fileId);
                
                // 如果没有待上传文件，禁用上传按钮
                if (Array.from(this.files.values()).filter(f => f.status === 'pending').length === 0) {
                    startUploadBtn.disabled = true;
                }
            }
        });
    }

    // 处理文件选择
    handleFileSelect(fileList) {
        const files = Array.from(fileList);
        files.forEach(file => {
            const fileId = Math.random().toString(36).substr(2, 9);
            this.files.set(fileId, {
                id: fileId,
                file: file,
                status: 'pending',
                progress: 0
            });
        });

        // 启用上传按钮
        const startUploadBtn = document.querySelector('#startUploadBtn');
        if (startUploadBtn) startUploadBtn.disabled = false;

        this.updateFileList();
        this.updateFileCount();
    }

    // 创建新类别
    async createCategory() {
        const nameInput = document.getElementById('categoryName');
        const descInput = document.getElementById('categoryDescription');
        
        const name = nameInput.value.trim();
        const description = descInput.value.trim();

        if (!name) {
            showToast('请输入类别名称', 'warning');
            return;
        }

        try {
            // 发送到后端
            $.ajax({
                type: "POST",
                url: "http://127.0.0.1:8111/Aspire/CreateCategory/",
                dataType: 'json',
                data: {
                    'name': name,
                    'description': description
                },
                success: function(response) {
                    const category_id = response.category_id;
                    // 创建新的类别DOM元素
                    const newCategoryHtml = `
                        <div class="category-item" id="category-${category_id}">
                            <div class="category-content">
                                <i class="bi bi-folder"></i>
                                <span>${name}</span>
                                <span class="badge bg-primary badge-data-count">0</span>
                            </div>
                            <div class="category-actions">
                                <button class="action-btn" title="编辑">
                                    <i class="bi bi-pencil"></i>
                                </button>
                                <button class="action-btn" title="删除">
                                    <i class="bi bi-trash"></i>
                                </button>
                            </div>
                        </div>
                    `;

                    // 添加到类别列表
                    const categoriesList = document.querySelector('.categories-list');
                    categoriesList.insertAdjacentHTML('beforeend', newCategoryHtml);

                    // 监听事件
                    const filemanager = new FileManager;
                    filemanager.initEventListeners();

                    // 正确关闭模态框
                    const modalElement = document.getElementById('newCategoryModal');
                    if (modalElement) {
                        const modal = bootstrap.Modal.getInstance(modalElement);
                        if (modal) {
                            // 在关闭模态框之前，将焦点移到一个安全的元素
                            const safeButton = document.querySelector('.add-category-btn');
                            if (safeButton) {
                                safeButton.focus();
                            }
                            modal.hide();
                        }
                    }

                    // 清空输入
                    nameInput.value = '';
                    descInput.value = '';

                    showToast('类别创建成功', 'success');

                },
                error: function(xhr, status, error) {
                    alert('发生错误：' + error);
                }
            });

        } catch (error) {
            console.error('创建类别失败:', error);
            showToast(error.message, 'error');
        }
    }

    // 获取文件状态HTML
    getStatusHtml(fileInfo) {
        switch (fileInfo.status) {
            case 'pending':
                return '<span class="badge bg-secondary status-badge">待上传</span>';
            case 'uploading':
                return `
                    <div class="progress">
                        <div class="progress-bar" role="progressbar" 
                             style="width: ${fileInfo.progress}%" 
                             aria-valuenow="${fileInfo.progress}" 
                             aria-valuemin="0" 
                             aria-valuemax="100">
                            ${fileInfo.progress}%
                        </div>
                    </div>`;
            case 'success':
                return '<span class="badge bg-success status-badge">已完成</span>';
            case 'error':
                return '<span class="badge bg-danger status-badge">失败</span>';
            default:
                return '';
        }
    }

    // 开始上传文件
    async startUpload() {
        if (this.isUploading) return;
        this.isUploading = true;

        const startUploadBtn = document.querySelector('#startUploadBtn');
        if (startUploadBtn) startUploadBtn.disabled = true;

        try {
            this.uploadQueue = Array.from(this.files.values())
                .filter(fileInfo => fileInfo.status === 'pending');

            const totalFiles = this.uploadQueue.length;
            let successCount = 0;
            let failedCount = 0;

            // 逐个上传文件
            for (const fileInfo of this.uploadQueue) {
                try {
                    await this.uploadFile(fileInfo);
                    successCount++;
                } catch (error) {
                    console.error('文件上传失败:', error);
                    failedCount++;
                }
            }

            // 所有文件处理完成后
            if (successCount > 0) {
                // 刷新文件列表
                this.loadFiles();
                
                // 构建结果消息
                let message = `上传完成：${successCount} 个文件上传成功`;
                if (failedCount > 0) {
                    message += `，${failedCount} 个文件失败`;
                }
                
                // 显示结果
                showToast(message, failedCount > 0 ? 'warning' : 'success');

                // 如果全部成功，关闭模态框并清理数据
                if (failedCount === 0) {
                    // 使用 Bootstrap 的方法关闭模态框
                    const uploadModal = bootstrap.Modal.getInstance(document.getElementById('uploadModal'));
                    if (uploadModal) {
                        uploadModal.hide();
                    }
                    
                    // 清理上传队列和文件列表
                    this.files.clear();
                    this.uploadQueue = [];
                    this.updateFileList();
                }
            }

        } catch (error) {
            console.error('上传过程出错:', error);
            showToast('上传过程出错', 'error');
        } finally {
            this.isUploading = false;
            if (startUploadBtn) startUploadBtn.disabled = false;
        }
    }
    // 上传单个文件
    uploadFile(fileInfo) {
        return new Promise((resolve, reject) => {
            // 更新文件状态
            fileInfo.status = 'uploading';
            this.updateFileList();

            // 准备表单数据
            const formData = new FormData();
            formData.append('file', fileInfo.file);
            formData.append('category_id', this.currentCategoryId);

            // 发送请求
            $.ajax({
                url: 'http://127.0.0.1:8111/Aspire/UploadFile/',
                type: 'POST',
                data: formData,
                processData: false,
                contentType: false,
                success: (response) => {
                    console.log('Upload response:', response);
                    
                    // 确保响应是对象
                    const result = typeof response === 'string' ? JSON.parse(response) : response;
                    
                    if (result.code === 200) {
                        // 上传成功
                        fileInfo.status = 'success';
                        fileInfo.progress = 100;
                        fileInfo.id = result.data.file_id;        // 保存文件ID
                        fileInfo.name = result.data.file_name;    // 保存文件名
                        fileInfo.path = result.data.file_path;    // 保存文件路径
                        
                        showToast(`文件 ${fileInfo.file.name} 上传成功`, 'success');
                        resolve(result);
                    } else {
                        // 上传失败
                        fileInfo.status = 'error';
                        const errorMsg = result.error || '上传失败';
                        showToast(errorMsg, 'error');
                        reject(new Error(errorMsg));
                    }
                },
                error: (xhr, status, error) => {
                    console.error('Upload error:', {xhr, status, error});
                    
                    // 更新文件状态
                    fileInfo.status = 'error';
                    
                    // 尝试解析错误信息
                    let errorMsg = '上传失败';
                    try {
                        const response = JSON.parse(xhr.responseText);
                        errorMsg = response.error || errorMsg;
                    } catch (e) {
                        console.error('Error parsing response:', e);
                    }
                    
                    showToast(errorMsg, 'error');
                    reject(new Error(errorMsg));
                },
                complete: () => {
                    this.updateFileList();
                }
            });
        });
    }
    // 更新文件列表显示
    updateFileList() {
        const fileList = document.getElementById('fileList');
        if (!fileList) return;

        fileList.innerHTML = '';
        this.files.forEach(fileInfo => {
            const row = `
                <tr>
                    <td style="width: 50%">  <!-- 文件名列占50%宽度 -->
                        <div class="file-info">
                            <i class="bi bi-file-earmark-text"></i>
                            <span class="file-name" title="${fileInfo.file.name}">
                                ${fileInfo.file.name}
                            </span>
                        </div>
                    </td>
                    <td style="width: 15%">  <!-- 文件大小列占15%宽度 -->
                        ${this.formatFileSize(fileInfo.file.size)}
                    </td>
                    <td style="width: 25%">  <!-- 状态列占25%宽度 -->
                        <span class="file-status ${fileInfo.status}">
                            ${this.getStatusText(fileInfo.status)}
                        </span>
                    </td>
                    <td style="width: 10%">  <!-- 操作列占10%宽度 -->
                        ${fileInfo.status === 'pending' ? 
                            `<button class="btn-remove-file" data-file-id="${fileInfo.id}" title="删除文件">
                                <i class="bi bi-trash"></i>
                            </button>` : ''
                        }
                    </td>
                </tr>
            `;
            fileList.insertAdjacentHTML('beforeend', row);
        });
    }
    // 获取状态文本
    getStatusText(status) {
        const statusMap = {
            pending: '待上传',
            uploading: '上传中',
            success: '已完成',
            error: '失败'
        };
        return statusMap[status] || status;
    }
    // 格式化文件大小
    formatFileSize(bytes) {
        if (bytes === 0) return '0 B';
        const k = 1024;
        const sizes = ['B', 'KB', 'MB', 'GB', 'TB'];
        const i = Math.floor(Math.log(bytes) / Math.log(k));
        return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
    }

    // 移除文件
    removeFile(fileId) {
        if (this.files.has(fileId)) {
            const fileInfo = this.files.get(fileId);
            // 只允许删除待上传的文件
            if (fileInfo.status === 'pending') {
                this.files.delete(fileId);
                this.updateFileList();
                this.updateFileCount();
                showToast('文件已移除', 'info');
            } else {
                showToast('无法移除正在上传或已完成的文件', 'warning');
            }
        }
    }

    // 更新文件计数
    updateFileCount() {
        const fileCount = document.querySelector('#fileCount');
        if (fileCount) {
            fileCount.textContent = this.files.size;
        }
    }

    // 刷新文件列表
    async refreshFileList() {
        if (!this.currentCategory) return;
        
        try {
            const response = await fetch(
                `/api/category/${this.currentCategory}/files?page=${this.currentPage}&pageSize=${this.pageSize}`
            );
            const data = await response.json();

            if (response.ok) {
                //this.renderFileList(data.files);
                this.updatePagination(data);
            } else {
                throw new Error(data.error || '加载失败');
            }
        } catch (error) {
            showToast(error.message, 'error');
        }
    }

    // 搜索文件
    searchFiles(keyword) {
        // 重置页码
        this.currentPage = 1;

        // 发起搜索请求
        $.ajax({
            url: 'http://127.0.0.1:8111/Aspire/GetFiles/',
            type: 'GET',
            dataType: 'json',
            data: {
                category_id: this.currentCategoryId,
                keyword: keyword,
                page: this.currentPage,
                page_size: this.pageSize
            },
            success: (response) => {
                if (response.code === 200) {
                    // 渲染文件列表
                    console.log(response.data.files,'搜索文件');
                    this.renderFiles(response.data);
                    
                    // 更新文件总数显示
                    const totalCount = response.data.total;
                    const displayText = keyword 
                        ? `搜索"${keyword}": 找到 ${totalCount} 个文件` 
                        : `共 ${totalCount} 个文件`;
                    document.getElementById('category_file_count').textContent = displayText;
                    
                    // 如果没有找到文件
                    if (totalCount === 0 && keyword) {
                        showToast(`未找到包含"${keyword}"的文件`, 'info');
                    }
                } else {
                    showToast(response.error || '搜索失败', 'error');
                }
            },
            error: (xhr, status, error) => {
                console.error('Search error:', error);
                showToast('搜索失败', 'error');
            }
        });
    }

    // 下载文件
    downloadFile(fileId, fileName) {
        // 创建一个隐藏的 iframe 用于下载
        const iframe = document.createElement('iframe');
        iframe.style.display = 'none';
        document.body.appendChild(iframe);

        // 设置下载 URL
        iframe.src = `http://127.0.0.1:8111/Aspire/DownloadFile/?file_id=${fileId}`;

        // 监听 iframe 加载完成
        iframe.onload = () => {
            try {
                // 尝试解析响应
                const response = JSON.parse(iframe.contentDocument.body.textContent);
                if (response.code !== 200) {
                    showToast(response.error || '下载失败', 'error');
                }
            } catch (e) {
                // 如果无法解析为 JSON，说明可能是文件下载
                console.log('File download initiated');
            }
        };

        // 设置超时检查
        setTimeout(() => {
            document.body.removeChild(iframe);
        }, 5000);
    }

    // 删除文件
    deleteFile(fileId, fileName) {
        if (!confirm(`确定要删除文件 "${fileName}" 吗？`)) {
            return;
        }

        $.ajax({
            url: 'http://127.0.0.1:8111/Aspire/DeleteFile/',
            type: 'DELETE',
            dataType: 'json',
            data: {
                file_id: fileId
            },
            success: (response) => {
                if (response.code === 200) {
                    showToast('文件删除成功', 'success');
                    
                    // 更新类别文件数量显示
                    if (response.data && response.data.file_count !== undefined) {
                        // 更新顶部总数显示
                        document.getElementById('category_file_count').textContent = 
                            `共 ${response.data.file_count} 个文件`;
                        
                        // 更新左侧类别列表中的数量
                        const categoryBadge = document.querySelector(
                            `#category-${this.currentCategoryId} .badge-data-count`
                        );
                        if (categoryBadge) {
                            categoryBadge.textContent = response.data.file_count;
                        }
                    }
                    
                    // 刷新文件列表
                    this.loadFiles();
                } else {
                    showToast(response.error || '删除失败', 'error');
                }
            },
            error: (xhr, status, error) => {
                console.error('Delete error:', error);
                showToast('删除失败', 'error');
            }
        });
    }

    // 工具方法
    getFileIcon(filename) {
        const ext = filename.split('.').pop().toLowerCase();
        const icons = {
            pdf: 'bi-file-pdf',
            doc: 'bi-file-word',
            docx: 'bi-file-word',
            xls: 'bi-file-excel',
            xlsx: 'bi-file-excel',
            csv: 'bi-file-text',
            txt: 'bi-file-text',
            jpg: 'bi-file-image',
            jpeg: 'bi-file-image',
            png: 'bi-file-image',
            gif: 'bi-file-image'
        };
        return icons[ext] || 'bi-file-earmark';
    }

    // 静态初始化方法
    static init(containerId) {
        const container = document.getElementById(containerId);
        if (container) {
            return new FileManager({ container });
        }
        return null;
    }

}


class SimulationFileData {
    constructor() {
        // 初始化属性
        this.sim_currentCategoryId = null;
        this.sim_currentPage = 1;
        this.sim_pageSize = 10;
        // 上传相关属性
        this.sim_uploadQueue = [];
        this.sim_isUploading = false;
        this.sim_files = new Map();

        // 获取DOM元素
        this.sim_container = document.getElementById('simulationFiles');
        this.sim_categoryList = this.sim_container.querySelector('.categories-list');
        this.sim_dataTable = this.sim_container.querySelector('.main-data-table tbody');

        // 初始化
        this.loadSimCategories();
        // 绑定上传按钮事件
        this.bindSimUploadEvent();
        
    }

    // 绑定上传按钮事件
    bindSimUploadEvent() {
        const uploadBtn = document.querySelector('#sim-upload-btn');
        if (uploadBtn) {
            uploadBtn.addEventListener('click', () => this.showSimUploadModal());
        }
    }

    // 显示上传模态框
    showSimUploadModal() {
        // 检查是否选择了类别
        if (!this.sim_currentCategoryId) {
            showToast('请先选择一个类别', 'warning');
            return;
        }

        // 获取当前选中类别的名称
        const currentCategory = document.querySelector('.nav-link.active');
        const categoryName = currentCategory ? currentCategory.textContent.trim() : '';

        // 创建模态框 HTML
        const modalHtml = `
            <div class="modal fade" id="simUploadModal" tabindex="-1">
                <div class="modal-dialog modal-lg">
                    <div class="modal-content">
                        <div class="modal-header">
                            <h5 class="modal-title">上传文件</h5>
                            <button type="button" class="btn-close-custom" data-bs-dismiss="modal" aria-label="Close">
                                <i class="bi bi-x-lg"></i>
                            </button>
                        </div>
                        <div class="modal-body">
                            <div class="upload-area mb-4">
                                <div class="upload-dropzone" id="simUploadDropzone">
                                    <input type="file" id="simFileInput" multiple class="file-input" />
                                    <div class="upload-message">
                                        <i class="bi bi-cloud-arrow-up"></i>
                                        <p>拖拽文件到此处或点击选择文件</p>
                                        <small class="text-muted">支持常见文档、图片等格式</small>
                                    </div>
                                </div>
                            </div>
                            <div class="upload-list">
                                <div class="table-responsive">
                                    <table class="table table-hover align-middle">
                                        <thead>
                                            <tr>
                                                <th scope="col">文件名</th>
                                                <th scope="col" width="100">大小</th>
                                                <th scope="col" width="150">状态</th>
                                                <th scope="col" width="80">操作</th>
                                            </tr>
                                        </thead>
                                        <tbody id="simFileList">
                                        </tbody>
                                    </table>
                                </div>
                            </div>
                        </div>
                        <div class="modal-footer justify-content-between">
                            <div class="upload-stats">
                                已选择 <span id="simFileCount">0</span> 个文件
                            </div>
                            <div class="modal-actions">
                                <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">取消</button>
                                <button type="button" class="btn btn-primary" id="simStartUploadBtn">
                                    开始上传
                                </button>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        `;

        // 添加模态框到 body
        document.body.insertAdjacentHTML('beforeend', modalHtml);

        // 获取模态框元素
        const modalElement = document.getElementById('simUploadModal');

        // 初始化模态框事件
        this.initSimUploadEvents(modalElement);

        // 显示模态框
        const modal = new bootstrap.Modal(modalElement);
        modal.show();

        // 模态框关闭时清理
        modalElement.addEventListener('hidden.bs.modal', () => {
            this.sim_files.clear();
            this.sim_uploadQueue = [];
            modalElement.remove();
        });
    }

    // 初始化上传相关事件
    initSimUploadEvents(modal) {
        const dropzone = modal.querySelector('#simUploadDropzone');
        const fileInput = modal.querySelector('#simFileInput');
        const startUploadBtn = modal.querySelector('#simStartUploadBtn');
        const fileList = modal.querySelector('#simFileList');

        fileInput.addEventListener('change', (e) => {
            this.handleSimFileSelect(e.target.files);
        });

        dropzone.addEventListener('dragover', (e) => {
            e.preventDefault();
            dropzone.closest('.upload-area').classList.add('dragover');
        });

        dropzone.addEventListener('dragleave', (e) => {
            e.preventDefault();
            dropzone.closest('.upload-area').classList.remove('dragover');
        });

        dropzone.addEventListener('drop', (e) => {
            e.preventDefault();
            dropzone.closest('.upload-area').classList.remove('dragover');
            this.handleSimFileSelect(e.dataTransfer.files);
        });

        startUploadBtn.addEventListener('click', () => this.startSimUpload());

        // 添加文件列表的点击事件委托
        fileList.addEventListener('click', (e) => {
            const removeBtn = e.target.closest('.btn-remove-file');
            if (removeBtn) {
                const fileId = removeBtn.dataset.fileId;
                this.removeSimFile(fileId);
                
                // 如果没有待上传文件，禁用上传按钮
                if (Array.from(this.sim_files.values()).filter(f => f.status === 'pending').length === 0) {
                    startUploadBtn.disabled = true;
                }
            }
        });
    }

    // 处理文件选择
    handleSimFileSelect(fileList) {
        const files = Array.from(fileList);
        files.forEach(file => {
            const fileId = Math.random().toString(36).substr(2, 9);
            this.sim_files.set(fileId, {
                id: fileId,
                file: file,
                status: 'pending',
                progress: 0
            });

            // 将文件添加到上传队列
            this.sim_uploadQueue.push(file);
        });

        // 启用上传按钮
        const startUploadBtn = document.querySelector('#simStartUploadBtn');
        if (startUploadBtn) startUploadBtn.disabled = false;

        this.updateSimFileList();
        this.updateSimFileCount();
    }

    // 更新文件列表显示
    updateSimFileList() {
        const fileList = document.getElementById('simFileList');
        if (!fileList) return;

        fileList.innerHTML = Array.from(this.sim_files.values()).map(fileData => `
            <tr>
                <td>
                    <div class="file-info">
                        <i class="bi ${this.getSimFileIcon(fileData.file.name)}"></i>
                        <span>${fileData.file.name}</span>
                    </div>
                </td>
                <td>${this.formatSimFileSize(fileData.file.size)}</td>
                <td>
                    <div class="upload-status ${fileData.status}">
                        ${this.getSimStatusText(fileData.status)}
                    </div>
                </td>
                <td>
                    <button class="btn btn-remove-file" data-file-id="${fileData.id}">
                        <i class="bi bi-x-lg"></i>
                    </button>
                </td>
            </tr>
        `).join('');
    }

    // 更新文件计数
    updateSimFileCount() {
        const fileCount = document.getElementById('simFileCount');
        if (fileCount) {
            fileCount.textContent = this.sim_files.size;
        }
    }

    // 格式化文件大小
    formatSimFileSize(bytes) {
        if (bytes === 0) return '0 B';
        const k = 1024;
        const sizes = ['B', 'KB', 'MB', 'GB'];
        const i = Math.floor(Math.log(bytes) / Math.log(k));
        return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
    }

    // 获取状态文本
    getSimStatusText(status) {
        const statusMap = {
            pending: '待上传',
            uploading: '上传中',
            success: '已完成',
            error: '失败'
        };
        return statusMap[status] || status;
    }

    // 移除文件
    removeSimFile(fileId) {
        const fileData = this.sim_files.get(fileId);
        if (fileData) {
            // 从上传队列中移除
            this.sim_uploadQueue = this.sim_uploadQueue.filter(file => 
                file !== fileData.file
            );
        }
        this.sim_files.delete(fileId);
        this.updateSimFileList();
        this.updateSimFileCount();
    }

    // 开始上传文件
    async startSimUpload() {
        if (this.sim_isUploading) return;
        this.sim_isUploading = true;

        const startUploadBtn = document.querySelector('#simStartUploadBtn');
        if (startUploadBtn) startUploadBtn.disabled = true;

        try {
            // 获取待上传的文件
            this.sim_uploadQueue = Array.from(this.sim_files.values())
                .filter(fileInfo => fileInfo.status === 'pending');

            const totalFiles = this.sim_uploadQueue.length;
            let successCount = 0;
            let failedCount = 0;

            // 逐个上传文件
            for (const fileInfo of this.sim_uploadQueue) {
                try {
                    await this.uploadSimFile(fileInfo);
                    successCount++;
                } catch (error) {
                    console.error('文件上传失败:', error);
                    failedCount++;
                }
            }

            // 处理上传结果
            if (successCount > 0) {
                // 刷新文件列表
                this.loadSimFiles(this.sim_currentCategoryId);
                
                // 构建结果消息
                let message = `上传完成：${successCount} 个文件上传成功`;
                if (failedCount > 0) {
                    message += `，${failedCount} 个文件失败`;
                }
                
                showToast(message, failedCount > 0 ? 'warning' : 'success');

                // 如果全部成功，关闭模态框
                if (failedCount === 0) {
                    const uploadModal = bootstrap.Modal.getInstance(document.getElementById('simUploadModal'));
                    if (uploadModal) {
                        uploadModal.hide();
                    }
                    
                    // 清理上传数据
                    this.sim_files.clear();
                    this.sim_uploadQueue = [];
                    this.updateSimFileList();
                }
            }

        } catch (error) {
            console.error('上传过程出错:', error);
            showToast('上传过程出错', 'error');
        } finally {
            this.sim_isUploading = false;
            if (startUploadBtn) startUploadBtn.disabled = false;
        }
    }

    // 上传单个文件
    uploadSimFile(fileInfo) {
        return new Promise((resolve, reject) => {
            // 更新文件状态
            fileInfo.status = 'uploading';
            this.updateSimFileList();

            // 准备表单数据
            const formData = new FormData();
            formData.append('file', fileInfo.file);
            formData.append('category_id', this.sim_currentCategoryId);

            // 发送上传请求
            $.ajax({
                url: 'http://127.0.0.1:8111/Aspire/UploadFile/',
                type: 'POST',
                data: formData,
                processData: false,
                contentType: false,
                success: (response) => {
                    console.log('Upload response:', response);
                    
                    // 解析响应
                    const result = typeof response === 'string' ? JSON.parse(response) : response;
                    
                    if (result.code === 200) {
                        // 上传成功
                        fileInfo.status = 'success';
                        fileInfo.progress = 100;
                        fileInfo.id = result.data.file_id;
                        fileInfo.name = result.data.file_name;
                        fileInfo.path = result.data.file_path;
                        
                        showToast(`文件 ${fileInfo.file.name} 上传成功`, 'success');
                        resolve(result);
                    } else {
                        // 上传失败
                        fileInfo.status = 'error';
                        const errorMsg = result.error || '上传失败';
                        showToast(errorMsg, 'error');
                        reject(new Error(errorMsg));
                    }
                },
                error: (xhr, status, error) => {
                    console.error('Upload error:', {xhr, status, error});
                    
                    // 更新文件状态为错误
                    fileInfo.status = 'error';
                    
                    // 解析错误信息
                    let errorMsg = '上传失败';
                    try {
                        const response = JSON.parse(xhr.responseText);
                        errorMsg = response.error || errorMsg;
                    } catch (e) {
                        console.error('Error parsing response:', e);
                    }
                    
                    showToast(errorMsg, 'error');
                    reject(new Error(errorMsg));
                },
                complete: () => {
                    this.updateSimFileList();
                }
            });
        });
    }

    // 加载类别列表
    async loadSimCategories() {
        try {
            const response = await fetch('http://127.0.0.1:8111/Aspire/GetCategories/');
            const data = await response.json();
            if (data.categories) {
                this.renderSimCategories(data.categories);
                
                // 如果有类别，自动选择第一个并加载其文件
                if (data.categories.length > 0) {
                    this.sim_currentCategoryId = data.categories[0].id;
                    this.loadSimFiles(this.sim_currentCategoryId);
                }
            } else {
                console.error('Failed to load categories:', data);
            }
        } catch (error) {
            console.error('Error loading categories:', error);
        }
    }

    // 渲染类别列表
    renderSimCategories(categories) {
        if (!this.sim_categoryList) return;
    
        this.sim_categoryList.innerHTML = categories.map((category, index) => `
            <li class="nav-item">
                <a class="nav-link ${index === 0 ? 'active' : ''}" 
                   href="javascript:void(0);"
                   data-category-id="${category.id}">
                    <span class="category-name">${category.name}</span>
                </a>
            </li>
        `).join('');
    
        // 添加滚动阴影效果
        this.addSimScrollShadow();
        
        // 添加类别切换事件
        this.bindSimCategoryEvents();
    }
    
    // 添加滚动阴影效果
    addSimScrollShadow() {
        const tabsContainer = this.sim_categoryList.parentElement;
        if (!tabsContainer) return;
    
        // 检查是否需要显示滚动阴影
        const checkScroll = () => {
            const isScrollable = tabsContainer.scrollWidth > tabsContainer.clientWidth;
            tabsContainer.classList.toggle('has-scroll', isScrollable);
            
            // 检查滚动位置
            const isStart = tabsContainer.scrollLeft <= 0;
            const isEnd = tabsContainer.scrollLeft + tabsContainer.clientWidth >= tabsContainer.scrollWidth;
            
            tabsContainer.classList.toggle('shadow-start', !isStart);
            tabsContainer.classList.toggle('shadow-end', !isEnd);
        };
    
        // 初始检查
        checkScroll();
    
        // 监听滚动事件
        tabsContainer.addEventListener('scroll', checkScroll);
        
        // 监听窗口调整
        window.addEventListener('resize', checkScroll);
    }

    // 绑定类别点击事件
    bindSimCategoryEvents() {
        this.sim_categoryList.querySelectorAll('.nav-link').forEach(link => {
            link.addEventListener('click', (e) => {
                e.preventDefault();
                
                // 更新激活状态
                this.sim_categoryList.querySelectorAll('.nav-link')
                    .forEach(l => l.classList.remove('active'));
                link.classList.add('active');

                // 加载该类别的文件
                const categoryId = link.dataset.categoryId;
                this.sim_currentCategoryId = categoryId;
                this.loadSimFiles(categoryId);
            });
        });
    }

    // 加载文件列表
    async loadSimFiles(categoryId) {
        try {
            const response = await fetch(
                `http://127.0.0.1:8111/Aspire/GetFiles/?category_id=${categoryId}&page=${this.sim_currentPage}&page_size=${this.sim_pageSize}`
            );
            const data = await response.json();

            if (data.code === 200) {
                this.renderSimFiles(data.data);
            } else {
                console.error('Failed to load files:', data);
            }
        } catch (error) {
            console.error('Error loading files:', error);
        }
    }

    // 渲染文件列表
    renderSimFiles(data) {
        const files = data.files || [];
        this.sim_dataTable.innerHTML = files.map(file => `
            <tr>
                <td class="checkbox-col">
                    <div class="checkbox-wrapper">
                        <input type="checkbox" class="form-check-input" 
                               data-file-id="${file.id}">
                    </div>
                </td>
                <td>
                    <div class="file-name">
                        <i class="bi ${this.getSimFileIcon(file.name)}"></i>
                        <span title="${file.name}">${file.name}</span>
                    </div>
                </td>
                <td><span class="type-badge ${file.type?.toLowerCase()}">
                    ${file.type || this.getSimFileType(file.name)}
                </span></td>
                <td>${file.update_time}</td>
            </tr>
        `).join('');
    }

    // 获取文件图标
    getSimFileIcon(filename) {
        const ext = filename.split('.').pop().toLowerCase();
        const icons = {
            csv: 'bi-file-text',
            xlsx: 'bi-file-excel',
            json: 'bi-file-code'
        };
        return icons[ext] || 'bi-file-earmark';
    }

    // 获取文件类型
    getSimFileType(filename) {
        return filename.split('.').pop().toUpperCase();
    }
}


//用于实时信息库的初始化
function initFileManager() {
    if (document.querySelector('.main-table-container')) {  // 检查相关容器是否存在
        window.fileManager = new FileManager();
    }
}
window.initFileManager = initFileManager;
document.addEventListener('DOMContentLoaded', initFileManager);

// 推演的初始化
function ininSimFileManager() {
    if (document.querySelector('.data-table-container')) {  // 检查相关容器是否存在
        window.fileManager = new SimulationFileData();
    }
}
window.ininSimFileManager = ininSimFileManager;
document.addEventListener('DOMContentLoaded', ininSimFileManager);



// 显示提示消息
function showToast(message, type = 'info') {
    const toast = document.createElement('div');
    toast.className = `toast-message toast-${type}`;
    toast.innerHTML = `
        <div class="toast-content">
            <i class="bi bi-info-circle"></i>
            <span>${message}</span>
        </div>
    `;
    
    document.body.appendChild(toast);
    setTimeout(() => toast.classList.add('show'), 10);
    
    setTimeout(() => {
        toast.classList.remove('show');
        setTimeout(() => toast.remove(), 300);
    }, 3000);
}


