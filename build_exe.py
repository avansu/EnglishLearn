"""
打包脚本 - 使用 PyInstaller 打包应用
"""
import os
import subprocess
import sys

def build_exe():
    """构建可执行文件"""
    
    # PyInstaller 命令
    cmd = [
        'pyinstaller',
        '--name=中英文学习助手',
        '--windowed',  # 不显示控制台窗口
        '--onefile',  # 打包成单个文件
        '--icon=NONE',  # 如果有图标文件可以指定
        '--add-data=.;.',  # 包含当前目录的所有文件
        '--hidden-import=ttkbootstrap',
        '--hidden-import=docx',
        '--hidden-import=PIL',
        '--clean',  # 清理临时文件
        'main.py'
    ]
    
    print("开始打包应用...")
    print(f"执行命令: {' '.join(cmd)}")
    
    try:
        subprocess.run(cmd, check=True)
        print("\n✓ 打包成功！")
        print("可执行文件位置: dist/中英文学习助手.exe")
    except subprocess.CalledProcessError as e:
        print(f"\n✗ 打包失败: {e}")
        sys.exit(1)
    except FileNotFoundError:
        print("\n✗ 未找到 PyInstaller，请先安装:")
        print("pip install pyinstaller")
        sys.exit(1)

if __name__ == "__main__":
    build_exe()
