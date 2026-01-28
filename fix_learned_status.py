"""
修复脚本：将所有已经有学习进度的词条标记为已学习
"""
import sqlite3

# 连接数据库
conn = sqlite3.connect('learning_app.db')
cursor = conn.cursor()

# 获取当前学习进度
cursor.execute("SELECT last_entry_id FROM learning_progress ORDER BY last_updated DESC LIMIT 1")
result = cursor.fetchone()

if result:
    last_entry_id = result[0]
    print(f"检测到学习进度，最后学习的词条ID: {last_entry_id}")
    
    # 将所有ID小于等于last_entry_id的词条标记为已学习
    cursor.execute("""
        UPDATE entries 
        SET is_learned = 1 
        WHERE id <= ?
    """, (last_entry_id,))
    
    affected = cursor.rowcount
    conn.commit()
    print(f"已将 {affected} 个词条标记为已学习")
    
    # 显示统计
    cursor.execute("SELECT COUNT(*) FROM entries WHERE is_learned = 1")
    learned_count = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM entries")
    total_count = cursor.fetchone()[0]
    
    print(f"\n当前统计:")
    print(f"总词条数: {total_count}")
    print(f"已学习: {learned_count}")
    print(f"进度: {learned_count/total_count*100:.1f}%")
else:
    print("没有检测到学习进度")

conn.close()
print("\n修复完成！请重新打开应用查看统计信息。")
