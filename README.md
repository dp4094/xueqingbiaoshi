# 十佳辅导员评优系统 - 使用文档

基于 Python + SQLite + Vue3 的桌面评审应用，支持导师 / 学生信息管理、随机抽选与评分、考察记录归档，适配评审场景高效操作。

## 一、系统简介

### 核心功能

- 导师管理：新增、编辑、删除导师信息，维护导师关联的学生列表。
- 学生管理：新增、编辑、删除学生信息，支持学生照片上传与移除。
- 评审流程：随机轮播候选学生，逐项判定并自动累计得分，支持正式评审与练习场次切换。
- 考察记录：记录每次评审判定明细，支持按导师筛选查看、删除记录。
- 数据展示：提供得分榜、历史评审记录、独立考察记录专属展示页面。

### 技术栈

- 后端 / 桌面：Python 3、SQLite、PyWebView（WinForms/Chromium 内核）
- 前端：Vue 3 + Vite + TypeScript + Pinia + Vue Router
- 打包工具：PyInstaller（前端构建产物通过 PyWebView 加载）**打包工具：PyInstaller（前端构建产物通过 PyWebView 加载）**

## 二、目录结构

```plaintext
xueqingbiaoshi/
├── main.py                # 桌面应用入口，启动 PyWebView 加载前端
├── api.py                 # 后端业务核心，处理导师/学生 CRUD、评审逻辑、记录管理
├── data_store.py          # SQLite 数据库操作，含建表语句与示例数据初始化
├── models.py              # Mentor/Student 数据模型定义，含头像解析逻辑
├── scoring.py             # 评分规则定义与得分明细计算逻辑
├── ui/                    # 旧版内嵌 HTML/CSS/JS 组件（兼容备用）
├── ui_template.py         # 旧版模板导出工具
├── frontend_dist/         # Vue 前端构建产物（运行时自动加载，无需手动修改）
├── xueqingbiaoshi-frontend/  # Vue 前端源码（二次开发用）
├── photos/                # 学生头像存储目录（自动生成）
└── mentors.db             # SQLite 数据库文件（自动生成）
```

## 三、快速启动

### 前提条件

已安装 Python 3.7+，无需额外安装前端依赖（前端构建产物已包含）。

### 运行步骤

1. 进入项目根目录 `xueqingbiaoshi/`

2. 执行命令启动应用：

   bash

   ```bash
   python main.py
   ```

3. 等待 PyWebView 加载前端页面，即可开始使用系统功能。

## 四、打包成 EXE 可执行文件

### 打包命令（Windows 环境）**打包命令（Windows 环境）**

1. 进入项目根目录 `xueqingbiaoshi/`（建议使用 PowerShell 执行）

2. 执行打包命令：
   powershell
   ```powershell
   pyinstaller main.py `
     --name MentorCompetition `
     --noconsole `
     --paths . `
     --hidden-import api `
     --hidden-import data_store `
     --hidden-import models `
     --hidden-import scoring `
     --add-data "frontend_dist;frontend_dist" `
     --add-data "photos;photos" `
     --add-data "mentors.db;."
   ```

### 打包后产物

- 生成的 EXE 文件位于 `dist/MentorCompetition/` 目录下
- 直接运行 `MentorCompetition.exe` 即可启动应用，无需依赖 Python 环境

## 五、注意事项

1. `photos/` 目录用于存储学生头像，请勿手动删除或修改该目录下的文件，以免头像加载异常。
2. `mentors.db` 为数据库文件，删除后会丢失所有导师、学生及评审记录数据，建议定期备份。
3. 打包时确保 `frontend_dist/` 目录存在且完整，否则会导致前端页面无法加载。
