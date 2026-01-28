# 实现计划

- [x] 1. 设置项目结构和依赖



  - 创建项目目录结构（models/、views/、controllers/、utils/）
  - 创建requirements.txt文件，包含python-docx依赖
  - 创建主入口文件main.py

  - _需求: 6.1_

- [x] 2. 实现数据模型层


  - _需求: 4.2, 4.3_

- [x] 2.1 创建Entry数据模型


  - 实现Entry类，包含id、chinese、english、error_count、last_error_date、created_at属性
  - 实现Entry的初始化和字符串表示方法
  - _需求: 4.2_

- [ ] 2.2 实现Database类
  - 实现SQLite数据库连接和初始化
  - 实现create_tables方法创建entries表和索引
  - 实现save_entry方法保存新词条
  - 实现get_all_entries方法获取所有词条
  - 实现get_error_entries方法获取错误词条（按error_count降序）
  - 实现update_entry、delete_entry方法
  - 实现increment_error_count和decrement_error_count方法
  - _需求: 4.3, 4.5, 5.4_


- [ ]* 2.3 编写数据模型单元测试
  - 测试Entry类的创建和属性访问


  - 测试Database的CRUD操作
  - 测试错误计数的增减逻辑
  - _需求: 4.2, 4.3_

- [ ] 3. 实现文档解析功能
  - _需求: 1.1, 1.2_

- [ ] 3.1 创建DocumentParser类
  - 实现parse_docx方法读取.docx文件
  - 实现_extract_entries方法解析分隔符格式（中文 - 英文）
  - 实现_extract_entries_from_table方法解析表格格式
  - 实现格式自动检测逻辑

  - 添加错误处理（文件不存在、格式不支持、文档为空）
  - _需求: 1.1, 1.2, 1.3_



- [ ]* 3.2 编写文档解析单元测试
  - 测试分隔符格式解析
  - 测试表格格式解析
  - 测试空文档处理
  - 测试格式错误处理
  - _需求: 1.1, 1.2, 1.3_

- [ ] 4. 实现学习会话管理
  - _需求: 2.1, 2.4, 3.1, 3.2, 3.3_

- [ ] 4.1 创建LearningSession类
  - 实现初始化，接收词条列表

  - 实现get_current_entry方法返回当前词条
  - 实现submit_answer方法验证用户输入（忽略大小写和首尾空格）
  - 实现move_next方法移动到下一个词条


  - 实现get_statistics方法返回正确数、错误数、准确率
  - 维护current_index、correct_count、incorrect_count状态
  - _需求: 2.1, 2.4, 2.5, 3.1, 3.2, 3.3, 3.4, 6.5_

- [ ]* 4.2 编写学习会话单元测试
  - 测试答案验证逻辑（正确、错误、大小写、空格）
  - 测试会话进度跟踪


  - 测试统计数据计算
  - _需求: 3.1, 3.2, 3.3, 3.4_

- [ ] 5. 实现Controller层
  - _需求: 1.4, 4.1, 4.4, 5.1, 5.2, 5.5_


- [ ] 5.1 创建AppController类
  - 实现初始化，创建Database实例


  - 实现import_document方法，调用DocumentParser并保存词条到数据库
  - 实现start_learning_session方法，创建LearningSession
  - 实现start_review_session方法，获取错误词条并创建LearningSession
  - 实现get_error_entries方法
  - 实现remove_entry方法从数据库删除词条
  - _需求: 1.4, 4.1, 5.1, 5.2, 5.5_



- [ ] 5.2 创建LearningController类
  - 实现初始化，接收LearningSession和Database
  - 实现check_answer方法，调用session.submit_answer并返回结果
  - 实现handle_correct_answer方法，更新统计
  - 实现handle_incorrect_answer方法，调用database.increment_error_count

  - 实现get_progress方法返回当前进度信息
  - _需求: 3.2, 3.3, 4.1, 4.5, 5.3_



- [ ] 6. 实现GUI主窗口
  - _需求: 6.1, 6.2_

- [ ] 6.1 创建MainWindow类
  - 使用Tkinter创建主窗口
  - 添加"导入Word文档"按钮，绑定文件选择对话框
  - 添加"开始学习"按钮，启动学习会话
  - 添加"复习错误词条"按钮，打开复习界面


  - 显示统计信息（总词条数、错误词条数）
  - 实现窗口布局和样式
  - _需求: 6.1, 6.2, 6.3_

- [ ] 6.2 集成AppController到MainWindow
  - 在MainWindow初始化时创建AppController实例
  - 实现导入按钮的事件处理，调用controller.import_document

  - 实现开始学习按钮的事件处理，调用controller.start_learning_session
  - 实现复习按钮的事件处理，调用controller.start_review_session
  - 更新统计信息显示


  - _需求: 1.4, 6.2_

- [ ] 7. 实现学习界面
  - _需求: 2.1, 2.2, 2.3, 2.4, 2.5, 3.2, 3.3, 6.3, 6.4, 6.5_

- [ ] 7.1 创建LearningFrame类
  - 创建Tkinter Frame作为学习界面


  - 添加中文显示Label
  - 添加英文输入Entry控件
  - 添加"提交"和"跳过"按钮
  - 添加进度显示Label
  - 添加反馈显示区域（显示正确/错误提示和正确答案）


  - 实现清晰可读的字体和布局
  - _需求: 2.1, 2.2, 2.3, 2.4, 2.5, 6.3_

- [ ] 7.2 集成LearningController到LearningFrame
  - 在LearningFrame初始化时接收LearningController
  - 实现display_chinese方法显示当前词条的中文
  - 实现提交按钮事件处理，调用controller.check_answer



  - 实现show_feedback方法显示正确/错误反馈
  - 实现update_progress方法更新进度显示
  - 实现键盘快捷键（Enter提交）
  - 会话结束时显示统计信息
  - _需求: 2.4, 3.2, 3.3, 6.4, 6.5_

- [ ] 8. 实现复习界面
  - _需求: 5.1, 5.2, 5.4, 5.5_

- [ ] 8.1 创建ReviewFrame类
  - 创建Tkinter Frame作为复习界面
  - 添加错误词条列表显示（使用Treeview或Listbox）
  - 显示中文、英文、错误次数列
  - 为每个词条添加"删除"按钮
  - 添加"开始复习所有错误词条"按钮
  - 实现按错误次数降序排序显示
  - _需求: 5.1, 5.4, 5.5_

- [ ] 8.2 集成AppController到ReviewFrame
  - 在ReviewFrame初始化时接收AppController
  - 实现display_error_entries方法，调用controller.get_error_entries
  - 实现删除按钮事件处理，调用controller.remove_entry
  - 实现开始复习按钮事件处理，调用controller.start_review_session并打开LearningFrame
  - 实现列表刷新逻辑
  - _需求: 5.2, 5.5_

- [ ] 9. 实现主程序入口和窗口切换
  - 在main.py中创建Tkinter根窗口
  - 初始化MainWindow
  - 实现MainWindow到LearningFrame的切换逻辑
  - 实现MainWindow到ReviewFrame的切换逻辑
  - 实现从LearningFrame和ReviewFrame返回MainWindow的逻辑
  - 启动Tkinter主循环
  - _需求: 6.1_

- [ ] 10. 错误处理和用户反馈优化
  - 在文档导入失败时显示错误对话框（messagebox）
  - 在数据库操作失败时显示错误提示
  - 在用户输入为空时显示提示
  - 添加加载指示器（导入大文档时）
  - 优化错误消息的用户友好性
  - _需求: 1.3_

- [ ]* 11. 集成测试和端到端测试
  - 测试完整流程：导入→学习→错误记录→复习
  - 测试数据持久化（重启应用后数据仍存在）
  - 测试大文档处理性能
  - 测试GUI交互和事件处理
  - _需求: 所有需求_

- [ ]* 12. 创建示例Word文档和使用说明
  - 创建示例.docx文档（包含10-20个中英文词条）
  - 创建README.md说明文档
  - 说明如何安装依赖（pip install -r requirements.txt）
  - 说明如何运行应用（python main.py）
  - 说明Word文档的格式要求
  - _需求: 1.1, 1.2_
