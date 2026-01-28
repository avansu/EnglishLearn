"""测试统计功能"""
from models.database import Database

db = Database()
stats = db.get_statistics()

print("=" * 50)
print("数据库统计信息:")
print("=" * 50)
print(f"总词条数: {stats['total']}")
print(f"已学习: {stats['learned']}")
print(f"未学习: {stats['unlearned']}")
print(f"错误词条: {stats['errors']}")
print(f"学习进度: {stats['progress']}%")
print("=" * 50)

# 查看前5个词条的学习状态
import sqlite3
conn = sqlite3.connect('learning_app.db')
cursor = conn.cursor()
cursor.execute("SELECT id, chinese, is_learned FROM entries LIMIT 10")
print("\n前10个词条的学习状态:")
for row in cursor.fetchall():
    status = "✓ 已学习" if row[2] == 1 else "✗ 未学习"
    print(f"ID: {row[0]}, 中文: {row[1][:20]}, 状态: {status}")

conn.close()
db.close()
