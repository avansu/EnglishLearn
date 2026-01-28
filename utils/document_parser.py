"""
DocumentParser类 - 解析Word文档并提取词条
"""
import os
import re
from typing import List
from docx import Document
from models.entry import Entry


class DocumentParser:
    """文档解析器 - 支持Word和TXT格式"""
    
    @staticmethod
    def parse_file(file_path: str) -> List[Entry]:
        """
        解析文件并提取词条（自动识别格式）
        
        Args:
            file_path: 文件路径
            
        Returns:
            Entry对象列表
            
        Raises:
            FileNotFoundError: 文件不存在
            ValueError: 格式不支持或文档为空
        """
        # 检查文件是否存在
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"文件未找到: {file_path}")
        
        # 根据文件扩展名选择解析方法
        if file_path.endswith('.txt'):
            return DocumentParser.parse_txt(file_path)
        elif file_path.endswith('.docx'):
            return DocumentParser.parse_docx(file_path)
        else:
            raise ValueError("仅支持.txt和.docx格式的文件")
    
    @staticmethod
    def parse_txt(file_path: str) -> List[Entry]:
        """
        解析.txt文件并提取词条
        
        Args:
            file_path: TXT文件路径
            
        Returns:
            Entry对象列表
            
        Raises:
            FileNotFoundError: 文件不存在
            ValueError: 格式不支持或文档为空
        """
        # 检查文件是否存在
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"文件未找到: {file_path}")
        
        entries = []
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                for line in f:
                    line = line.strip()
                    
                    # 跳过空行
                    if not line:
                        continue
                    
                    # 尝试用Tab分隔
                    parts = line.split('\t')
                    
                    # 过滤空字符串
                    parts = [p.strip() for p in parts if p.strip()]
                    
                    if len(parts) >= 2:
                        chinese = parts[0]
                        english = parts[1]
                        
                        if chinese and english:
                            entries.append(Entry(chinese=chinese, english=english))
        except Exception as e:
            raise ValueError(f"无法读取TXT文件: {e}")
        
        if not entries:
            raise ValueError("文件中没有找到有效词条")
        
        return entries
    
    @staticmethod
    def parse_docx(file_path: str) -> List[Entry]:
        """
        解析.docx文件并提取词条
        
        Args:
            file_path: Word文档路径
            
        Returns:
            Entry对象列表
            
        Raises:
            FileNotFoundError: 文件不存在
            ValueError: 格式不支持或文档为空
        """
        # 检查文件是否存在
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"文件未找到: {file_path}")
        
        # 检查文件格式
        if not file_path.endswith('.docx'):
            raise ValueError("仅支持.docx格式的Word文档")
        
        try:
            doc = Document(file_path)
        except Exception as e:
            raise ValueError(f"无法读取Word文档: {e}")
        
        # 优先尝试提取纯中文（用于默写练习）
        entries = DocumentParser._extract_chinese_only(doc)
        
        # 如果纯中文提取失败，尝试从段落中提取（分隔符格式）
        if not entries:
            entries = DocumentParser._extract_entries_from_paragraphs(doc)
        
        # 如果仍然没有数据，尝试从表格中提取
        if not entries:
            entries = DocumentParser._extract_entries_from_table(doc)
        
        # 如果仍然没有数据，抛出异常
        if not entries:
            raise ValueError("文档中没有找到有效词条")
        
        return entries
    
    @staticmethod
    def _extract_entries_from_table(doc: Document) -> List[Entry]:
        """从表格中提取词条"""
        entries = []
        
        for table in doc.tables:
            # 跳过表头（假设第一行是表头）
            for i, row in enumerate(table.rows):
                if i == 0:  # 跳过表头
                    continue
                
                cells = row.cells
                if len(cells) >= 2:
                    chinese = cells[0].text.strip()
                    english = cells[1].text.strip()
                    
                    if chinese and english:
                        entries.append(Entry(chinese=chinese, english=english))
        
        return entries
    
    @staticmethod
    def _extract_entries_from_paragraphs(doc: Document) -> List[Entry]:
        """从段落中提取词条（分隔符格式）"""
        entries = []
        
        # 支持的分隔符：-、—、:、：、|、tab
        separator_pattern = r'[\s]*[-—:：|\t]+[\s]*'
        
        for paragraph in doc.paragraphs:
            text = paragraph.text.strip()
            if not text:
                continue
            
            # 尝试用分隔符分割
            parts = re.split(separator_pattern, text, maxsplit=1)
            
            if len(parts) == 2:
                chinese = parts[0].strip()
                english = parts[1].strip()
                
                if chinese and english:
                    entries.append(Entry(chinese=chinese, english=english))
        
        return entries
    
    @staticmethod
    def _extract_chinese_only(doc: Document) -> List[Entry]:
        """从文档中提取纯中文句子（用于默写练习）"""
        entries = []
        
        for paragraph in doc.paragraphs:
            text = paragraph.text.strip()
            
            # 跳过空行
            if not text:
                continue
            
            # 跳过lesson标题行
            if text.lower().startswith('lesson'):
                continue
            
            # 检查是否包含中文
            if any('\u4e00' <= char <= '\u9fff' for char in text):
                # 创建词条，中文作为题目，英文留空（用户需要自己输入）
                entries.append(Entry(chinese=text, english=""))
        
        return entries
