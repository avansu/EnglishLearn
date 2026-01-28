# Implementation Plan

- [x] 1. 增强数据库层以支持数据集过滤的统计信息


  - 修改 `Database.get_statistics()` 方法，添加 `dataset_name` 可选参数
  - 实现按数据集过滤的总词条数、已学习数、错误数查询
  - 实现按数据集计算学习进度百分比
  - 确保 NULL dataset_name 的词条在"全部"视图中正确统计
  - _Requirements: 4.1, 4.2, 4.3, 4.4, 4.5_



- [ ] 2. 增强应用控制器以支持数据集过滤
  - 修改 `AppController.get_statistics()` 方法，添加 `dataset_name` 可选参数
  - 将数据集过滤参数传递给 `Database.get_statistics()`


  - 确保控制器正确处理 None 值（表示"全部"数据集）
  - _Requirements: 4.1, 4.2, 4.3, 4.4, 4.5_

- [ ] 3. 实现主窗口的数据集选择器UI组件
  - 在主窗口按钮区域上方添加数据集选择框架
  - 创建标签"数据集:"和只读下拉列表组件
  - 设置下拉列表默认值为"全部"


  - 绑定下拉列表选择事件到 `_on_dataset_changed()` 方法
  - 实现 `_update_dataset_list()` 方法，从数据库获取并更新数据集列表
  - 确保数据集列表包含"全部"选项和所有数据集名称（按字母顺序）
  - _Requirements: 2.1, 2.2, 2.3, 2.4, 2.5_

- [x] 4. 实现数据集选择变化的事件处理


  - 实现 `_on_dataset_changed()` 方法
  - 获取当前选择的数据集名称
  - 将"全部"选项转换为 None 值传递给控制器
  - 调用 `_update_statistics()` 更新统计信息显示
  - 确保UI响应流畅，无明显延迟


  - _Requirements: 3.1, 3.2, 3.4, 3.5_

- [ ] 5. 修改统计信息更新逻辑以支持数据集过滤
  - 修改 `_update_statistics()` 方法，获取当前选择的数据集
  - 将数据集过滤参数传递给 `controller.get_statistics()`
  - 确保统计信息（总数、已学习、错误、进度）正确反映选定数据集
  - 更新进度条显示以反映选定数据集的进度
  - _Requirements: 4.1, 4.2, 4.3, 4.4, 4.5_



- [ ] 6. 增强导入文档功能以支持数据集命名
  - 修改 `_on_import_document()` 方法，在文件选择后显示数据集命名对话框
  - 从文件路径提取文件名作为默认数据集名称
  - 从数据库获取已有数据集列表
  - 使用 `simpledialog.askstring()` 显示对话框，包含默认名称和已有数据集列表



  - 处理用户取消输入的情况（使用默认文件名）
  - 将数据集名称传递给 `controller.import_document()`
  - 在导入成功后调用 `_update_dataset_list()` 更新数据集列表
  - _Requirements: 1.1, 1.2, 1.3, 1.4, 1.5, 5.1, 5.2, 5.3_

- [ ] 7. 修改学习会话启动逻辑以支持数据集过滤
  - 修改 `_on_start_learning()` 方法，获取当前选择的数据集
  - 将数据集过滤参数传递给 `controller.start_learning_session()`
  - 修改 `_on_restart_learning()` 方法，传递数据集过滤参数
  - 确保学习会话仅包含选定数据集的词条
  - 处理空数据集的情况，显示友好的错误提示
  - _Requirements: 3.1, 3.2, 3.3_

- [ ] 8. 确保数据集选择在导入后自动更新
  - 在 `_on_import_document()` 成功导入后调用 `_update_dataset_list()`
  - 确保新导入的数据集立即出现在下拉列表中
  - 保持当前选择的数据集（如果仍然存在）
  - 如果当前选择的数据集不在新列表中，重置为"全部"
  - _Requirements: 2.5, 5.5_

- [ ]* 9. 添加错误处理和用户反馈
  - 在 `_on_start_learning()` 中检查选定数据集是否有词条
  - 如果数据集为空，显示警告消息"该数据集没有可用的词条"
  - 在导入成功消息中包含数据集名称
  - 处理数据集名称包含特殊字符的情况
  - 确保所有错误消息清晰友好
  - _Requirements: 1.4, 5.3_

- [ ]* 10. 编写单元测试验证核心功能
  - 测试 `Database.get_statistics()` 的数据集过滤功能
  - 测试 `Database.get_all_entries()` 的数据集过滤功能
  - 测试 `Database.get_datasets()` 返回正确的数据集列表
  - 测试导入到新数据集和现有数据集的行为
  - 测试 NULL dataset_name 的词条在"全部"视图中的处理
  - _Requirements: 1.1, 2.1, 3.1, 4.1, 5.1_
