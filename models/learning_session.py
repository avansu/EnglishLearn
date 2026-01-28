"""
LearningSession类 - 管理一次学习会话的状态
"""
from typing import List, Optional, Dict
from models.entry import Entry


class LearningSession:
    """学习会话管理类"""
    
    def __init__(self, entries: List[Entry], start_index: int = 0):
        """
        初始化学习会话
        
        Args:
            entries: 词条列表
            start_index: 开始的索引位置
        """
        if not entries:
            raise ValueError("词条列表不能为空")
        
        self.entries = entries
        self.current_index = max(0, min(start_index, len(entries) - 1))  # 确保索引有效
        self.correct_count = 0
        self.incorrect_count = 0
        self.incorrect_entry_ids = []  # 记录答错的词条ID
    
    def get_current_entry(self) -> Optional[Entry]:
        """
        获取当前词条
        
        Returns:
            当前Entry对象，如果会话结束返回None
        """
        if self.current_index < len(self.entries):
            return self.entries[self.current_index]
        return None
    
    def submit_answer(self, user_input: str) -> bool:
        """
        验证用户输入的答案
        
        Args:
            user_input: 用户输入的英文翻译
            
        Returns:
            True表示正确，False表示错误
        """
        current_entry = self.get_current_entry()
        if not current_entry:
            return False
        
        # 如果没有预设答案（纯中文模式），则不判断对错，只记录
        if not current_entry.english:
            # 纯中文模式：用户自己判断，我们只记录
            return True  # 默认认为正确，不增加错误计数
        
        # 标准化输入：去除首尾空格，转换为小写
        user_answer = user_input.strip().lower()
        correct_answer = current_entry.english.strip().lower()
        
        is_correct = user_answer == correct_answer
        
        if is_correct:
            self.correct_count += 1
        else:
            self.incorrect_count += 1
            if current_entry.id:
                self.incorrect_entry_ids.append(current_entry.id)
        
        return is_correct
    
    def move_next(self) -> bool:
        """
        移动到下一个词条
        
        Returns:
            True表示成功移动，False表示已到达末尾
        """
        if self.current_index < len(self.entries) - 1:
            self.current_index += 1
            return True
        else:
            self.current_index += 1  # 标记为结束状态
            return False
    
    def is_finished(self) -> bool:
        """检查会话是否结束"""
        return self.current_index >= len(self.entries)
    
    def get_statistics(self) -> Dict:
        """
        获取学习统计信息
        
        Returns:
            包含统计数据的字典
        """
        total = self.correct_count + self.incorrect_count
        accuracy = (self.correct_count / total * 100) if total > 0 else 0
        
        return {
            'total': len(self.entries),
            'completed': total,
            'correct': self.correct_count,
            'incorrect': self.incorrect_count,
            'accuracy': round(accuracy, 2),
            'incorrect_entry_ids': self.incorrect_entry_ids
        }
    
    def get_progress(self) -> Dict:
        """
        获取当前进度信息
        
        Returns:
            包含进度数据的字典
        """
        return {
            'current': self.current_index + 1,
            'total': len(self.entries),
            'percentage': round((self.current_index / len(self.entries)) * 100, 1)
        }
