@echo off
chcp 65001 >nul
echo 正在创建桌面快捷方式...

set "EXE_PATH=%~dp0dist\中英文学习助手.exe"
set "DESKTOP=%USERPROFILE%\Desktop"
set "SHORTCUT=%DESKTOP%\中英文学习助手.lnk"

powershell -Command "$WshShell = New-Object -ComObject WScript.Shell; $Shortcut = $WshShell.CreateShortcut('%SHORTCUT%'); $Shortcut.TargetPath = '%EXE_PATH%'; $Shortcut.WorkingDirectory = '%~dp0dist'; $Shortcut.Save()"

if exist "%SHORTCUT%" (
    echo ✓ 桌面快捷方式创建成功！
    echo 位置: %SHORTCUT%
) else (
    echo ✗ 创建失败，请手动创建快捷方式
)

pause
