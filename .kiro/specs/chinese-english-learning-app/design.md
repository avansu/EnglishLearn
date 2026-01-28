# 设计文档

## 概述

中英文学习应用是一个基于Python的桌面应用程序，使用Tkinter作为GUI框架，python-docx库处理Word文档，SQLite作为本地数据库存储学习数据。应用采用MVC（Model-View-Controller）架构模式，确保代码的可维护性和可扩展性。

## 架构

### 技术栈

- **GUI框架**: Tkinter（Python标准库，跨平台支持）
- **Word文档处理**: python-docx（支持.docx格式）
- **数据存储**: SQLite（轻量级本地数据库）
- **Python版本**: Python 3.8+

### 架构模式

应用采用MVC架构：

```
┌─────────────────────────────────────────┐
│              View Layer                 │
│  (Tkinter GUI Components)               │
│  - MainWindow                           │
│  - LearningFrame                        │
│  - ReviewFrame                          │
└──────────────┬──────────────────────────┘
               │
               ↓
┌─────────────────────────────────────────┐
│          Controller Layer               │
│  - AppController                        │
│  - LearningController                   │
│  - ReviewController                     │
└──────────────┬──────────────────────────┘
               │
               ↓
┌─────────────────────────────────────────┐
│           Model Layer                   │
│  - Entry (词条模型)                      │
│  - LearningSession (学习会话)            │
│  - Database (数据访问)                   │
│  - DocumentParser (文档解析)             │
└─────────────────────────────────────────┘
```

## 组件和接口

### 1. Model层组件

#### Entry类
表示一个中英文词条。

```python
class Entry:
    id: int
    chinese: str
    english: str
    error_count: int
    last_error_date: datetime
    created_at: datetime
```

#### LearningSession类
管理一次学习会话的状态。

```python
class LearningSession:
    entries: List[Entry]
    current_index: int
    correct_count: int
    incorrect_count: int
    
    def get_current_entry() -> Entry
    def submit_answer(user_input: str) -> bool
    def move_next() -> bool
    def get_statistics() -> dict
```

#### Database类
处理所有数据库操作。

```python
class Database:
    def __init__(db_path: str)
    def create_tables()
    def save_entry(entry: Entry) -> int
    def get_all_entries() -> List[Entry]
    def get_error_entries() -> List[Entry]
    def update_entry(entry: Entry)
    def delete_entry(entry_id: int)
    def increment_error_count(entry_id: int)
    def decrement_error_count(entry_id: int)
```

#### DocumentParser类
解析Word文档并提取词条。

```python
class DocumentParser:
    def parse_docx(file_path: str) -> List[Entry]
    def _extract_entries(content: str) -> List[Entry]
```

### 2. Controller层组件

#### AppController类
主控制器，协调整个应用的流程。

```python
class AppController:
    def __init__(database: Database)
    def import_document(file_path: str) -> int
    def start_learning_session(entries: List[Entry]) -> LearningSession
    def start_review_session() -> LearningSession
    def get_error_entries() -> List[Entry]
    def remove_entry(entry_id: int)
```

#### LearningController类
管理学习会话的逻辑。

```python
class LearningController:
    def __init__(session: LearningSession, database: Database)
    def check_answer(user_input: str) -> tuple[bool, str]
    def handle_correct_answer()
    def handle_incorrect_answer()
    def get_progress() -> dict
```

### 3. View层组件

#### MainWindow类
应用主窗口。

```python
class MainWindow:
    def __init__(controller: AppController)
    def show_import_button()
    def show_start_learning_button()
    def show_review_button()
    def open_learning_frame()
    def open_review_frame()
```

#### LearningFrame类
学习界面框架。

```python
class LearningFrame:
    def __init__(parent, controller: LearningController)
    def display_chinese(text: str)
    def get_user_input() -> str
    def show_feedback(is_correct: bool, correct_answer: str)
    def update_progress(current: int, total: int)
    def show_statistics(stats: dict)
```

#### ReviewFrame类
错误词条复习界面。

```python
class ReviewFrame:
    def __init__(parent, controller: AppController)
    def display_error_entries(entries: List[Entry])
    def start_review_session()
    def remove_entry(entry_id: int)
```

## 数据模型

### 数据库Schema

#### entries表
存储所有词条信息。

```sql
CREATE TABLE entries (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    chinese TEXT NOT NULL,
    english TEXT NOT NULL,
    error_count INTEGER DEFAULT 0,
    last_error_date DATETIME,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_error_count ON entries(error_count DESC);
```

### 文档格式约定

Word文档应遵循以下格式之一：

**格式1：每行一个词条，中英文用分隔符分开**
```
苹果 - apple
香蕉 - banana
橙子 - orange
```

**格式2：表格格式**
```
| 中文 | 英文   |
|------|--------|
| 苹果 | apple  |
| 香蕉 | banana |
```

应用将自动检测并解析这两种格式。

## 错误处理

### 文档导入错误
- **文件不存在**: 显示"文件未找到"错误对话框
- **格式不支持**: 显示"仅支持.docx格式"错误对话框
- **文档为空**: 显示"文档中没有找到有效词条"警告
- **解析失败**: 显示"文档格式不正确，请检查格式"错误

### 数据库错误
- **连接失败**: 尝试重新创建数据库文件
- **写入失败**: 显示错误消息并记录日志
- **数据损坏**: 提供数据库修复或重置选项

### 用户输入错误
- **空输入**: 提示用户输入不能为空
- **特殊字符**: 自动清理和标准化输入

## 测试策略

### 单元测试
- **Model层**: 测试Entry、LearningSession、Database的核心逻辑
- **DocumentParser**: 测试各种文档格式的解析能力
- **Controller层**: 测试业务逻辑和数据流

### 集成测试
- 测试完整的学习流程：导入→学习→错误记录→复习
- 测试数据库持久化和数据一致性
- 测试GUI与Controller的交互

### 用户验收测试场景
1. 导入包含20个词条的Word文档
2. 完成一次学习会话，故意答错5个
3. 查看错误词条列表
4. 开始错误词条复习会话
5. 验证统计数据的准确性

### 测试数据
准备多个测试用Word文档：
- 小文档（5-10个词条）
- 中等文档（50-100个词条）
- 大文档（500+个词条）
- 包含特殊字符的文档
- 格式不规范的文档

## 用户界面设计

### 主窗口布局
```
┌─────────────────────────────────────┐
│  中英文学习应用                      │
├─────────────────────────────────────┤
│                                     │
│     [导入Word文档]                   │
│                                     │
│     [开始学习]                       │
│                                     │
│     [复习错误词条]                   │
│                                     │
│     统计信息：                       │
│     总词条数: 0                      │
│     错误词条数: 0                    │
│                                     │
└─────────────────────────────────────┘
```

### 学习界面布局
```
┌─────────────────────────────────────┐
│  学习模式          进度: 5/20        │
├─────────────────────────────────────┤
│                                     │
│  中文:                               │
│  ┌─────────────────────────────┐   │
│  │      苹果                    │   │
│  └─────────────────────────────┘   │
│                                     │
│  请输入英文翻译:                     │
│  ┌─────────────────────────────┐   │
│  │                             │   │
│  └─────────────────────────────┘   │
│                                     │
│         [提交] [跳过]                │
│                                     │
│  反馈区域:                           │
│  ┌─────────────────────────────┐   │
│  │                             │   │
│  └─────────────────────────────┘   │
│                                     │
└─────────────────────────────────────┘
```

### 复习界面布局
```
┌─────────────────────────────────────┐
│  错误词条复习                        │
├─────────────────────────────────────┤
│  错误词条列表 (按错误次数排序)        │
│  ┌─────────────────────────────┐   │
│  │ 中文    英文    错误次数  操作│   │
│  │ 苹果    apple      3     [删除]│   │
│  │ 香蕉    banana     2     [删除]│   │
│  │ 橙子    orange     1     [删除]│   │
│  └─────────────────────────────┘   │
│                                     │
│     [开始复习所有错误词条]           │
│                                     │
└─────────────────────────────────────┘
```

## 性能考虑

- **大文档处理**: 使用分批加载，避免一次性加载过多词条到内存
- **数据库查询优化**: 在error_count字段上创建索引
- **GUI响应性**: 文档解析和数据库操作在后台线程执行，避免阻塞UI
- **内存管理**: 学习会话结束后及时释放词条列表

## 扩展性设计

### 未来可能的功能扩展
- 支持.doc格式（使用pywin32或其他库）
- 支持多种分隔符和文档格式
- 添加语音朗读功能
- 支持图片词卡
- 导出学习报告
- 云同步功能
- 多用户支持

### 插件化设计
- DocumentParser可以扩展支持更多文档格式
- 可以添加不同的学习模式（选择题、填空题等）
- 可以自定义评分算法
