"""
LearningController类 - 管理学习会话的逻辑
"""
from typing import Tuple, Dict
from models.learning_session import LearningSession
from models.database import Database


class LearningController:
    """学习控制器"""
    
    def __init__(self, session: LearningSession, database: Database):
        """
        初始化学习控制器
        
        Args:
            session: 学习会话对象
            database: 数据库对象
        """
        self.session = session
        self.database = database
    
    def check_answer(self, user_input: str) -> Tuple[bool, str]:
        """
        检查用户答案
        
        Args:
            user_input: 用户输入的英文翻译
            
        Returns:
            (是否正确, 正确答案)
        """
        current_entry = self.session.get_current_entry()
        if not current_entry:
            return False, ""
        
        is_correct = self.session.submit_answer(user_input)
        correct_answer = current_entry.english
        
        # 标记为已学习
        if current_entry.id:
            self.database.mark_entry_as_learned(current_entry.id)
        
        if is_correct:
            self.handle_correct_answer()
        else:
            self.handle_incorrect_answer()
        
        return is_correct, correct_answer
    
    def handle_correct_answer(self):
        """处理正确答案"""
        current_entry = self.session.get_current_entry()
        if current_entry and current_entry.id and current_entry.error_count > 0:
            # 如果这是一个错误词条的复习，减少错误计数
            self.database.decrement_error_count(current_entry.id)
    
    def handle_incorrect_answer(self):
        """处理错误答案"""
        current_entry = self.session.get_current_entry()
        if current_entry and current_entry.id:
            # 增加错误计数
            self.database.increment_error_count(current_entry.id)
    
    def get_progress(self) -> Dict:
        """
        获取当前进度信息
        
        Returns:
            进度信息字典
        """
        return self.session.get_progress()
    
    def move_to_next(self) -> bool:
        """
        移动到下一个词条
        
        Returns:
            True表示成功移动，False表示已结束
        """
        has_next = self.session.move_next()
        
        # 保存当前进度
        current_entry = self.session.get_current_entry()
        if current_entry and current_entry.id:
            self.database.save_learning_progress(current_entry.id)
        
        return has_next
    
    def is_finished(self) -> bool:
        """检查会话是否结束"""
        return self.session.is_finished()
    
    def get_statistics(self) -> Dict:
        """
        获取学习统计信息
        
        Returns:
            统计信息字典
        """
        return self.session.get_statistics()
