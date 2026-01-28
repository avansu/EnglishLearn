# 设计文档 - 独立笔记功能

## 概述

独立笔记功能为中英文学习应用添加了一个独立的记事本工具。用户可以通过主界面的"笔记管理"按钮进入专门的笔记管理窗口，在该窗口中可以自由添加、查看、编辑和删除笔记。笔记数据存储在独立的数据库表中，不与词条关联。

## 架构

### 系统层次

```
主界面 (MainWindow)
    ↓ [笔记管理按钮]
笔记管理界面 (NoteFrame)
    ├── 笔记列表 (左侧)
    └── 笔记详情/编辑 (右侧)
         ↓
模型层 (Models)
    ├── Note (笔记模型)
    └── Database (数据库操作)
         ↓
数据层 (Data)
    └── SQLite数据库
        └── notes表 (独立笔记)
```

### 数据流

1. **打开笔记管理流程**:
   - 用户点击主界面"笔记管理"按钮
   - 打开NoteFrame窗口
   - 加载所有笔记到左侧列表

2. **添加笔记流程**:
   - 用户点击"添加笔记"按钮
   - 右侧显示空白编辑区
   - 用户输入标题和内容
   - 点击保存按钮
   - Database保存到notes表
   - 刷新笔记列表

3. **编辑笔记流程**:
   - 用户在左侧选择笔记
   - 右侧显示笔记内容
   - 用户点击"编辑"按钮
   - 内容变为可编辑状态
   - 用户修改后点击保存
   - Database更新笔记
   - 刷新笔记列表

4. **删除笔记流程**:
   - 用户选择笔记
   - 点击删除按钮
   - 显示确认对话框
   - Database删除笔记
   - 刷新笔记列表

## 组件和接口

### 1. Note模型 (models/note.py)

```python
class Note:
    """独立笔记数据模型"""
    
    def __init__(self, 
                 title: str,
                 content: str,
                 note_id: Optional[int] = None,
                 created_at: Optional[datetime] = None,
                 updated_at: Optional[datetime] = None):
        self.id = note_id
        self.title = title
        self.content = content
        self.created_at = created_at or datetime.now()
        self.updated_at = updated_at or datetime.now()
```

### 2. Database扩展 (models/database.py)

添加独立笔记相关方法：

```python
# 表创建
def create_notes_table(self):
    """创建独立笔记表"""
    
# 笔记操作
def save_note(self, note: Note) -> int:
    """保存笔记，返回笔记ID"""
    
def get_all_notes(self) -> List[Note]:
    """获取所有笔记，按更新时间倒序"""
    
def get_note_by_id(self, note_id: int) -> Optional[Note]:
    """根据ID获取笔记"""
    
def update_note(self, note: Note):
    """更新笔记"""
    
def delete_note(self, note_id: int):
    """删除笔记"""
```

### 3. MainWindow扩展 (views/main_window.py)

在次要操作按钮组中添加"笔记管理"按钮：

```python
note_btn = ttk.Button(
    secondary_buttons,
    text="📝  笔记管理",
    command=self._on_note_management,
    bootstyle="info-outline",
    width=7
)

def _on_note_management(self):
    """打开笔记管理界面"""
```

### 4. NoteFrame (views/note_frame.py)

新建笔记管理界面类：

```python
class NoteFrame:
    """笔记管理界面类"""
    
    def __init__(self, window, controller, on_complete_callback):
        """初始化笔记管理界面"""
        
    def _create_widgets(self):
        """创建UI组件"""
        # 左侧：笔记列表
        # 右侧：笔记详情/编辑区
        
    def _load_notes(self):
        """加载笔记列表"""
        
    def _on_note_selected(self, event):
        """笔记选择事件"""
        
    def _on_add_note(self):
        """添加笔记"""
        
    def _on_edit_note(self):
        """编辑笔记"""
        
    def _on_save_note(self):
        """保存笔记"""
        
    def _on_delete_note(self):
        """删除笔记"""
```

## 数据模型

### notes表结构

```sql
CREATE TABLE notes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    content TEXT NOT NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
)

CREATE INDEX idx_notes_updated_at ON notes(updated_at DESC);
```

**字段说明**:
- `id`: 笔记唯一标识符
- `title`: 笔记标题
- `content`: 笔记内容文本
- `created_at`: 创建时间戳
- `updated_at`: 最后修改时间戳

**索引**:
- `idx_notes_updated_at`: 加速按更新时间排序查询

## UI设计

### 笔记管理界面布局

```
┌─────────────────────────────────────────────────────────┐
│  📝 笔记管理                              [返回主页]    │
├──────────────────┬──────────────────────────────────────┤
│  笔记列表        │  笔记详情                            │
│  [+ 添加笔记]    │  ┌────────────────────────────────┐  │
│                  │  │ 标题: [________________]       │  │
│  ┌────────────┐  │  └────────────────────────────────┘  │
│  │学习心得    │  │                                      │
│  │2025-01-23  │  │  内容:                               │
│  └────────────┘  │  ┌────────────────────────────────┐  │
│  ┌────────────┐  │  │                                │  │
│  │单词记忆技巧│  │  │                                │  │
│  │2025-01-22  │  │  │                                │  │
│  └────────────┘  │  │                                │  │
│  ┌────────────┐  │  │                                │  │
│  │语法笔记    │  │  │                                │  │
│  │2025-01-21  │  │  └────────────────────────────────┘  │
│  └────────────┘  │                                      │
│                  │  创建: 2025-01-23 14:30              │
│                  │  修改: 2025-01-23 15:45              │
│                  │                                      │
│                  │  [编辑] [保存] [删除]                │
└──────────────────┴──────────────────────────────────────┘
```

### UI组件规格

1. **笔记列表 (左侧)**:
   - 使用Listbox或Treeview组件
   - 显示标题和更新时间
   - 支持单选
   - 固定宽度约250像素
   - 顶部有"添加笔记"按钮

2. **笔记详情区 (右侧上部)**:
   - 标题输入框（Entry组件）
   - 内容输入框（Text组件，多行）
   - 显示创建时间和修改时间

3. **操作按钮 (右侧下部)**:
   - 编辑按钮：切换编辑模式
   - 保存按钮：保存笔记
   - 删除按钮：删除笔记

## 错误处理

### 数据库错误

```python
try:
    self.database.save_note(note)
    messagebox.showinfo("成功", "笔记保存成功！")
except sqlite3.Error as e:
    messagebox.showerror("错误", f"保存笔记失败: {str(e)}")
```

### 输入验证

```python
def _on_save_note(self):
    title = self.title_entry.get().strip()
    content = self.content_text.get("1.0", "end-1c").strip()
    
    if not title:
        messagebox.showwarning("提示", "标题不能为空")
        return
    
    if not content:
        messagebox.showwarning("提示", "内容不能为空")
        return
    
    if len(title) > 100:
        messagebox.showwarning("提示", "标题不能超过100字符")
        return
```

### 异常场景

1. **空标题或内容**: 提示用户输入
2. **数据库连接失败**: 捕获异常并显示友好错误消息
3. **标题过长**: 限制最大长度并提示用户

## 测试策略

### 单元测试

1. **Note模型测试**:
   - 测试Note对象创建
   - 测试默认时间戳生成

2. **Database笔记方法测试**:
   - 测试save_note保存功能
   - 测试get_all_notes查询功能
   - 测试update_note更新功能
   - 测试delete_note删除功能

### 集成测试

1. **笔记管理界面功能**:
   - 测试打开笔记管理界面
   - 测试添加笔记流程
   - 测试编辑笔记流程
   - 测试删除笔记流程
   - 测试笔记列表刷新

### 手动测试场景

1. 从主界面点击"笔记管理"按钮，验证界面打开
2. 点击"添加笔记"，输入标题和内容，验证保存成功
3. 选择一个笔记，验证右侧显示笔记详情
4. 点击"编辑"，修改内容，验证保存成功
5. 删除一个笔记，验证删除成功
6. 关闭应用重新打开，验证笔记持久化
7. 测试空标题和空内容的验证提示

## 性能考虑

1. **查询优化**:
   - 在updated_at上创建索引加速排序查询
   - 一次性加载所有笔记（假设笔记数量不会太多）

2. **UI响应**:
   - 笔记列表使用虚拟滚动（如果笔记数量很大）
   - 编辑模式切换流畅

3. **内存管理**:
   - 只在需要时加载笔记内容
   - 及时释放不用的数据

## 未来扩展

1. **笔记搜索**: 支持按标题或内容搜索笔记
2. **笔记分类**: 支持为笔记添加标签或分类
3. **笔记导出**: 支持导出笔记为文本或Markdown文件
4. **富文本编辑**: 支持格式化文本、图片等
5. **笔记排序**: 支持按创建时间、修改时间、标题排序
6. **笔记备份**: 支持笔记数据备份和恢复
