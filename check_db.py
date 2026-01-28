from models.database import Database

db = Database()
entries = db.get_all_entries()

print(f'总词条数: {len(entries)}')
print(f'\n前5条数据:')
for e in entries[:5]:
    chinese_preview = e.chinese[:40] if len(e.chinese) > 40 else e.chinese
    english_text = e.english if e.english else "(空)"
    print(f'ID:{e.id}, 中文:{chinese_preview}, 英文:{english_text}')
