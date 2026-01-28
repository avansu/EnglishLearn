"""
Note数据模型 - 表示一个独立笔记
"""
from datetime import datetime
from typing import Optional


class Note:
    """独立笔记模型"""
    
    def __init__(self, 
                 title: str,
                 content: str,
                 note_id: Optional[int] = None,
                 created_at: Optional[datetime] = None,
                 updated_at: Optional[datetime] = None):
        """
        初始化笔记对象
        
        Args:
            title: 笔记标题
            content: 笔记内容
            note_id: 笔记ID（可选）
            created_at: 创建时间（可选，默认为当前时间）
            updated_at: 最后修改时间（可选，默认为当前时间）
        """
        self.id = note_id
        self.title = title
        self.content = content
        self.created_at = created_at or datetime.now()
        self.updated_at = updated_at or datetime.now()
    
    def __str__(self):
        return f"Note(id={self.id}, title='{self.title}', created_at={self.created_at})"
    
    def __repr__(self):
        return self.__str__()
