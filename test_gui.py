"""测试GUI统计显示"""
import ttkbootstrap as ttk
from ttkbootstrap.constants import *
from controllers.app_controller import AppController
from views.main_window import MainWindow

# 创建窗口
root = ttk.Window(
    title="测试统计显示",
    themename="cosmo",
    size=(650, 650),
    resizable=(False, False)
)

# 创建控制器
controller = AppController()

# 创建主窗口
main_window = MainWindow(root, controller)

# 显示统计信息
stats = controller.get_statistics()
print(f"控制器返回的统计: {stats}")

# 启动
root.mainloop()
controller.close()
