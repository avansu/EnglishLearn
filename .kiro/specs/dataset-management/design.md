# Design Document

## Overview

数据集管理功能为中英文学习助手应用提供了组织和管理不同批次学习内容的能力。该功能通过在导入时为词条分配数据集名称，并在学习时提供数据集过滤，使用户能够更有效地管理和学习不同来源或主题的内容。

核心设计原则：
- **最小侵入性**: 在现有代码基础上进行扩展，避免大规模重构
- **向后兼容**: 支持没有数据集名称的旧数据
- **用户友好**: 提供直观的UI交互，减少用户操作步骤
- **性能优化**: 使用数据库索引确保数据集过滤的高效性

## Architecture

### 系统架构图

```mermaid
graph TB
    UI[Main Window UI] --> Controller[App Controller]
    UI --> DatasetSelector[Dataset Selector Component]
    Controller --> Database[Database Layer]
    Controller --> Parser[Document Parser]
    DatasetSelector --> Database
    
    subgraph "Data Flow"
        Import[Import Document] --> SetName[Set Dataset Name]
        SetName --> SaveEntries[Save Entries with Dataset]
        SaveEntries --> UpdateSelector[Update Dataset List]
    end
    
    subgraph "Learning Flow"
        SelectDataset[Select Dataset] --> FilterEntries[Filter Entries]
        FilterEntries --> StartSession[Start Learning Session]
        StartSession --> UpdateStats[Update Statistics]
    end
```

### 组件交互流程

1. **导入流程**:
   - 用户选择Word文档 → 系统弹出数据集命名对话框 → 用户输入/确认名称 → 解析文档 → 保存词条（带数据集名称）→ 更新数据集列表

2. **学习流程**:
   - 用户选择数据集 → 系统过滤词条 → 更新统计信息 → 用户开始学习 → 系统仅加载选定数据集的词条

## Components and Interfaces

### 1. Database Layer Enhancement

#### 修改内容
- `get_all_entries()` 方法已支持 `dataset_name` 参数进行过滤
- `get_datasets()` 方法已实现，返回所有唯一的数据集名称
- `get_statistics()` 方法需要增强以支持数据集过滤

#### 新增方法

```python
def get_statistics(self, dataset_name: Optional[str] = None) -> dict:
    """
    获取统计信息，支持按数据集过滤
    
    Args:
        dataset_name: 数据集名称，None表示全部数据集
        
    Returns:
        统计信息字典
    """
```

#### 数据库查询优化
- 使用现有的 `idx_dataset_name` 索引确保查询性能
- 所有统计查询都支持 WHERE 子句过滤数据集

### 2. App Controller Enhancement

#### 修改内容
- `import_document()` 方法已支持 `dataset_name` 参数
- `start_learning_session()` 方法已支持 `dataset_name` 参数
- `restart_learning()` 方法已支持 `dataset_name` 参数

#### 新增方法

```python
def get_statistics(self, dataset_name: Optional[str] = None) -> dict:
    """
    获取统计信息，支持按数据集过滤
    
    Args:
        dataset_name: 数据集名称，None表示全部数据集
        
    Returns:
        统计信息字典
    """
```

### 3. Main Window UI Enhancement

#### 数据集选择器组件

**位置**: 导入按钮上方，统计信息下方

**组件结构**:
```python
# 数据集选择区域
dataset_frame = ttk.Frame(button_container)
dataset_label = ttk.Label(dataset_frame, text="数据集:")
dataset_combo = ttk.Combobox(dataset_frame, state="readonly")
```

**交互行为**:
- 下拉列表显示 "全部" + 所有数据集名称（按字母顺序）
- 选择变化时触发 `_on_dataset_changed()` 事件
- 自动更新统计信息和进度条

#### 导入对话框增强

**对话框内容**:
```
标题: 数据集名称
内容: 
  请输入数据集名称（用于区分不同批次的数据）：
  
  已有数据集: [dataset1, dataset2, ...]
  
  默认使用文件名: [filename]
  
输入框: [预填充文件名]
按钮: [确定] [取消]
```

**交互逻辑**:
- 默认值为文件名（不含扩展名）
- 显示已有数据集列表供参考
- 用户可以输入新名称或选择已有名称
- 取消时使用默认文件名

### 4. Statistics Display Enhancement

#### 修改内容
- `_update_statistics()` 方法需要传递当前选择的数据集
- 统计信息仅反映选定数据集的数据

#### 实现逻辑
```python
def _update_statistics(self):
    """更新统计信息显示"""
    selected_dataset = self.dataset_var.get()
    dataset_filter = None if selected_dataset == "全部" else selected_dataset
    
    stats = self.controller.get_statistics(dataset_name=dataset_filter)
    # 更新UI显示
```

## Data Models

### Entry Model
已有的 Entry 模型包含 `dataset_name` 字段，无需修改：

```python
class Entry:
    def __init__(self, chinese: str, english: str, 
                 entry_id: Optional[int] = None,
                 error_count: int = 0,
                 user_translation: Optional[str] = None,
                 dataset_name: Optional[str] = None,  # 已存在
                 ...):
```

### Database Schema
已有的数据库表结构包含 `dataset_name` 列和索引，无需修改：

```sql
CREATE TABLE entries (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    chinese TEXT NOT NULL,
    english TEXT NOT NULL,
    user_translation TEXT,
    dataset_name TEXT,  -- 已存在
    error_count INTEGER DEFAULT 0,
    is_learned INTEGER DEFAULT 0,
    last_error_date DATETIME,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_dataset_name ON entries(dataset_name);  -- 已存在
```

## Error Handling

### 导入阶段错误处理

1. **空数据集名称**
   - 场景: 用户取消输入或输入空字符串
   - 处理: 使用文件名作为默认数据集名称
   - 用户反馈: 无需提示，静默处理

2. **重复数据集名称**
   - 场景: 用户输入已存在的数据集名称
   - 处理: 将新词条添加到现有数据集
   - 用户反馈: 导入成功后显示 "成功导入 X 个词条到数据集「名称」"

3. **特殊字符处理**
   - 场景: 数据集名称包含特殊字符
   - 处理: 允许所有字符，由数据库处理
   - 限制: 无特殊限制

### 学习阶段错误处理

1. **空数据集**
   - 场景: 选择的数据集没有词条
   - 处理: 在开始学习时检查词条数量
   - 用户反馈: 显示警告 "该数据集没有可用的词条"

2. **数据集被删除**
   - 场景: 选择的数据集在学习过程中被清空
   - 处理: 保持当前选择，统计显示为0
   - 用户反馈: 统计信息自动更新

### 数据一致性

1. **孤立词条处理**
   - 场景: 词条的 dataset_name 为 NULL
   - 处理: 在 "全部" 视图中显示，不在任何具体数据集中显示
   - 迁移: 可选的数据迁移脚本为旧数据设置默认数据集名称

2. **数据集列表更新**
   - 场景: 导入新数据集或删除所有词条
   - 处理: 实时查询数据库获取最新列表
   - 性能: 使用 DISTINCT 查询，有索引支持

## Testing Strategy

### Unit Tests

1. **Database Layer Tests**
   ```python
   def test_get_all_entries_with_dataset_filter():
       # 测试按数据集过滤词条
       
   def test_get_datasets():
       # 测试获取数据集列表
       
   def test_get_statistics_with_dataset_filter():
       # 测试按数据集统计
   ```

2. **Controller Tests**
   ```python
   def test_import_with_dataset_name():
       # 测试带数据集名称的导入
       
   def test_start_learning_with_dataset_filter():
       # 测试按数据集开始学习
   ```

### Integration Tests

1. **导入流程测试**
   - 导入新数据集
   - 导入到现有数据集
   - 取消数据集命名

2. **学习流程测试**
   - 选择特定数据集学习
   - 选择"全部"学习
   - 切换数据集后统计更新

3. **边界条件测试**
   - 空数据集
   - 单个词条数据集
   - 大量数据集（性能测试）

### Manual Testing Checklist

- [ ] 导入文档时显示数据集命名对话框
- [ ] 数据集列表正确显示所有数据集
- [ ] 选择数据集后统计信息正确更新
- [ ] 学习时仅显示选定数据集的词条
- [ ] 导入到现有数据集时词条正确添加
- [ ] "全部"选项显示所有数据集的词条
- [ ] 数据集切换时UI响应流畅

## Implementation Notes

### 优先级

1. **高优先级**
   - Database.get_statistics() 方法增强（支持数据集过滤）
   - AppController.get_statistics() 方法增强
   - MainWindow 数据集选择器UI
   - MainWindow 导入对话框增强

2. **中优先级**
   - 统计信息更新逻辑
   - 学习会话数据集过滤
   - 错误处理和用户反馈

3. **低优先级**
   - 数据迁移脚本（为旧数据设置默认数据集）
   - 性能优化（如果需要）
   - 高级功能（数据集重命名、合并等）

### 向后兼容性

- 旧数据（dataset_name 为 NULL）在"全部"视图中可见
- 可选提供数据迁移脚本为旧数据设置默认数据集名称
- 所有现有功能保持不变

### 性能考虑

- 数据集列表查询使用 DISTINCT，有索引支持
- 统计查询使用 WHERE 子句过滤，有索引支持
- UI更新采用事件驱动，避免不必要的刷新
- 数据集列表缓存在UI组件中，仅在导入后更新
