"""
中英文学习应用 - 主入口文件
"""
import ttkbootstrap as ttk
from ttkbootstrap.constants import *
from controllers.app_controller import AppController
from views.main_window import MainWindow


def main():
    """主函数"""
    # 创建ttkbootstrap根窗口，使用暗色主题
    root = ttk.Window(
        title="中英文学习应用",
        themename="darkly",  # 使用darkly暗色主题
        size=(480, 420),
        resizable=(False, False)
    )
    
    # 创建应用控制器
    controller = AppController()
    
    # 创建主窗口
    main_window = MainWindow(root, controller)
    
    # 启动主循环
    root.mainloop()
    
    # 关闭数据库连接
    controller.close()


if __name__ == "__main__":
    main()
