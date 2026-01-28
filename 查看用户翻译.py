"""
查看用户输入的翻译记录
"""
from models.database import Database

def view_user_translations():
    """查看所有有用户翻译的词条"""
    db = Database()
    
    # 查询所有有用户翻译的词条
    cursor = db.connection.cursor()
    cursor.execute("""
        SELECT id, chinese, user_translation, error_count, is_learned
        FROM entries 
        WHERE user_translation IS NOT NULL AND user_translation != ''
        ORDER BY id
    """)
    
    rows = cursor.fetchall()
    
    if not rows:
        print("暂无用户翻译记录")
        return
    
    print(f"\n找到 {len(rows)} 条用户翻译记录：\n")
    print("=" * 80)
    
    for row in rows:
        entry_id = row[0]
        chinese = row[1]
        user_translation = row[2]
        error_count = row[3]
        is_learned = row[4]
        
        status = "✓ 已掌握" if error_count == 0 else f"✗ 错误{error_count}次"
        learned = "已学习" if is_learned else "未学习"
        
        print(f"ID: {entry_id}")
        print(f"中文: {chinese}")
        print(f"你的翻译: {user_translation}")
        print(f"状态: {status} | {learned}")
        print("-" * 80)
    
    db.close()

if __name__ == "__main__":
    view_user_translations()
    input("\n按回车键退出...")
