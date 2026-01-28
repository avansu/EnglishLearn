"""
LearningFrame类 - 学习界面框架
"""
import tkinter as tk
from tkinter import messagebox
import ttkbootstrap as ttk
from ttkbootstrap.constants import *
from controllers.learning_controller import LearningController


class LearningFrame:
    """学习界面类"""
    
    def __init__(self, window: tk.Toplevel, controller: LearningController, on_complete_callback):
        """
        初始化学习界面
        
        Args:
            window: Toplevel窗口
            controller: 学习控制器
            on_complete_callback: 完成时的回调函数
        """
        self.window = window
        self.controller = controller
        self.on_complete_callback = on_complete_callback
        
        self.window.title("学习模式")
        self.window.geometry("500x520")
        self.window.protocol("WM_DELETE_WINDOW", self._on_close)
        
        # 窗口居中
        self._center_window(500, 520)
        
        # 置顶状态
        self.is_topmost = False
        
        # 应用暗色主题样式
        style = ttk.Style("darkly")
        
        # 创建UI组件
        self._create_widgets()
        
        # 显示第一个词条
        self._display_current_entry()
    
    def _center_window(self, width, height):
        """将窗口居中显示"""
        screen_width = self.window.winfo_screenwidth()
        screen_height = self.window.winfo_screenheight()
        x = (screen_width - width) // 2
        y = (screen_height - height) // 2
        self.window.geometry(f"{width}x{height}+{x}+{y}")
    
    def _create_widgets(self):
        """创建UI组件"""
        # 主容器 - 使用8像素网格系统
        main_container = ttk.Frame(self.window, padding=20)
        main_container.pack(fill=BOTH, expand=YES)
        
        # 顶部进度区域 - 现代设计
        progress_frame = ttk.Frame(main_container)
        progress_frame.pack(fill=X, pady=(0, 16))
        
        # 置顶按钮 - 左侧
        self.topmost_button = ttk.Button(
            progress_frame,
            text="置顶",
            command=self._toggle_topmost,
            bootstyle="secondary-outline",
            width=6
        )
        self.topmost_button.pack(side=LEFT, padx=(0, 10))
        
        self.progress_label = ttk.Label(
            progress_frame,
            text="",
            font=("Microsoft YaHei UI", 10, "bold"),
            bootstyle="info"
        )
        self.progress_label.pack(side=LEFT)
        
        # 中文显示卡片 - 优化尺寸
        chinese_card = ttk.Labelframe(
            main_container,
            text="📖  中文句子",
            padding=24,
            bootstyle="info"
        )
        chinese_card.pack(fill=BOTH, expand=YES, pady=(0, 16))
        
        self.chinese_label = ttk.Label(
            chinese_card,
            text="",
            font=("Microsoft YaHei UI", 14, "bold"),
            wraplength=440,
            justify=CENTER,
            bootstyle="light"
        )
        self.chinese_label.pack(expand=YES, ipady=30)
        
        # 输入区域 - 优化尺寸
        input_card = ttk.Labelframe(
            main_container,
            text="✍️  请输入英文翻译",
            padding=16,
            bootstyle="success"
        )
        input_card.pack(fill=X, pady=(0, 16))
        
        self.input_entry = ttk.Entry(
            input_card,
            font=("Consolas", 11),
            bootstyle="success"
        )
        self.input_entry.pack(fill=X, ipady=10)
        self.input_entry.bind("<Return>", lambda e: self._on_submit())
        self.input_entry.bind("<Control-Return>", lambda e: self._on_quick_know())
        self.input_entry.focus()
        
        # 按钮区域 - 居中对齐
        button_frame = ttk.Frame(main_container)
        button_frame.pack(pady=(0, 16), anchor=CENTER)
        
        self.submit_button = ttk.Button(
            button_frame,
            text="✓  会了",
            command=self._on_know,
            bootstyle="success",
            width=10
        )
        self.submit_button.pack(side=LEFT, padx=6, ipady=8)
        
        self.mark_error_button = ttk.Button(
            button_frame,
            text="✗  不会",
            command=self._on_dont_know,
            bootstyle="danger",
            width=10
        )
        self.mark_error_button.pack(side=LEFT, padx=6, ipady=8)
        
        self.skip_button = ttk.Button(
            button_frame,
            text="→  跳过",
            command=self._on_skip,
            bootstyle="secondary-outline",
            width=10
        )
        self.skip_button.pack(side=LEFT, padx=6, ipady=8)
        
        # 反馈标签 - 优化显示
        self.feedback_label = ttk.Label(
            main_container,
            text="",
            font=("Microsoft YaHei UI", 10, "bold"),
            wraplength=460,
            justify=CENTER
        )
        self.feedback_label.pack(pady=(0, 0), fill=X, expand=NO, ipady=20)
    
    def _display_current_entry(self):
        """显示当前词条"""
        current_entry = self.controller.session.get_current_entry()
        
        if current_entry:
            # 更新进度
            progress = self.controller.get_progress()
            self.progress_label.config(
                text=f"进度: {progress['current']}/{progress['total']}"
            )
            
            # 显示中文
            self.chinese_label.config(text=current_entry.chinese)
            
            # 清空输入和反馈
            self.input_entry.delete(0, tk.END)
            self.feedback_label.config(text="")
            self.input_entry.focus()
        else:
            self._show_statistics()
    
    def _on_know(self):
        """会了按钮事件处理"""
        current_entry = self.controller.session.get_current_entry()
        
        if current_entry:
            # 获取用户输入的翻译
            user_input = self.input_entry.get().strip()
            
            # 保存用户翻译到数据库
            if current_entry.id and user_input:
                self.controller.database.save_user_translation(current_entry.id, user_input)
            
            # 标记为已学习
            if current_entry.id:
                self.controller.database.mark_entry_as_learned(current_entry.id)
                # 如果之前有错误记录，减少错误计数
                if current_entry.error_count > 0:
                    self.controller.handle_correct_answer()
            
            self.feedback_label.config(
                text="✓ 太棒了！继续加油！",
                bootstyle="success"
            )
            self.window.after(500, self._move_to_next)
    
    def _on_dont_know(self):
        """不会按钮事件处理"""
        current_entry = self.controller.session.get_current_entry()
        
        if current_entry:
            # 获取用户输入的翻译（即使不会也保存尝试）
            user_input = self.input_entry.get().strip()
            
            # 保存用户翻译到数据库
            if current_entry.id and user_input:
                self.controller.database.save_user_translation(current_entry.id, user_input)
            
            # 标记为已学习并增加错误计数
            if current_entry.id:
                self.controller.database.mark_entry_as_learned(current_entry.id)
                self.controller.handle_incorrect_answer()
            
            # 显示反馈
            if user_input:
                self.feedback_label.config(
                    text=f"✗ 已标记为不会（你的答案: {user_input}）",
                    bootstyle="danger"
                )
            else:
                self.feedback_label.config(
                    text="✗ 已标记为不会，稍后复习",
                    bootstyle="danger"
                )
            
            self.window.after(800, self._move_to_next)
    
    def _on_submit(self):
        """提交按钮事件处理（保留用于回车键绑定）"""
        current_entry = self.controller.session.get_current_entry()
        
        if not current_entry:
            return
        
        user_input = self.input_entry.get().strip()
        
        if not user_input:
            messagebox.showwarning("提示", "请输入翻译或点击相应按钮")
            return
        
        # 显示用户输入和正确答案
        correct_answer = current_entry.english if current_entry.english else "（无标准答案）"
        
        self.feedback_label.config(
            text=f"你的答案: {user_input}\n正确答案: {correct_answer}\n\n请点击「会了」或「不会」按钮",
            bootstyle="info"
        )
    
    def _on_quick_know(self):
        """Ctrl+Enter快捷键事件处理 - 直接标记为会了并跳到下一个"""
        self._on_know()
        return "break"  # 阻止默认行为
    
    def _on_skip(self):
        """跳过按钮事件处理 - 跳过算作会了"""
        current_entry = self.controller.session.get_current_entry()
        
        if current_entry:
            # 标记为已学习（不增加错误计数）
            if current_entry.id:
                self.controller.database.mark_entry_as_learned(current_entry.id)
                # 如果之前有错误记录，减少错误计数
                if current_entry.error_count > 0:
                    self.controller.handle_correct_answer()
            
            # 显示正确答案
            correct_answer = current_entry.english if current_entry.english else "（无标准答案）"
            self.feedback_label.config(
                text=f"→ 已跳过\n正确答案: {correct_answer}",
                bootstyle="info"
            )
            self.window.after(1500, self._move_to_next)
    
    def _move_to_next(self):
        """移动到下一个词条"""
        has_next = self.controller.move_to_next()
        
        if has_next or not self.controller.is_finished():
            self._display_current_entry()
        else:
            self._show_statistics()
    
    def _show_statistics(self):
        """显示学习统计"""
        stats = self.controller.get_statistics()
        
        message = f"""学习完成！

总词条数: {stats['total']}
已完成: {stats['completed']}
正确: {stats['correct']}
错误: {stats['incorrect']}
准确率: {stats['accuracy']}%
"""
        
        messagebox.showinfo("学习统计", message)
        self._on_close()
    
    def _on_close(self):
        """关闭窗口"""
        self.window.destroy()
        if self.on_complete_callback:
            self.on_complete_callback()
    
    def _toggle_topmost(self):
        """切换窗口置顶状态"""
        self.is_topmost = not self.is_topmost
        self.window.attributes('-topmost', self.is_topmost)
        
        # 更新按钮样式
        if self.is_topmost:
            self.topmost_button.config(bootstyle="success")
        else:
            self.topmost_button.config(bootstyle="secondary-outline")
