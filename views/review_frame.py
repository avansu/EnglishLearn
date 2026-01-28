"""
ReviewFrame类 - 错误词条复习界面
"""
import sqlite3
import tkinter as tk
from tkinter import messagebox
import ttkbootstrap as ttk
from ttkbootstrap.constants import *
from controllers.app_controller import AppController
from models.note import Note


class ReviewFrame:
    """复习界面类"""
    
    def __init__(self, window: tk.Toplevel, controller: AppController, on_complete_callback):
        """
        初始化复习界面
        
        Args:
            window: Toplevel窗口
            controller: 应用控制器
            on_complete_callback: 完成时的回调函数
        """
        self.window = window
        self.controller = controller
        self.on_complete_callback = on_complete_callback
        
        self.window.title("错误词条复习")
        self.window.geometry("800x600")
        self.window.protocol("WM_DELETE_WINDOW", self._on_close)
        
        # 窗口居中
        self._center_window(800, 600)
        
        # 应用暗色主题样式
        style = ttk.Style("darkly")
        
        # 创建UI组件
        self._create_widgets()
        
        # 加载错误词条
        self._load_error_entries()
    
    def _center_window(self, width, height):
        """将窗口居中显示"""
        screen_width = self.window.winfo_screenwidth()
        screen_height = self.window.winfo_screenheight()
        x = (screen_width - width) // 2
        y = (screen_height - height) // 2
        self.window.geometry(f"{width}x{height}+{x}+{y}")
    
    def _create_widgets(self):
        """创建UI组件"""
        # 主容器
        main_container = ttk.Frame(self.window, padding=30)
        main_container.pack(fill=BOTH, expand=YES)
        
        # 标题
        title_label = ttk.Label(
            main_container,
            text="🔄  错误词条复习",
            font=("Microsoft YaHei UI", 20, "bold"),
            bootstyle="warning"
        )
        title_label.pack(pady=(0, 20))
        
        # 表格容器
        table_frame = ttk.Labelframe(
            main_container,
            text="📋  错误词条列表（按错误次数排序）",
            padding=15,
            bootstyle="warning"
        )
        table_frame.pack(fill=BOTH, expand=YES, pady=10)
        
        # 滚动条
        scrollbar = ttk.Scrollbar(table_frame, bootstyle="warning-round")
        scrollbar.pack(side=RIGHT, fill=Y)
        
        # Treeview表格
        self.tree = ttk.Treeview(
            table_frame,
            columns=("chinese", "english", "error_count"),
            show="headings",
            yscrollcommand=scrollbar.set,
            bootstyle="warning"
        )
        
        self.tree.heading("chinese", text="中文")
        self.tree.heading("english", text="英文")
        self.tree.heading("error_count", text="错误次数")
        
        self.tree.column("chinese", width=250)
        self.tree.column("english", width=250)
        self.tree.column("error_count", width=100, anchor=CENTER)
        
        self.tree.pack(side=LEFT, fill=BOTH, expand=YES)
        scrollbar.config(command=self.tree.yview)
        
        # 按钮区域
        button_frame = ttk.Frame(main_container)
        button_frame.pack(pady=20)
        
        self.review_button = ttk.Button(
            button_frame,
            text="🎯  开始复习所有错误词条",
            command=self._on_start_review,
            bootstyle="success",
            width=25
        )
        self.review_button.pack(side=LEFT, padx=8, ipady=8)
        
        self.view_note_button = ttk.Button(
            button_frame,
            text="📝  查看笔记",
            command=self._on_view_note,
            bootstyle="warning",
            width=15
        )
        self.view_note_button.pack(side=LEFT, padx=8, ipady=8)
        
        self.delete_button = ttk.Button(
            button_frame,
            text="🗑️  删除选中词条",
            command=self._on_delete_entry,
            bootstyle="danger",
            width=20
        )
        self.delete_button.pack(side=LEFT, padx=8, ipady=8)
        
        self.close_button = ttk.Button(
            button_frame,
            text="←  返回主页",
            command=self._on_close,
            bootstyle="secondary",
            width=15
        )
        self.close_button.pack(side=LEFT, padx=8, ipady=8)
    
    def _load_error_entries(self):
        """加载错误词条列表"""
        # 清空现有数据
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        # 获取错误词条
        error_entries = self.controller.get_error_entries()
        
        if not error_entries:
            messagebox.showinfo("提示", "没有错误词条")
            return
        
        # 填充表格
        for entry in error_entries:
            self.tree.insert(
                "",
                tk.END,
                values=(entry.chinese, entry.english, entry.error_count),
                tags=(entry.id,)
            )
    
    def _on_start_review(self):
        """开始复习按钮事件处理"""
        try:
            session = self.controller.start_review_session()
            self._open_learning_frame(session)
        except ValueError as e:
            messagebox.showinfo("提示", str(e))
    
    def _on_delete_entry(self):
        """删除词条按钮事件处理"""
        selected_item = self.tree.selection()
        
        if not selected_item:
            messagebox.showwarning("提示", "请先选择要删除的词条")
            return
        
        # 确认删除
        result = messagebox.askyesno("确认", "确定要删除选中的词条吗？")
        if result:
            # 获取词条ID
            item = selected_item[0]
            entry_id = int(self.tree.item(item)['tags'][0])
            
            # 删除词条
            self.controller.remove_entry(entry_id)
            
            # 刷新列表
            self._load_error_entries()
            messagebox.showinfo("成功", "词条已删除")
    
    def _open_learning_frame(self, session):
        """打开学习界面"""
        from views.learning_frame import LearningFrame
        from controllers.learning_controller import LearningController
        
        # 隐藏复习窗口
        self.window.withdraw()
        
        # 创建学习窗口
        learning_window = tk.Toplevel(self.window)
        learning_controller = LearningController(session, self.controller.database)
        LearningFrame(learning_window, learning_controller, self._on_learning_complete)
    
    def _on_learning_complete(self):
        """学习完成回调"""
        self.window.deiconify()
        self._load_error_entries()
    
    def _on_view_note(self):
        """查看笔记按钮事件处理"""
        selected_item = self.tree.selection()
        
        if not selected_item:
            messagebox.showwarning("提示", "请先选择要查看笔记的词条")
            return
        
        # 获取词条ID和信息
        item = selected_item[0]
        entry_id = int(self.tree.item(item)['tags'][0])
        values = self.tree.item(item)['values']
        chinese = values[0]
        english = values[1]
        
        # 获取笔记列表
        notes = self.controller.database.get_notes_by_entry(entry_id)
        
        # 创建笔记查看窗口
        note_window = tk.Toplevel(self.window)
        note_window.title(f"笔记 - {chinese}")
        note_window.geometry("500x400")
        
        # 主容器
        container = ttk.Frame(note_window, padding=20)
        container.pack(fill=BOTH, expand=YES)
        
        # 词条信息
        info_label = ttk.Label(
            container,
            text=f"词条: {chinese} - {english}",
            font=("Microsoft YaHei UI", 12, "bold"),
            bootstyle="info"
        )
        info_label.pack(pady=(0, 15))
        
        # 笔记显示区
        note_frame = ttk.Labelframe(
            container,
            text="📝  笔记列表",
            padding=10,
            bootstyle="warning"
        )
        note_frame.pack(fill=BOTH, expand=YES)
        
        note_text = tk.Text(
            note_frame,
            font=("Microsoft YaHei UI", 10),
            wrap=tk.WORD,
            bg="#2b3e50",
            fg="#adb5bd"
        )
        note_text.pack(side=LEFT, fill=BOTH, expand=YES)
        
        scrollbar = ttk.Scrollbar(
            note_frame,
            orient=tk.VERTICAL,
            command=note_text.yview
        )
        scrollbar.pack(side=RIGHT, fill=Y)
        note_text.config(yscrollcommand=scrollbar.set)
        
        # 显示笔记
        if notes:
            for i, note in enumerate(notes):
                time_str = note.created_at.strftime("%Y-%m-%d %H:%M")
                note_text.insert(tk.END, f"{time_str}\n", "time")
                note_text.insert(tk.END, f"{note.content}\n\n", "content")
                
                if i < len(notes) - 1:
                    note_text.insert(tk.END, "─" * 60 + "\n\n", "separator")
            
            note_text.tag_config("time", foreground="#6c757d", font=("Microsoft YaHei UI", 9))
            note_text.tag_config("content", foreground="#adb5bd", font=("Microsoft YaHei UI", 10))
            note_text.tag_config("separator", foreground="#495057")
        else:
            note_text.insert(tk.END, "该词条暂无笔记", "placeholder")
            note_text.tag_config("placeholder", foreground="#6c757d", font=("Microsoft YaHei UI", 10, "italic"))
        
        note_text.config(state=tk.DISABLED)
        
        # 关闭按钮
        close_btn = ttk.Button(
            container,
            text="关闭",
            command=note_window.destroy,
            bootstyle="secondary",
            width=10
        )
        close_btn.pack(pady=(15, 0))
    
    def _on_close(self):
        """关闭窗口"""
        self.window.destroy()
        if self.on_complete_callback:
            self.on_complete_callback()
