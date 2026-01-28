"""
MainWindow类 - 应用主窗口
"""
import tkinter as tk
from tkinter import filedialog, messagebox
import ttkbootstrap as ttk
from ttkbootstrap.constants import *
from controllers.app_controller import AppController


class MainWindow:
    """主窗口类"""
    
    def __init__(self, root, controller: AppController):
        """
        初始化主窗口
        
        Args:
            root: ttkbootstrap窗口
            controller: 应用控制器
        """
        self.root = root
        self.controller = controller
        self.root.title("中英文学习应用")
        self.root.geometry("650x600")
        
        # 窗口居中
        self._center_window(650, 600)
        
        # 置顶状态
        self.is_topmost = False
        
        # 创建UI组件
        self._create_widgets()
        
        # 延迟更新统计信息，确保窗口已渲染
        self.root.after(100, self._update_statistics)
        self.root.after(100, self._update_dataset_list)
    
    def _center_window(self, width, height):
        """将窗口居中显示"""
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        x = (screen_width - width) // 2
        y = (screen_height - height) // 2
        self.root.geometry(f"{width}x{height}+{x}+{y}")
    
    def _create_stat_item(self, parent, label, value, bootstyle_color):
        """创建单个统计项 - 现代卡片设计"""
        # 统计项容器
        item_frame = tk.Frame(parent, bg="#2a3f54", relief=tk.FLAT, bd=0)
        item_frame.pack(side=LEFT, expand=YES, fill=BOTH, padx=4)
        
        # 内容容器
        content_frame = tk.Frame(item_frame, bg="#2a3f54")
        content_frame.pack(pady=8, padx=4)
        
        # 标签 - 优化字体
        label_widget = tk.Label(
            content_frame,
            text=label,
            font=("Microsoft YaHei UI", 9),
            bg="#2a3f54",
            fg="#95a5a6",
            width=6
        )
        label_widget.pack()
        
        # 数值 - 使用颜色映射（增强亮度）
        color_map = {
            "info": "#5dade2",      # 更亮的蓝色
            "success": "#58d68d",   # 更亮的绿色
            "danger": "#ec7063",    # 更亮的红色
            "warning": "#f8b739"    # 更亮的橙色
        }
        
        value_label = tk.Label(
            content_frame,
            text=str(value),
            font=("Arial", 14, "bold"),
            bg="#2a3f54",
            fg=color_map.get(bootstyle_color, "#ffffff")
        )
        value_label.pack(pady=(4, 0))
        
        return value_label

    def _create_widgets(self):
        """创建UI组件"""
        # 主容器 - 使用8像素网格系统
        main_container = ttk.Frame(self.root, padding=16)
        main_container.pack(fill=X, anchor='n')
        
        # 顶部装饰条
        top_accent = tk.Frame(main_container, bg="#3498db", height=3)
        top_accent.pack(fill=X, pady=(0, 12))
        
        # 标题区域
        title_frame = ttk.Frame(main_container)
        title_frame.pack(pady=(0, 12), fill=X)
        
        # 置顶按钮 - 右上角
        self.topmost_button = ttk.Button(
            title_frame,
            text="置顶",
            command=self._toggle_topmost,
            bootstyle="secondary-outline",
            width=5
        )
        self.topmost_button.pack(side=RIGHT, padx=(8, 0))
        
        # 标题容器
        title_content = ttk.Frame(title_frame)
        title_content.pack(side=LEFT, expand=YES)
        
        # 大标题 - 优化字体
        title_label = ttk.Label(
            title_content,
            text="📚 中英文学习助手",
            font=("Microsoft YaHei UI", 18, "bold"),
            bootstyle="info"
        )
        title_label.pack()
        
        # 副标题
        subtitle_label = ttk.Label(
            title_content,
            text="智能学习 · 高效记忆",
            font=("Microsoft YaHei UI", 9),
            bootstyle="secondary"
        )
        subtitle_label.pack(pady=(4, 0))
        
        # 按钮区域 - 使用卡片式布局
        button_card = tk.Frame(main_container, bg="#1e2a38", relief=tk.FLAT, bd=0)
        button_card.pack(pady=(0, 12), padx=6, fill=X)
        
        # 内边距容器
        button_container = ttk.Frame(button_card, padding=12)
        button_container.pack(fill=X)
        
        # 数据集选择区域
        dataset_frame = ttk.Frame(button_container)
        dataset_frame.pack(pady=(0, 8), fill=X)
        
        ttk.Label(
            dataset_frame,
            text="数据集:",
            font=("Microsoft YaHei UI", 9)
        ).pack(side=LEFT, padx=(0, 8))
        
        self.dataset_var = tk.StringVar(value="全部")
        
        # 使用Combobox但配置样式隐藏箭头
        style = ttk.Style()
        # 配置箭头宽度为0来隐藏它
        style.configure('NoArrow.TCombobox', arrowsize=0)
        
        self.dataset_combo = ttk.Combobox(
            dataset_frame,
            textvariable=self.dataset_var,
            state="readonly",
            width=20,
            font=("Microsoft YaHei UI", 9),
            style='NoArrow.TCombobox'
        )
        self.dataset_combo.pack(side=LEFT, fill=X, expand=YES)
        self.dataset_combo.bind("<<ComboboxSelected>>", lambda e: self._on_dataset_changed())
        
        # 导入按钮 - 优化尺寸
        import_btn = ttk.Button(
            button_container,
            text="📄  导入文档 (Word/TXT)",
            command=self._on_import_document,
            bootstyle="info",
            width=24
        )
        import_btn.pack(pady=4, ipady=8)
        
        # 开始学习按钮 - 主要操作
        start_btn = ttk.Button(
            button_container,
            text="🎯  继续学习",
            command=self._on_start_learning,
            bootstyle="success",
            width=24
        )
        start_btn.pack(pady=4, ipady=8)
        
        # 按钮组 - 次要操作（使用网格布局，2行布局）
        secondary_buttons = ttk.Frame(button_container)
        secondary_buttons.pack(pady=4, fill=X)
        
        # 配置网格列权重，使按钮均匀分布（3列）
        for i in range(3):
            secondary_buttons.columnconfigure(i, weight=1, uniform="button")
        
        # 第一行按钮
        restart_btn = ttk.Button(
            secondary_buttons,
            text="🔄 重新开始",
            command=self._on_restart_learning,
            bootstyle="info-outline"
        )
        restart_btn.grid(row=0, column=0, padx=3, pady=(0, 4), sticky="ew", ipady=6)
        
        note_btn = ttk.Button(
            secondary_buttons,
            text="📝 笔记管理",
            command=self._on_note_management,
            bootstyle="info-outline"
        )
        note_btn.grid(row=0, column=1, padx=3, pady=(0, 4), sticky="ew", ipady=6)
        
        review_btn = ttk.Button(
            secondary_buttons,
            text="🔁 复习错误",
            command=self._on_review_errors,
            bootstyle="warning-outline"
        )
        review_btn.grid(row=0, column=2, padx=3, pady=(0, 4), sticky="ew", ipady=6)
        
        # 第二行按钮
        export_btn = ttk.Button(
            secondary_buttons,
            text="📤 导出错误",
            command=self._on_export_errors,
            bootstyle="success-outline"
        )
        export_btn.grid(row=1, column=0, padx=3, pady=0, sticky="ew", ipady=6)
        
        clear_btn = ttk.Button(
            secondary_buttons,
            text="🗑️ 清空数据",
            command=self._on_clear_database,
            bootstyle="danger-outline"
        )
        clear_btn.grid(row=1, column=1, padx=3, pady=0, sticky="ew", ipady=6)
        
        # 统计信息区域 - 现代卡片设计
        stats_card = tk.Frame(main_container, bg="#1e2a38", relief=tk.FLAT, bd=0)
        stats_card.pack(pady=(0, 12), padx=6, fill=X)
        
        # 统计容器
        stats_container = tk.Frame(stats_card, bg="#1e2a38")
        stats_container.pack(fill=X, padx=16, pady=16)
        
        # 统计标题
        stats_title = tk.Label(
            stats_container,
            text="📊 学习统计",
            font=("Microsoft YaHei UI", 11, "bold"),
            bg="#1e2a38",
            fg="#3498db"
        )
        stats_title.pack(pady=(0, 12))
        
        # 统计数据容器 - 网格布局
        stats_grid = tk.Frame(stats_container, bg="#1e2a38")
        stats_grid.pack(pady=(0, 8), fill=X)
        
        # 创建统计项
        self.stat_total = self._create_stat_item(stats_grid, "总词条", "0", "info")
        self.stat_learned = self._create_stat_item(stats_grid, "已学习", "0", "success")
        self.stat_errors = self._create_stat_item(stats_grid, "错误", "0", "danger")
        self.stat_progress = self._create_stat_item(stats_grid, "进度", "0%", "warning")
        
        # 进度条区域
        progress_container = tk.Frame(stats_container, bg="#1e2a38")
        progress_container.pack(pady=(8, 0), padx=0, fill=X)
        
        # 进度条背景 - 圆角效果
        progress_bg = tk.Canvas(
            progress_container, 
            height=12, 
            bg="#0d1620", 
            highlightthickness=0,
            bd=0
        )
        progress_bg.pack(fill=X, padx=0)
        
        self.progress_bar_canvas = progress_bg
        # 创建圆角进度条
        self.progress_bar_rect = progress_bg.create_rectangle(
            0, 0, 0, 12, 
            fill="#3498db", 
            outline="",
            width=0
        )
        
    def _on_import_document(self):
        """导入文档按钮事件处理"""
        file_path = filedialog.askopenfilename(
            title="选择文档",
            filetypes=[
                ("支持的文件", "*.docx;*.txt"),
                ("Word文档", "*.docx"),
                ("文本文件", "*.txt"),
                ("所有文件", "*.*")
            ]
        )
        
        if file_path:
            # 获取文件名作为默认数据集名称
            import os
            default_name = os.path.splitext(os.path.basename(file_path))[0]
            
            # 获取已有的数据集列表
            datasets = self.controller.database.get_datasets()
            
            # 创建对话框让用户输入或选择数据集名称
            from tkinter import simpledialog
            dataset_name = simpledialog.askstring(
                "数据集名称",
                f"请输入数据集名称（用于区分不同批次的数据）：\n\n已有数据集: {', '.join(datasets) if datasets else '无'}\n\n默认使用文件名: {default_name}",
                initialvalue=default_name
            )
            
            if not dataset_name:
                # 用户取消了输入，使用默认名称
                dataset_name = default_name
            
            try:
                count = self.controller.import_document(file_path, dataset_name)
                messagebox.showinfo("导入成功", f"✓ 成功导入 {count} 个词条到数据集「{dataset_name}」！")
                self._update_dataset_list()
                self._update_statistics()
            except FileNotFoundError:
                messagebox.showerror("错误", "✗ 文件未找到")
            except ValueError as e:
                messagebox.showerror("错误", f"✗ {str(e)}")
            except Exception as e:
                messagebox.showerror("错误", f"✗ 导入失败: {e}")
    
    def _on_start_learning(self):
        """开始学习按钮事件处理（继续上次进度）"""
        try:
            # 获取选择的数据集
            selected_dataset = self.dataset_var.get()
            dataset_filter = None if selected_dataset == "全部" else selected_dataset
            
            # 检查是否有学习进度
            last_entry_id = self.controller.database.get_learning_progress()
            
            if last_entry_id:
                # 有进度，显示提示
                all_entries = self.controller.get_all_entries()
                current_pos = 0
                for i, entry in enumerate(all_entries):
                    if entry.id == last_entry_id:
                        current_pos = i + 1
                        break
                
                result = messagebox.askyesno(
                    "继续学习",
                    f"检测到上次学习进度（第 {current_pos}/{len(all_entries)} 个词条）\n\n是否继续上次的学习？\n\n点击\"是\"继续，点击\"否\"从头开始"
                )
                
                if result:
                    # 继续学习
                    session = self.controller.start_learning_session(resume=True, dataset_name=dataset_filter)
                else:
                    # 从头开始
                    session = self.controller.restart_learning(dataset_name=dataset_filter)
            else:
                # 没有进度，直接开始
                session = self.controller.start_learning_session(resume=False, dataset_name=dataset_filter)
            
            self._open_learning_frame(session)
        except ValueError as e:
            messagebox.showwarning("提示", str(e))
    
    def _on_restart_learning(self):
        """重新开始学习按钮事件处理"""
        try:
            result = messagebox.askyesno(
                "重新开始",
                "确定要从头开始学习吗？\n\n这将清除当前的学习进度。"
            )
            
            if result:
                # 获取选择的数据集
                selected_dataset = self.dataset_var.get()
                dataset_filter = None if selected_dataset == "全部" else selected_dataset
                
                session = self.controller.restart_learning(dataset_name=dataset_filter)
                self._open_learning_frame(session)
        except ValueError as e:
            messagebox.showwarning("提示", str(e))
    
    def _on_review_errors(self):
        """复习错误词条按钮事件处理"""
        error_entries = self.controller.get_error_entries()
        
        if not error_entries:
            messagebox.showinfo("提示", "暂无错误词条需要复习")
            return
        
        # 打开复习界面
        self._open_review_frame()
    
    def _on_export_errors(self):
        """导出错误词条按钮事件处理"""
        error_entries = self.controller.get_error_entries()
        
        if not error_entries:
            messagebox.showinfo("提示", "暂无错误词条可导出")
            return
        
        # 选择保存位置
        file_path = filedialog.asksaveasfilename(
            title="导出错误词条",
            defaultextension=".txt",
            filetypes=[
                ("文本文件", "*.txt"),
                ("所有文件", "*.*")
            ],
            initialfile="错误词条.txt"
        )
        
        if not file_path:
            return
        
        try:
            # 导出为制表符分隔的格式
            with open(file_path, 'w', encoding='utf-8') as f:
                for entry in error_entries:
                    # 格式：中文\t英文
                    f.write(f"{entry.chinese}\t{entry.english}\n")
            
            messagebox.showinfo("导出成功", f"✓ 已成功导出 {len(error_entries)} 个错误词条到:\n{file_path}")
        
        except Exception as e:
            messagebox.showerror("导出失败", f"✗ 导出失败: {e}")
    
    def _on_note_management(self):
        """笔记管理按钮事件处理"""
        # 打开笔记管理界面
        self._open_note_frame()
    
    def _on_clear_database(self):
        """清空数据库按钮事件处理"""
        # 获取所有数据集
        datasets = self.controller.database.get_datasets()
        
        if not datasets:
            messagebox.showinfo("提示", "当前没有任何数据")
            return
        
        # 创建选择对话框
        dialog = tk.Toplevel(self.root)
        dialog.title("选择要清空的数据集")
        dialog.geometry("380x380")
        dialog.transient(self.root)
        dialog.grab_set()
        
        # 居中显示
        dialog.update_idletasks()
        x = (dialog.winfo_screenwidth() // 2) - (400 // 2)
        y = (dialog.winfo_screenheight() // 2) - (400 // 2)
        dialog.geometry(f"410x410+{x}+{y}")
        
        # 标题
        title_label = ttk.Label(
            dialog,
            text="⚠️ 选择要清空的数据集",
            font=("Microsoft YaHei UI", 12, "bold"),
            bootstyle="warning"
        )
        title_label.pack(pady=10)
        
        # 说明
        info_label = ttk.Label(
            dialog,
            text="请选择要清空的数据集（此操作不可恢复）",
            font=("Microsoft YaHei UI", 9)
        )
        info_label.pack(pady=5)
        
        # 列表框容器
        list_frame = ttk.Frame(dialog)
        list_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        # 滚动条
        scrollbar = ttk.Scrollbar(list_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # 列表框
        listbox = tk.Listbox(
            list_frame,
            yscrollcommand=scrollbar.set,
            font=("Microsoft YaHei UI", 10),
            selectmode=tk.SINGLE
        )
        listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=listbox.yview)
        
        # 添加选项
        listbox.insert(tk.END, "【全部数据集】")
        for dataset in datasets:
            # 获取该数据集的词条数
            cursor = self.controller.database.connection.cursor()
            cursor.execute("SELECT COUNT(*) FROM entries WHERE dataset_name = ?", (dataset,))
            count = cursor.fetchone()[0]
            listbox.insert(tk.END, f"{dataset} ({count} 个词条)")
        
        # 默认选中第一项
        listbox.selection_set(0)
        
        # 按钮区域
        button_frame = ttk.Frame(dialog)
        button_frame.pack(pady=10)
        
        def on_confirm():
            selection = listbox.curselection()
            if not selection:
                messagebox.showwarning("提示", "请选择要清空的数据集")
                return
            
            index = selection[0]
            
            if index == 0:
                # 清空全部
                result = messagebox.askyesno(
                    "确认清空",
                    "⚠️ 警告：此操作将删除所有词条和学习记录！\n\n确定要清空所有数据吗？\n\n此操作不可恢复！",
                    icon='warning'
                )
                
                if result:
                    try:
                        cursor = self.controller.database.connection.cursor()
                        cursor.execute("DELETE FROM entries")
                        cursor.execute("DELETE FROM learning_progress")
                        cursor.execute("DELETE FROM sqlite_sequence WHERE name='entries'")
                        cursor.execute("DELETE FROM sqlite_sequence WHERE name='learning_progress'")
                        self.controller.database.connection.commit()
                        
                        messagebox.showinfo("成功", "✓ 已清空所有数据！")
                        dialog.destroy()
                        self._update_dataset_list()
                        self._update_statistics()
                    except Exception as e:
                        messagebox.showerror("错误", f"✗ 清空失败: {e}")
            else:
                # 清空特定数据集
                dataset_name = datasets[index - 1]
                result = messagebox.askyesno(
                    "确认清空",
                    f"⚠️ 警告：此操作将删除数据集「{dataset_name}」的所有词条！\n\n确定要清空吗？\n\n此操作不可恢复！",
                    icon='warning'
                )
                
                if result:
                    try:
                        cursor = self.controller.database.connection.cursor()
                        # 删除该数据集的所有词条
                        cursor.execute("DELETE FROM entries WHERE dataset_name = ?", (dataset_name,))
                        self.controller.database.connection.commit()
                        
                        messagebox.showinfo("成功", f"✓ 已清空数据集「{dataset_name}」！")
                        dialog.destroy()
                        self._update_dataset_list()
                        self._update_statistics()
                    except Exception as e:
                        messagebox.showerror("错误", f"✗ 清空失败: {e}")
        
        def on_cancel():
            dialog.destroy()
        
        confirm_btn = ttk.Button(
            button_frame,
            text="确认清空",
            command=on_confirm,
            bootstyle="danger",
            width=12
        )
        confirm_btn.pack(side=tk.LEFT, padx=5)
        
        cancel_btn = ttk.Button(
            button_frame,
            text="取消",
            command=on_cancel,
            bootstyle="secondary",
            width=12
        )
        cancel_btn.pack(side=tk.LEFT, padx=5)
    
    def _open_learning_frame(self, session, is_review=False):
        """打开学习界面"""
        from views.learning_frame import LearningFrame
        from controllers.learning_controller import LearningController
        
        # 隐藏主窗口
        self.root.withdraw()
        
        # 创建学习窗口
        learning_window = tk.Toplevel(self.root)
        learning_controller = LearningController(session, self.controller.database)
        LearningFrame(learning_window, learning_controller, self._on_learning_complete)
    
    def _open_review_frame(self):
        """打开复习界面"""
        from views.review_frame import ReviewFrame
        
        # 隐藏主窗口
        self.root.withdraw()
        
        # 创建复习窗口
        review_window = tk.Toplevel(self.root)
        ReviewFrame(review_window, self.controller, self._on_learning_complete)
    
    def _open_note_frame(self):
        """打开笔记管理界面"""
        from views.note_frame import NoteFrame
        
        # 隐藏主窗口
        self.root.withdraw()
        
        # 创建笔记管理窗口
        note_window = tk.Toplevel(self.root)
        NoteFrame(note_window, self.controller, self._on_learning_complete)
    
    def _on_learning_complete(self):
        """学习完成回调"""
        print("学习完成，更新统计信息...")  # 调试信息
        self._update_statistics()
        self.root.deiconify()
    
    def _update_dataset_list(self):
        """更新数据集列表"""
        datasets = self.controller.database.get_datasets()
        values = ["全部"] + datasets
        self.dataset_combo['values'] = values
        if self.dataset_var.get() not in values:
            self.dataset_var.set("全部")
    
    def _on_dataset_changed(self):
        """数据集切换事件"""
        self._update_statistics()
    
    def _toggle_topmost(self):
        """切换窗口置顶状态"""
        self.is_topmost = not self.is_topmost
        self.root.attributes('-topmost', self.is_topmost)
        
        # 更新按钮样式
        if self.is_topmost:
            self.topmost_button.config(bootstyle="success")
        else:
            self.topmost_button.config(bootstyle="secondary-outline")
    
    def _update_statistics(self):
        """更新统计信息显示"""
        # 获取当前选择的数据集（安全检查）
        try:
            selected_dataset = self.dataset_var.get()
        except (AttributeError, tk.TclError):
            # 如果dataset_var还未初始化，使用"全部"
            selected_dataset = "全部"
        
        dataset_filter = None if selected_dataset == "全部" else selected_dataset
        
        # 获取统计信息（按数据集过滤）
        stats = self.controller.get_statistics(dataset_name=dataset_filter)
        
        # 颜色映射
        color_map = {
            "info": "#5dade2",      # 更亮的蓝色
            "success": "#58d68d",   # 更亮的绿色
            "danger": "#ec7063",    # 更亮的红色
            "warning": "#f8b739"    # 更亮的橙色
        }
        
        # 更新各个统计项（包括颜色）
        self.stat_total.config(text=str(stats['total']), fg=color_map["info"])
        self.stat_learned.config(text=str(stats['learned']), fg=color_map["success"])
        self.stat_errors.config(text=str(stats['errors']), fg=color_map["danger"])
        self.stat_progress.config(text=f"{stats['progress']}%", fg=color_map["warning"])
        
        # 更新进度条 - 带动画效果
        self.root.update_idletasks()
        canvas_width = self.progress_bar_canvas.winfo_width()
        if canvas_width > 1:
            bar_width = canvas_width * stats['progress'] / 100
            # 根据进度改变颜色
            if stats['progress'] < 30:
                color = "#e74c3c"  # 红色
            elif stats['progress'] < 70:
                color = "#f39c12"  # 橙色
            else:
                color = "#2ecc71"  # 绿色
            
            self.progress_bar_canvas.itemconfig(self.progress_bar_rect, fill=color)
            self.progress_bar_canvas.coords(
                self.progress_bar_rect,
                0, 0, bar_width, 12
            )
