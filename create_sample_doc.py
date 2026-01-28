"""
创建示例Word文档的脚本
运行此脚本会生成一个包含示例中英文词条的.docx文件
"""
from docx import Document

def create_sample_document():
    """创建示例Word文档"""
    doc = Document()
    doc.add_heading('中英文词汇表', 0)
    
    # 示例词条（分隔符格式）
    sample_entries = [
        "苹果 - apple",
        "香蕉 - banana",
        "橙子 - orange",
        "葡萄 - grape",
        "西瓜 - watermelon",
        "草莓 - strawberry",
        "桃子 - peach",
        "梨 - pear",
        "樱桃 - cherry",
        "柠檬 - lemon",
        "猫 - cat",
        "狗 - dog",
        "鸟 - bird",
        "鱼 - fish",
        "兔子 - rabbit",
        "老虎 - tiger",
        "狮子 - lion",
        "大象 - elephant",
        "猴子 - monkey",
        "熊猫 - panda"
    ]
    
    doc.add_heading('格式1：分隔符格式', level=1)
    for entry in sample_entries:
        doc.add_paragraph(entry)
    
    # 保存文档
    filename = 'sample_vocabulary.docx'
    doc.save(filename)
    print(f"示例文档已创建: {filename}")
    print(f"包含 {len(sample_entries)} 个词条")

def create_table_format_document():
    """创建表格格式的示例文档"""
    doc = Document()
    doc.add_heading('中英文词汇表（表格格式）', 0)
    
    # 示例词条
    sample_entries = [
        ("苹果", "apple"),
        ("香蕉", "banana"),
        ("橙子", "orange"),
        ("葡萄", "grape"),
        ("西瓜", "watermelon"),
        ("草莓", "strawberry"),
        ("桃子", "peach"),
        ("梨", "pear"),
        ("樱桃", "cherry"),
        ("柠檬", "lemon"),
    ]
    
    # 创建表格
    table = doc.add_table(rows=1, cols=2)
    table.style = 'Light Grid Accent 1'
    
    # 添加表头
    header_cells = table.rows[0].cells
    header_cells[0].text = '中文'
    header_cells[1].text = '英文'
    
    # 添加数据
    for chinese, english in sample_entries:
        row_cells = table.add_row().cells
        row_cells[0].text = chinese
        row_cells[1].text = english
    
    # 保存文档
    filename = 'sample_vocabulary_table.docx'
    doc.save(filename)
    print(f"表格格式示例文档已创建: {filename}")
    print(f"包含 {len(sample_entries)} 个词条")

if __name__ == "__main__":
    print("正在创建示例Word文档...")
    print()
    
    try:
        create_sample_document()
        print()
        create_table_format_document()
        print()
        print("✓ 所有示例文档创建成功！")
        print("你现在可以在应用中导入这些文档进行测试。")
    except Exception as e:
        print(f"✗ 创建文档时出错: {e}")
        print("请确保已安装 python-docx: pip install python-docx")
