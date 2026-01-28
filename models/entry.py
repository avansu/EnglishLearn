"""
Entry数据模型 - 表示一个中英文词条
"""
from datetime import datetime
from typing import Optional


class Entry:
    """中英文词条模型"""
    
    def __init__(self, chinese: str, english: str, 
                 entry_id: Optional[int] = None,
                 error_count: int = 0,
                 user_translation: Optional[str] = None,
                 dataset_name: Optional[str] = None,
                 last_error_date: Optional[datetime] = None,
                 created_at: Optional[datetime] = None):
        self.id = entry_id
        self.chinese = chinese
        self.english = english
        self.user_translation = user_translation
        self.dataset_name = dataset_name
        self.error_count = error_count
        self.last_error_date = last_error_date
        self.created_at = created_at or datetime.now()
    
    def __str__(self):
        return f"Entry(id={self.id}, chinese='{self.chinese}', english='{self.english}', dataset='{self.dataset_name}', error_count={self.error_count})"
    
    def __repr__(self):
        return self.__str__()
