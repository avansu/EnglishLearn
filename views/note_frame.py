"""
NoteFrame类 - 独立笔记管理界面
"""
import json
import re
import sqlite3
import tkinter as tk
from tkinter import messagebox
import ttkbootstrap as ttk
from ttkbootstrap.constants import *
from controllers.app_controller import AppController
from models.note import Note
from datetime import datetime


class NoteFrame:
    """笔记管理界面类"""
    
    def __init__(self, window: tk.Toplevel, controller: AppController, on_complete_callback):
        """
        初始化笔记管理界面
        
        Args:
            window: Toplevel窗口
            controller: 应用控制器
            on_complete_callback: 完成时的回调函数
        """
        self.window = window
        self.controller = controller
        self.on_complete_callback = on_complete_callback
        self.current_note = None  # 当前选中的笔记
        self.is_editing = False  # 是否处于编辑模式
        
        self.window.title("笔记管理")
        
        # 窗口居中
        self._center_window(800, 600)
        
        self.window.protocol("WM_DELETE_WINDOW", self._on_close)
        
        # 应用暗色主题样式
        style = ttk.Style("darkly")
        
        # 创建UI组件
        self._create_widgets()
        
        # 加载笔记列表
        self._load_notes()
    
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
        main_container = ttk.Frame(self.window, padding=20)
        main_container.pack(fill=BOTH, expand=YES)
        
        # 顶部标题栏
        header_frame = ttk.Frame(main_container)
        header_frame.pack(fill=X, pady=(0, 15))
        
        title_label = ttk.Label(
            header_frame,
            text="📝  笔记管理",
            font=("Microsoft YaHei UI", 18, "bold"),
            bootstyle="info"
        )
        title_label.pack(side=LEFT)
        
        close_button = ttk.Button(
            header_frame,
            text="←  返回主页",
            command=self._on_close,
            bootstyle="secondary",
            width=12
        )
        close_button.pack(side=RIGHT)
        
        # 主内容区域 - 左右分栏
        content_frame = ttk.Frame(main_container)
        content_frame.pack(fill=BOTH, expand=YES)
        
        # 左侧：笔记列表
        left_panel = ttk.Frame(content_frame)
        left_panel.pack(side=LEFT, fill=BOTH, expand=NO, padx=(0, 10))
        left_panel.config(width=250)
        
        # 笔记列表标签
        list_label = ttk.Label(
            left_panel,
            text="📚  笔记列表",
            font=("Microsoft YaHei UI", 11, "bold"),
            bootstyle="info"
        )
        list_label.pack(fill=X, pady=(0, 5))
        
        # 笔记列表Listbox
        list_frame = ttk.Frame(left_panel)
        list_frame.pack(fill=BOTH, expand=YES)
        
        scrollbar = ttk.Scrollbar(list_frame, bootstyle="info-round")
        scrollbar.pack(side=RIGHT, fill=Y)
        
        self.note_listbox = tk.Listbox(
            list_frame,
            yscrollcommand=scrollbar.set,
            font=("Microsoft YaHei UI", 9),
            bg="#2b3e50",
            fg="#ffffff",
            selectbackground="#3498db",
            selectforeground="#ffffff",
            highlightthickness=0,
            bd=0
        )
        self.note_listbox.pack(side=LEFT, fill=BOTH, expand=YES)
        scrollbar.config(command=self.note_listbox.yview)
        
        # 绑定选择事件
        self.note_listbox.bind("<<ListboxSelect>>", self._on_note_selected)
        
        # 右侧：笔记详情/编辑区
        right_panel = ttk.Frame(content_frame)
        right_panel.pack(side=RIGHT, fill=BOTH, expand=YES)
        
        # 标题输入区
        title_frame = ttk.Frame(right_panel)
        title_frame.pack(fill=X, pady=(0, 10))
        
        title_label = ttk.Label(
            title_frame,
            text="标题:",
            font=("Microsoft YaHei UI", 10),
            width=6
        )
        title_label.pack(side=LEFT)
        
        self.title_entry = ttk.Entry(
            title_frame,
            font=("Microsoft YaHei UI", 10)
        )
        self.title_entry.pack(side=LEFT, fill=X, expand=YES)
        
        # 操作按钮区（移到标题下方）
        button_frame = ttk.Frame(right_panel)
        button_frame.pack(fill=X, pady=(10, 10))
        
        self.save_button = ttk.Button(
            button_frame,
            text="💾  保存",
            command=self._on_save_note,
            bootstyle="success",
            width=12
        )
        self.save_button.pack(side=LEFT, padx=5)
        
        self.edit_button = ttk.Button(
            button_frame,
            text="✏️  编辑",
            command=self._on_edit_note,
            bootstyle="info",
            width=12,
            state=tk.DISABLED
        )
        self.edit_button.pack(side=LEFT, padx=5)
        
        self.delete_button = ttk.Button(
            button_frame,
            text="🗑️  删除",
            command=self._on_delete_note,
            bootstyle="danger",
            width=12,
            state=tk.DISABLED
        )
        self.delete_button.pack(side=LEFT, padx=5)
        
        # 内容输入区
        content_label = ttk.Label(
            right_panel,
            text="内容:",
            font=("Microsoft YaHei UI", 10)
        )
        content_label.pack(fill=X, pady=(0, 5))
        
        # 格式工具栏
        toolbar_frame = ttk.Frame(right_panel)
        toolbar_frame.pack(fill=X, pady=(0, 5))
        
        # 粗体按钮
        self.bold_btn = ttk.Button(
            toolbar_frame,
            text="B",
            command=self._apply_bold,
            bootstyle="secondary-outline",
            width=3
        )
        self.bold_btn.pack(side=LEFT, padx=2)
        
        # 斜体按钮
        self.italic_btn = ttk.Button(
            toolbar_frame,
            text="I",
            command=self._apply_italic,
            bootstyle="secondary-outline",
            width=3
        )
        self.italic_btn.pack(side=LEFT, padx=2)
        
        # 下划线按钮
        self.underline_btn = ttk.Button(
            toolbar_frame,
            text="U",
            command=self._apply_underline,
            bootstyle="secondary-outline",
            width=3
        )
        self.underline_btn.pack(side=LEFT, padx=2)
        
        # 分隔符
        ttk.Separator(toolbar_frame, orient=tk.VERTICAL).pack(side=LEFT, fill=Y, padx=5)
        
        # 颜色按钮
        colors = [
            ("🔴", "#e74c3c"),
            ("🟢", "#2ecc71"),
            ("🔵", "#3498db"),
            ("🟡", "#f39c12"),
            ("🟣", "#9b59b6"),
            ("⚫", "#2c3e50")
        ]
        
        for emoji, color in colors:
            btn = ttk.Button(
                toolbar_frame,
                text=emoji,
                command=lambda c=color: self._apply_color(c),
                bootstyle="secondary-outline",
                width=3
            )
            btn.pack(side=LEFT, padx=1)
        
        # 分隔符
        ttk.Separator(toolbar_frame, orient=tk.VERTICAL).pack(side=LEFT, fill=Y, padx=5)
        
        # 字号按钮
        self.size_var = tk.StringVar(value="10")
        size_combo = ttk.Combobox(
            toolbar_frame,
            textvariable=self.size_var,
            values=["8", "10", "12", "14", "16", "18", "20"],
            width=5,
            state="readonly"
        )
        size_combo.pack(side=LEFT, padx=2)
        size_combo.bind("<<ComboboxSelected>>", lambda e: self._apply_size())
        
        # 清除格式按钮
        clear_btn = ttk.Button(
            toolbar_frame,
            text="清除格式",
            command=self._clear_format,
            bootstyle="secondary-outline",
            width=8
        )
        clear_btn.pack(side=LEFT, padx=5)
        
        content_frame = ttk.Frame(right_panel)
        content_frame.pack(fill=BOTH, expand=YES, pady=(0, 10))
        
        content_scrollbar = ttk.Scrollbar(content_frame, bootstyle="info-round")
        content_scrollbar.pack(side=RIGHT, fill=Y)
        
        self.content_text = tk.Text(
            content_frame,
            font=("Microsoft YaHei UI", 10),
            wrap=tk.WORD,
            yscrollcommand=content_scrollbar.set,
            bg="#2b3e50",
            fg="#ffffff",
            insertbackground="#ffffff"
        )
        self.content_text.pack(side=LEFT, fill=BOTH, expand=YES)
        content_scrollbar.config(command=self.content_text.yview)
        
        # 时间信息区
        self.time_label = ttk.Label(
            right_panel,
            text="",
            font=("Microsoft YaHei UI", 8),
            bootstyle="secondary"
        )
        self.time_label.pack(fill=X, pady=(5, 0))
        
        # 设置初始焦点
        self.title_entry.focus()
    
    def _load_notes(self):
        """加载笔记列表"""
        # 清空现有列表
        self.note_listbox.delete(0, tk.END)
        
        # 获取所有笔记
        notes = self.controller.database.get_all_notes()
        
        # 填充列表
        for note in notes:
            # 格式化显示：标题 + 时间
            time_str = note.updated_at.strftime("%m-%d %H:%M")
            display_text = f"{note.title}\n  {time_str}"
            self.note_listbox.insert(tk.END, display_text)
            # 存储笔记ID作为数据
            self.note_listbox.itemconfig(tk.END, {'fg': '#ffffff'})
    
    def _on_note_selected(self, event):
        """笔记选择事件处理"""
        selection = self.note_listbox.curselection()
        
        if not selection:
            return
        
        # 获取选中的索引
        index = selection[0]
        
        # 获取所有笔记
        notes = self.controller.database.get_all_notes()
        
        if index < len(notes):
            self.current_note = notes[index]
            self._display_note(self.current_note)
            self.is_editing = False
            
            # 启用编辑和删除按钮，禁用保存按钮
            self.edit_button.config(state=tk.NORMAL)
            self.delete_button.config(state=tk.NORMAL)
            self.save_button.config(state=tk.DISABLED)
    
    def _display_note(self, note: Note):
        """显示笔记内容（只读模式，显示格式）"""
        # 显示标题（只读）
        self.title_entry.config(state=tk.NORMAL)
        self.title_entry.delete(0, tk.END)
        self.title_entry.insert(0, note.title)
        self.title_entry.config(state=tk.DISABLED)
        
        # 显示带格式的内容（只读）
        self.content_text.config(state=tk.NORMAL)
        self._set_formatted_content(note.content)
        self.content_text.config(state=tk.DISABLED)
        
        # 显示时间信息
        created_str = note.created_at.strftime("%Y-%m-%d %H:%M:%S")
        updated_str = note.updated_at.strftime("%Y-%m-%d %H:%M:%S")
        self.time_label.config(text=f"创建: {created_str}  |  修改: {updated_str}")
    
    def _on_edit_note(self):
        """编辑笔记按钮事件处理"""
        if not self.current_note:
            return
        
        # 设置为编辑模式
        self.is_editing = True
        
        # 启用输入框
        self.title_entry.config(state=tk.NORMAL)
        self.content_text.config(state=tk.NORMAL)
        
        # 内容已经加载了格式，直接启用编辑即可
        
        # 更新按钮状态
        self.edit_button.config(state=tk.DISABLED)
        self.save_button.config(state=tk.NORMAL)
        
        # 聚焦到内容输入框
        self.content_text.focus()
    
    
    def _on_save_note(self):
        """保存笔记按钮事件处理"""
        # 获取标题和内容（带格式）
        title = self.title_entry.get().strip()
        formatted_content = self._get_formatted_content()
        
        # 验证输入
        if not title:
            messagebox.showwarning("提示", "标题不能为空")
            return
        
        # 检查内容是否为空（解析JSON获取纯文本）
        try:
            content_data = json.loads(formatted_content)
            plain_content = content_data.get('content', '').strip()
            if not plain_content:
                messagebox.showwarning("提示", "内容不能为空")
                return
        except:
            if not formatted_content.strip():
                messagebox.showwarning("提示", "内容不能为空")
                return
        
        if len(title) > 100:
            messagebox.showwarning("提示", "标题不能超过100字符")
            return
        
        try:
            if self.current_note:
                # 更新现有笔记
                self.current_note.title = title
                self.current_note.content = formatted_content
                self.current_note.updated_at = datetime.now()
                self.controller.database.update_note(self.current_note)
                messagebox.showinfo("成功", "笔记更新成功！")
            else:
                # 创建新笔记
                note = Note(title=title, content=formatted_content)
                note_id = self.controller.database.save_note(note)
                note.id = note_id
                messagebox.showinfo("成功", "笔记保存成功！")
            
            # 刷新笔记列表
            self._load_notes()
            
            # 清空输入区，准备添加新笔记
            self.current_note = None
            self.title_entry.config(state=tk.NORMAL)
            self.title_entry.delete(0, tk.END)
            self.content_text.config(state=tk.NORMAL)
            self.content_text.delete("1.0", tk.END)
            self.time_label.config(text="")
            
            # 更新按钮状态
            self.edit_button.config(state=tk.DISABLED)
            self.delete_button.config(state=tk.DISABLED)
            self.save_button.config(state=tk.NORMAL)
            
            # 聚焦到标题输入框
            self.title_entry.focus()
            
        except sqlite3.Error as e:
            messagebox.showerror("错误", f"保存笔记失败: {str(e)}")
    
    def _on_delete_note(self):
        """删除笔记按钮事件处理"""
        if not self.current_note:
            return
        
        result = messagebox.askyesno("确认删除", f"确定要删除笔记「{self.current_note.title}」吗？")
        
        if not result:
            return
        
        try:
            # 删除笔记
            self.controller.database.delete_note(self.current_note.id)
            
            # 显示成功反馈
            messagebox.showinfo("成功", "笔记已删除")
            
            # 清空当前笔记
            self.current_note = None
            
            # 清空显示区
            self.title_entry.config(state=tk.NORMAL)
            self.title_entry.delete(0, tk.END)
            self.content_text.config(state=tk.NORMAL)
            self.content_text.delete("1.0", tk.END)
            self.time_label.config(text="")
            
            # 更新按钮状态
            self.edit_button.config(state=tk.DISABLED)
            self.delete_button.config(state=tk.DISABLED)
            
            # 刷新笔记列表
            self._load_notes()
            
            # 聚焦到标题输入框
            self.title_entry.focus()
            
        except sqlite3.Error as e:
            messagebox.showerror("错误", f"删除笔记失败: {str(e)}")
    
    # 富文本格式方法
    
    def _apply_bold(self):
        """应用粗体格式"""
        try:
            if self.content_text.tag_ranges(tk.SEL):
                current_tags = self.content_text.tag_names(tk.SEL_FIRST)
                if "bold" in current_tags:
                    self.content_text.tag_remove("bold", tk.SEL_FIRST, tk.SEL_LAST)
                else:
                    self.content_text.tag_add("bold", tk.SEL_FIRST, tk.SEL_LAST)
                    self.content_text.tag_config("bold", font=("Microsoft YaHei UI", 10, "bold"))
        except tk.TclError:
            pass
    
    def _apply_italic(self):
        """应用斜体格式"""
        try:
            if self.content_text.tag_ranges(tk.SEL):
                current_tags = self.content_text.tag_names(tk.SEL_FIRST)
                if "italic" in current_tags:
                    self.content_text.tag_remove("italic", tk.SEL_FIRST, tk.SEL_LAST)
                else:
                    self.content_text.tag_add("italic", tk.SEL_FIRST, tk.SEL_LAST)
                    self.content_text.tag_config("italic", font=("Microsoft YaHei UI", 10, "italic"))
        except tk.TclError:
            pass
    
    def _apply_underline(self):
        """应用下划线格式"""
        try:
            if self.content_text.tag_ranges(tk.SEL):
                current_tags = self.content_text.tag_names(tk.SEL_FIRST)
                if "underline" in current_tags:
                    self.content_text.tag_remove("underline", tk.SEL_FIRST, tk.SEL_LAST)
                else:
                    self.content_text.tag_add("underline", tk.SEL_FIRST, tk.SEL_LAST)
                    self.content_text.tag_config("underline", underline=True)
        except tk.TclError:
            pass
    
    def _apply_color(self, color):
        """应用文字颜色"""
        try:
            if self.content_text.tag_ranges(tk.SEL):
                tag_name = f"color_{color.replace('#', '')}"
                self.content_text.tag_add(tag_name, tk.SEL_FIRST, tk.SEL_LAST)
                self.content_text.tag_config(tag_name, foreground=color)
        except tk.TclError:
            pass
    
    def _apply_size(self):
        """应用字号"""
        try:
            if self.content_text.tag_ranges(tk.SEL):
                size = int(self.size_var.get())
                tag_name = f"size_{size}"
                self.content_text.tag_add(tag_name, tk.SEL_FIRST, tk.SEL_LAST)
                self.content_text.tag_config(tag_name, font=("Microsoft YaHei UI", size))
        except (tk.TclError, ValueError):
            pass
    
    def _clear_format(self):
        """清除选中文本的所有格式"""
        try:
            if self.content_text.tag_ranges(tk.SEL):
                for tag in self.content_text.tag_names(tk.SEL_FIRST):
                    if tag not in ("sel",):
                        self.content_text.tag_remove(tag, tk.SEL_FIRST, tk.SEL_LAST)
        except tk.TclError:
            pass
    
    def _on_close(self):
        """关闭窗口"""
        self.window.destroy()
        if self.on_complete_callback:
            self.on_complete_callback()
    
    def _render_markdown(self, text_widget, markdown_text):
        """
        渲染Markdown文本到Text组件
        支持的格式：
        - # 标题 (h1-h6)
        - **粗体**
        - *斜体*
        - `代码`
        - - 列表
        - > 引用
        - --- 分隔线
        """
        # 清空并启用编辑
        text_widget.config(state=tk.NORMAL)
        text_widget.delete("1.0", tk.END)
        
        # 配置标签样式
        text_widget.tag_config("h1", font=("Microsoft YaHei UI", 16, "bold"), foreground="#3498db", spacing3=10)
        text_widget.tag_config("h2", font=("Microsoft YaHei UI", 14, "bold"), foreground="#3498db", spacing3=8)
        text_widget.tag_config("h3", font=("Microsoft YaHei UI", 12, "bold"), foreground="#3498db", spacing3=6)
        text_widget.tag_config("bold", font=("Microsoft YaHei UI", 10, "bold"))
        text_widget.tag_config("italic", font=("Microsoft YaHei UI", 10, "italic"))
        text_widget.tag_config("code", font=("Consolas", 9), background="#34495e", foreground="#e74c3c")
        text_widget.tag_config("list", lmargin1=20, lmargin2=20)
        text_widget.tag_config("quote", lmargin1=20, lmargin2=20, foreground="#95a5a6", font=("Microsoft YaHei UI", 10, "italic"))
        text_widget.tag_config("separator", foreground="#7f8c8d")
        
        lines = markdown_text.split('\n')
        
        for line in lines:
            # 标题
            if line.startswith('# '):
                text_widget.insert(tk.END, line[2:] + '\n', "h1")
            elif line.startswith('## '):
                text_widget.insert(tk.END, line[3:] + '\n', "h2")
            elif line.startswith('### '):
                text_widget.insert(tk.END, line[4:] + '\n', "h3")
            # 分隔线
            elif line.strip() in ['---', '***', '___']:
                text_widget.insert(tk.END, '─' * 50 + '\n', "separator")
            # 引用
            elif line.startswith('> '):
                text_widget.insert(tk.END, '  ' + line[2:] + '\n', "quote")
            # 列表
            elif line.strip().startswith('- ') or line.strip().startswith('* '):
                text_widget.insert(tk.END, '  • ' + line.strip()[2:] + '\n', "list")
            # 普通文本（处理行内格式）
            else:
                self._render_inline_markdown(text_widget, line + '\n')
        
        # 禁用编辑
        text_widget.config(state=tk.DISABLED)
    
    def _render_inline_markdown(self, text_widget, text):
        """渲染行内Markdown格式"""
        pos = 0
        
        # 匹配粗体、斜体、代码
        pattern = r'(\*\*.*?\*\*|\*.*?\*|`.*?`)'
        parts = re.split(pattern, text)
        
        for part in parts:
            if not part:
                continue
            
            # 粗体
            if part.startswith('**') and part.endswith('**') and len(part) > 4:
                text_widget.insert(tk.END, part[2:-2], "bold")
            # 斜体
            elif part.startswith('*') and part.endswith('*') and len(part) > 2 and not part.startswith('**'):
                text_widget.insert(tk.END, part[1:-1], "italic")
            # 代码
            elif part.startswith('`') and part.endswith('`') and len(part) > 2:
                text_widget.insert(tk.END, ' ' + part[1:-1] + ' ', "code")
            # 普通文本
            else:
                text_widget.insert(tk.END, part)

    
    def _get_formatted_content(self):
        """获取带格式的内容（序列化为JSON）"""
        content = self.content_text.get("1.0", "end-1c")
        
        # 获取所有tag信息
        tags_info = []
        for tag in self.content_text.tag_names():
            if tag not in ("sel", ""):  # 排除特殊标签
                ranges = self.content_text.tag_ranges(tag)
                if ranges:
                    # 获取tag的配置
                    tag_config = {}
                    try:
                        tag_config = dict(self.content_text.tag_configure(tag))
                    except:
                        pass
                    
                    # 保存tag的所有范围
                    for i in range(0, len(ranges), 2):
                        tags_info.append({
                            'tag': tag,
                            'start': str(ranges[i]),
                            'end': str(ranges[i+1]),
                            'config': tag_config
                        })
        
        # 序列化为JSON
        formatted_data = {
            'content': content,
            'tags': tags_info
        }
        
        return json.dumps(formatted_data, ensure_ascii=False)
    
    def _set_formatted_content(self, formatted_json):
        """设置带格式的内容（从JSON反序列化）"""
        try:
            # 解析JSON
            formatted_data = json.loads(formatted_json)
            content = formatted_data.get('content', '')
            tags_info = formatted_data.get('tags', [])
            
            # 设置内容
            self.content_text.delete("1.0", tk.END)
            self.content_text.insert("1.0", content)
            
            # 恢复所有tag
            for tag_info in tags_info:
                tag = tag_info['tag']
                start = tag_info['start']
                end = tag_info['end']
                config = tag_info.get('config', {})
                
                # 应用tag
                self.content_text.tag_add(tag, start, end)
                
                # 配置tag样式
                if config and isinstance(config, dict):
                    # 清理配置（移除无效值）
                    clean_config = {}
                    for k, v in config.items():
                        # 跳过空值
                        if not v:
                            continue
                        # 跳过空容器
                        if v in ("", {}, (), [], "{}"):
                            continue
                        # 跳过包含 {} 的字符串（格式错误的值）
                        if isinstance(v, str) and "{}" in v:
                            continue
                        # 保留有效值
                        clean_config[k] = v
                    
                    if clean_config:
                        try:
                            self.content_text.tag_configure(tag, **clean_config)
                        except tk.TclError:
                            # 如果配置失败，跳过这个tag
                            pass
        
        except (json.JSONDecodeError, KeyError):
            # 如果解析失败，当作纯文本处理
            self.content_text.delete("1.0", tk.END)
            self.content_text.insert("1.0", formatted_json)
