# 中英文学习应用

一个基于Python和Tkinter的桌面应用程序，帮助用户通过导入Word文档来学习中英文翻译。

## 功能特点

- 📄 导入Word文档（.docx格式）
- 📝 显示中文，输入英文翻译进行练习
- ✅ 自动验证答案准确性
- 📊 跟踪错误词条并自动分类
- 🔄 专门复习错误词条
- 📈 显示学习统计和进度

## 安装依赖

确保你已经安装了Python 3.8或更高版本，然后运行：

```bash
pip install -r requirements.txt
```

## 快速开始

1. 安装依赖（见上方）
2. 创建示例文档：
   ```bash
   python create_sample_doc.py
   ```
3. 运行应用：
   ```bash
   python main.py
   ```
4. 在应用中点击"导入Word文档"，选择生成的 `sample_vocabulary.docx` 或 `sample_vocabulary_table.docx`
5. 点击"开始学习"开始练习！

## 运行应用

```bash
python main.py
```

## Word文档格式要求

应用支持两种Word文档格式：

### 格式1：分隔符格式
每行一个词条，中英文用分隔符分开（支持 `-`、`—`、`:`、`：`、`|`、Tab）

```
苹果 - apple
香蕉 - banana
橙子 - orange
葡萄 - grape
西瓜 - watermelon
```

### 格式2：表格格式
使用Word表格，第一列为中文，第二列为英文

| 中文 | 英文 |
|------|------|
| 苹果 | apple |
| 香蕉 | banana |
| 橙子 | orange |

## 使用说明

1. **导入文档**：点击"导入Word文档"按钮，选择包含中英文词条的.docx文件
2. **开始学习**：点击"开始学习"按钮，开始翻译练习
3. **输入翻译**：看到中文后，在输入框中输入对应的英文翻译
4. **提交答案**：点击"提交"按钮或按Enter键提交答案
5. **查看反馈**：系统会显示答案是否正确，如果错误会显示正确答案
6. **复习错误**：点击"复习错误词条"按钮，专门复习之前翻译错误的词条
7. **管理错误词条**：在复习界面可以查看所有错误词条，并可以删除已掌握的词条

## 项目结构

```
.
├── main.py                 # 主入口文件
├── requirements.txt        # 依赖列表
├── models/                 # 数据模型层
│   ├── entry.py           # 词条模型
│   ├── database.py        # 数据库操作
│   └── learning_session.py # 学习会话管理
├── views/                  # 视图层
│   ├── main_window.py     # 主窗口
│   ├── learning_frame.py  # 学习界面
│   └── review_frame.py    # 复习界面
├── controllers/            # 控制器层
│   ├── app_controller.py  # 应用控制器
│   └── learning_controller.py # 学习控制器
└── utils/                  # 工具类
    └── document_parser.py  # 文档解析器
```

## 数据存储

应用使用SQLite数据库（learning_app.db）存储所有词条和学习数据。数据库文件会自动创建在应用运行目录下。

## 注意事项

- 仅支持.docx格式的Word文档
- 答案验证时会忽略大小写和首尾空格
- 错误词条会自动记录错误次数
- 在错误词条复习中答对会减少错误计数

## 技术栈

- Python 3.8+
- Tkinter (GUI框架)
- python-docx (Word文档处理)
- SQLite (数据存储)

## 许可证

MIT License
