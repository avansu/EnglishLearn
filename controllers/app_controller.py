"""
AppController类 - 主控制器，协调整个应用的流程
"""
from typing import List, Optional
from models.database import Database
from models.entry import Entry
from models.learning_session import LearningSession
from utils.document_parser import DocumentParser


class AppController:
    """应用主控制器"""
    
    def __init__(self, db_path: str = "learning_app.db"):
        """
        初始化控制器
        
        Args:
            db_path: 数据库文件路径
        """
        self.database = Database(db_path)
    
    def import_document(self, file_path: str, dataset_name: str = None) -> int:
        """
        导入文档（支持Word和TXT格式）
        
        Args:
            file_path: 文档路径（.docx或.txt）
            dataset_name: 数据集名称，用于隔离不同批次的数据
            
        Returns:
            导入的词条数量
            
        Raises:
            FileNotFoundError: 文件不存在
            ValueError: 格式不支持或文档为空
        """
        # 解析文档（自动识别格式）
        entries = DocumentParser.parse_file(file_path)
        
        # 如果没有指定数据集名称，使用文件名
        if not dataset_name:
            import os
            dataset_name = os.path.splitext(os.path.basename(file_path))[0]
        
        # 保存到数据库
        count = 0
        for entry in entries:
            entry.dataset_name = dataset_name
            entry.id = self.database.save_entry(entry)
            count += 1
        
        return count
    
    def start_learning_session(self, entries: List[Entry] = None, resume: bool = True, dataset_name: str = None) -> LearningSession:
        """
        开始学习会话
        
        Args:
            entries: 词条列表，如果为None则使用所有词条
            resume: 是否从上次位置继续
            dataset_name: 数据集名称，用于过滤特定数据集
            
        Returns:
            LearningSession对象
        """
        if entries is None:
            entries = self.database.get_all_entries(dataset_name)
        
        if not entries:
            raise ValueError("没有可用的词条，请先导入文档")
        
        # 如果需要继续学习，获取上次的进度
        start_index = 0
        if resume:
            last_entry_id = self.database.get_learning_progress()
            if last_entry_id:
                # 找到上次学习的词条在列表中的位置
                for i, entry in enumerate(entries):
                    if entry.id == last_entry_id:
                        start_index = i
                        break
        
        return LearningSession(entries, start_index)
    
    def start_review_session(self) -> LearningSession:
        """
        开始错误词条复习会话
        
        Returns:
            LearningSession对象
        """
        error_entries = self.database.get_error_entries()
        
        if not error_entries:
            raise ValueError("没有错误词条需要复习")
        
        return LearningSession(error_entries)
    
    def restart_learning(self, dataset_name: str = None) -> LearningSession:
        """
        重新开始学习（从头开始，清除所有学习数据）
        
        Args:
            dataset_name: 数据集名称，用于过滤特定数据集
        
        Returns:
            LearningSession对象
        """
        self.database.reset_all_learning_data()
        return self.start_learning_session(resume=False, dataset_name=dataset_name)
    
    def get_error_entries(self) -> List[Entry]:
        """
        获取所有错误词条
        
        Returns:
            错误词条列表
        """
        return self.database.get_error_entries()
    
    def get_all_entries(self) -> List[Entry]:
        """
        获取所有词条
        
        Returns:
            所有词条列表
        """
        return self.database.get_all_entries()
    
    def remove_entry(self, entry_id: int):
        """
        删除词条
        
        Args:
            entry_id: 词条ID
        """
        self.database.delete_entry(entry_id)
    
    def get_statistics(self, dataset_name: Optional[str] = None) -> dict:
        """
        获取应用统计信息，支持按数据集过滤
        
        Args:
            dataset_name: 数据集名称，None表示全部数据集
            
        Returns:
            统计信息字典
        """
        return self.database.get_statistics(dataset_name)
    
    def close(self):
        """关闭数据库连接"""
        self.database.close()
