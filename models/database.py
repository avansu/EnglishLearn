"""
Database类 - 处理所有数据库操作
"""
import sqlite3
from datetime import datetime
from typing import List, Optional
from models.entry import Entry
from models.note import Note


class Database:
    """SQLite数据库管理类"""
    
    def __init__(self, db_path: str = "learning_app.db"):
        self.db_path = db_path
        self.connection = None
        self._connect()
        self.create_tables()
    
    def _connect(self):
        """建立数据库连接"""
        try:
            self.connection = sqlite3.connect(self.db_path)
            self.connection.row_factory = sqlite3.Row
        except sqlite3.Error as e:
            print(f"数据库连接失败: {e}")
            raise
    
    def create_tables(self):
        """创建数据库表和索引"""
        cursor = self.connection.cursor()
        
        # 创建entries表
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS entries (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                chinese TEXT NOT NULL,
                english TEXT NOT NULL,
                user_translation TEXT,
                dataset_name TEXT,
                error_count INTEGER DEFAULT 0,
                is_learned INTEGER DEFAULT 0,
                last_error_date DATETIME,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # 检查并添加is_learned列（如果不存在）
        try:
            cursor.execute("SELECT is_learned FROM entries LIMIT 1")
        except sqlite3.OperationalError:
            # 列不存在，添加它
            cursor.execute("ALTER TABLE entries ADD COLUMN is_learned INTEGER DEFAULT 0")
        
        # 检查并添加user_translation列（如果不存在）
        try:
            cursor.execute("SELECT user_translation FROM entries LIMIT 1")
        except sqlite3.OperationalError:
            # 列不存在，添加它
            cursor.execute("ALTER TABLE entries ADD COLUMN user_translation TEXT")
        
        # 检查并添加dataset_name列（如果不存在）
        try:
            cursor.execute("SELECT dataset_name FROM entries LIMIT 1")
        except sqlite3.OperationalError:
            # 列不存在，添加它
            cursor.execute("ALTER TABLE entries ADD COLUMN dataset_name TEXT")
        
        # 创建索引
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_error_count 
            ON entries(error_count DESC)
        """)
        
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_dataset_name 
            ON entries(dataset_name)
        """)
        
        # 创建学习进度表
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS learning_progress (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                last_entry_id INTEGER,
                last_updated DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # 删除旧的笔记表（如果存在）并创建新的独立笔记表
        try:
            # 检查notes表是否存在且结构是否正确
            cursor.execute("SELECT updated_at FROM notes LIMIT 1")
        except sqlite3.OperationalError:
            # 表不存在或结构不正确，删除旧表
            cursor.execute("DROP TABLE IF EXISTS notes")
        
        # 创建独立笔记表
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS notes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                content TEXT NOT NULL,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # 创建笔记表索引
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_notes_updated_at 
            ON notes(updated_at DESC)
        """)
        
        self.connection.commit()
    
    def save_entry(self, entry: Entry) -> int:
        """保存新词条到数据库"""
        cursor = self.connection.cursor()
        cursor.execute("""
            INSERT INTO entries (chinese, english, dataset_name, error_count, last_error_date, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (entry.chinese, entry.english, entry.dataset_name, entry.error_count, 
              entry.last_error_date, entry.created_at))
        self.connection.commit()
        return cursor.lastrowid
    
    def get_all_entries(self, dataset_name: Optional[str] = None) -> List[Entry]:
        """获取所有词条，可选按数据集过滤"""
        cursor = self.connection.cursor()
        if dataset_name:
            cursor.execute("SELECT * FROM entries WHERE dataset_name = ?", (dataset_name,))
        else:
            cursor.execute("SELECT * FROM entries")
        rows = cursor.fetchall()
        return [self._row_to_entry(row) for row in rows]
    
    def get_datasets(self) -> List[str]:
        """获取所有数据集名称"""
        cursor = self.connection.cursor()
        cursor.execute("SELECT DISTINCT dataset_name FROM entries WHERE dataset_name IS NOT NULL ORDER BY dataset_name")
        rows = cursor.fetchall()
        return [row[0] for row in rows]
    
    def get_error_entries(self) -> List[Entry]:
        """获取错误词条，按error_count降序排序"""
        cursor = self.connection.cursor()
        cursor.execute("""
            SELECT * FROM entries 
            WHERE error_count > 0 
            ORDER BY error_count DESC
        """)
        rows = cursor.fetchall()
        return [self._row_to_entry(row) for row in rows]
    
    def update_entry(self, entry: Entry):
        """更新词条"""
        cursor = self.connection.cursor()
        cursor.execute("""
            UPDATE entries 
            SET chinese = ?, english = ?, error_count = ?, last_error_date = ?
            WHERE id = ?
        """, (entry.chinese, entry.english, entry.error_count, 
              entry.last_error_date, entry.id))
        self.connection.commit()
    
    def delete_entry(self, entry_id: int):
        """删除词条"""
        cursor = self.connection.cursor()
        cursor.execute("DELETE FROM entries WHERE id = ?", (entry_id,))
        self.connection.commit()
    
    def increment_error_count(self, entry_id: int):
        """增加错误计数"""
        cursor = self.connection.cursor()
        cursor.execute("""
            UPDATE entries 
            SET error_count = error_count + 1,
                last_error_date = ?
            WHERE id = ?
        """, (datetime.now(), entry_id))
        self.connection.commit()
    
    def decrement_error_count(self, entry_id: int):
        """减少错误计数"""
        cursor = self.connection.cursor()
        cursor.execute("""
            UPDATE entries 
            SET error_count = MAX(0, error_count - 1)
            WHERE id = ?
        """, (entry_id,))
        self.connection.commit()
    
    def save_learning_progress(self, entry_id: int):
        """保存学习进度"""
        cursor = self.connection.cursor()
        # 先删除旧的进度记录
        cursor.execute("DELETE FROM learning_progress")
        # 插入新的进度
        cursor.execute("""
            INSERT INTO learning_progress (last_entry_id, last_updated)
            VALUES (?, CURRENT_TIMESTAMP)
        """, (entry_id,))
        self.connection.commit()
    
    def get_learning_progress(self) -> Optional[int]:
        """获取上次学习的词条ID"""
        cursor = self.connection.cursor()
        cursor.execute("SELECT last_entry_id FROM learning_progress ORDER BY last_updated DESC LIMIT 1")
        row = cursor.fetchone()
        return row[0] if row else None
    
    def clear_learning_progress(self):
        """清除学习进度"""
        cursor = self.connection.cursor()
        cursor.execute("DELETE FROM learning_progress")
        self.connection.commit()
    
    def reset_all_learning_data(self):
        """重置所有学习数据（错误计数、已学习标记、学习进度）"""
        cursor = self.connection.cursor()
        # 清除学习进度
        cursor.execute("DELETE FROM learning_progress")
        # 重置所有词条的学习状态
        cursor.execute("""
            UPDATE entries 
            SET error_count = 0,
                is_learned = 0,
                last_error_date = NULL
        """)
        self.connection.commit()
        print("已重置所有学习数据")  # 调试信息
    
    def mark_entry_as_learned(self, entry_id: int):
        """标记词条为已学习"""
        cursor = self.connection.cursor()
        cursor.execute("""
            UPDATE entries 
            SET is_learned = 1
            WHERE id = ?
        """, (entry_id,))
        self.connection.commit()
        print(f"标记词条 {entry_id} 为已学习")  # 调试信息
    
    def save_user_translation(self, entry_id: int, user_translation: str):
        """保存用户输入的翻译"""
        cursor = self.connection.cursor()
        cursor.execute("""
            UPDATE entries 
            SET user_translation = ?
            WHERE id = ?
        """, (user_translation, entry_id))
        self.connection.commit()
        print(f"保存词条 {entry_id} 的用户翻译: {user_translation}")  # 调试信息
    
    def get_learned_count(self) -> int:
        """获取已学习的词条数量"""
        cursor = self.connection.cursor()
        cursor.execute("SELECT COUNT(*) FROM entries WHERE is_learned = 1")
        return cursor.fetchone()[0]
    
    def get_statistics(self, dataset_name: Optional[str] = None) -> dict:
        """
        获取详细统计信息，支持按数据集过滤
        
        Args:
            dataset_name: 数据集名称，None表示全部数据集
            
        Returns:
            统计信息字典
        """
        cursor = self.connection.cursor()
        
        # 构建WHERE子句
        if dataset_name:
            where_clause = "WHERE dataset_name = ?"
            params = (dataset_name,)
        else:
            where_clause = ""
            params = ()
        
        # 总词条数
        cursor.execute(f"SELECT COUNT(*) FROM entries {where_clause}", params)
        total = cursor.fetchone()[0]
        
        # 已学习词条数
        if dataset_name:
            cursor.execute(f"SELECT COUNT(*) FROM entries {where_clause} AND is_learned = 1", params)
        else:
            cursor.execute("SELECT COUNT(*) FROM entries WHERE is_learned = 1")
        learned = cursor.fetchone()[0]
        
        # 错误词条数
        if dataset_name:
            cursor.execute(f"SELECT COUNT(*) FROM entries {where_clause} AND error_count > 0", params)
        else:
            cursor.execute("SELECT COUNT(*) FROM entries WHERE error_count > 0")
        errors = cursor.fetchone()[0]
        
        # 未学习词条数
        unlearned = total - learned
        
        # 学习进度百分比
        progress = (learned / total * 100) if total > 0 else 0
        
        return {
            'total': total,
            'learned': learned,
            'unlearned': unlearned,
            'errors': errors,
            'progress': round(progress, 1)
        }
    
    def _row_to_entry(self, row) -> Entry:
        """将数据库行转换为Entry对象"""
        last_error_date = None
        if row['last_error_date']:
            last_error_date = datetime.fromisoformat(row['last_error_date'])
        
        created_at = None
        if row['created_at']:
            created_at = datetime.fromisoformat(row['created_at'])
        
        # 获取user_translation字段（如果存在）
        user_translation = None
        try:
            user_translation = row['user_translation']
        except (KeyError, IndexError):
            pass
        
        # 获取dataset_name字段（如果存在）
        dataset_name = None
        try:
            dataset_name = row['dataset_name']
        except (KeyError, IndexError):
            pass
        
        return Entry(
            chinese=row['chinese'],
            english=row['english'],
            entry_id=row['id'],
            error_count=row['error_count'],
            user_translation=user_translation,
            dataset_name=dataset_name,
            last_error_date=last_error_date,
            created_at=created_at
        )
    
    # 独立笔记相关方法
    
    def save_note(self, note: Note) -> int:
        """
        保存新笔记到数据库
        
        Args:
            note: Note对象
            
        Returns:
            保存的笔记ID
        """
        cursor = self.connection.cursor()
        cursor.execute("""
            INSERT INTO notes (title, content, created_at, updated_at)
            VALUES (?, ?, ?, ?)
        """, (note.title, note.content, note.created_at, note.updated_at))
        self.connection.commit()
        return cursor.lastrowid
    
    def get_all_notes(self) -> List[Note]:
        """
        获取所有笔记，按更新时间倒序排列
        
        Returns:
            笔记列表
        """
        cursor = self.connection.cursor()
        cursor.execute("""
            SELECT * FROM notes 
            ORDER BY updated_at DESC
        """)
        rows = cursor.fetchall()
        return [self._row_to_note(row) for row in rows]
    
    def get_note_by_id(self, note_id: int) -> Optional[Note]:
        """
        根据ID获取笔记
        
        Args:
            note_id: 笔记ID
            
        Returns:
            Note对象，如果不存在返回None
        """
        cursor = self.connection.cursor()
        cursor.execute("SELECT * FROM notes WHERE id = ?", (note_id,))
        row = cursor.fetchone()
        return self._row_to_note(row) if row else None
    
    def update_note(self, note: Note):
        """
        更新笔记
        
        Args:
            note: Note对象
        """
        cursor = self.connection.cursor()
        cursor.execute("""
            UPDATE notes 
            SET title = ?, content = ?, updated_at = ?
            WHERE id = ?
        """, (note.title, note.content, note.updated_at, note.id))
        self.connection.commit()
    
    def delete_note(self, note_id: int):
        """
        删除笔记
        
        Args:
            note_id: 笔记ID
        """
        cursor = self.connection.cursor()
        cursor.execute("DELETE FROM notes WHERE id = ?", (note_id,))
        self.connection.commit()
    
    def _row_to_note(self, row) -> Note:
        """
        将数据库行转换为Note对象
        
        Args:
            row: 数据库行
            
        Returns:
            Note对象
        """
        created_at = None
        if row['created_at']:
            created_at = datetime.fromisoformat(row['created_at'])
        
        updated_at = None
        if row['updated_at']:
            updated_at = datetime.fromisoformat(row['updated_at'])
        
        return Note(
            title=row['title'],
            content=row['content'],
            note_id=row['id'],
            created_at=created_at,
            updated_at=updated_at
        )
    
    def close(self):
        """关闭数据库连接"""
        if self.connection:
            self.connection.close()
