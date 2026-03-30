# 九尾狐桌宠清理工具

## 项目概述
一个桌面虚拟宠物程序，外观为九尾狐chibi角色，
集成系统缓存清理和内存释放功能。
目标平台：Windows
售价：$1 USD

## 技术栈
- Python 3.11+
- PyQt6（桌宠窗口/UI）
- psutil（内存管理）
- winreg / ctypes（Windows系统清理）
- PyInstaller（打包为exe）

## 项目结构
```
fox_cleaner/
├── main.py              # 入口
├── pet_window.py        # 桌宠窗口逻辑
├── cleaner.py           # 清理功能
├── assets/
│   └── fox_idle.png     # 九尾狐抠图素材（透明背景PNG）
├── requirements.txt
└── CLAUDE.md
```

## 核心功能

### 桌宠窗口（pet_window.py）
- 无边框透明窗口
- 始终置顶（stay on top）
- 鼠标左键拖动位置
- 双击触发清理流程
- 右键弹出菜单（关于/退出）
- 默认显示位置：屏幕右下角

### 清理功能（cleaner.py）
- 清理Windows临时文件夹（%TEMP%）
- 清理系统临时文件夹（C:\Windows\Temp）
- 释放内存（EmptyWorkingSet via ctypes）
- 返回清理结果：释放空间大小 + 释放内存大小
- 清理完成后显示气泡提示（QSystemTrayIcon）

### 系统托盘
- 最小化到托盘
- 托盘图标右键菜单：显示/退出

## 素材
- assets/fox_idle.png：九尾狐主图，透明背景，约413×604px

## 当前阶段
静态角色版本，无动画，先跑通核心功能。
动画帧后续添加。

## 打包命令
```bash
pyinstaller --onefile --windowed --icon=assets/fox.ico main.py
```

## 注意事项
- 清理功能需要管理员权限才能清理系统目录
- EmptyWorkingSet需要ctypes调用Windows API
- 打包时assets文件夹需要一起打包
