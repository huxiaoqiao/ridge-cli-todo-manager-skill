---
name: ridge-cli-todo-manager
description: 命令行待办事项管理工具，支持添加、查看、标记完成、删除、搜索待办，导出Markdown格式日报
version: 1.0.0
author: Hermes Agent (ridge)
tags: ["todo", "cli", "productivity", "markdown"]
dependencies: ["python3"]
---

# CLI 待办事项管理工具

一个简单易用的命令行待办事项管理工具，数据存储在本地JSON文件，无需数据库。

## 功能特性

- ✅ 添加待办事项，支持优先级和标签
- 📋 查看待办列表，按优先级排序
- ✔️  标记待办为完成
- 🗑️  删除待办事项
- 🔍 按关键词搜索待办（支持内容和标签搜索）
- 📝 导出Markdown格式日报，方便发送到飞书
- 🔒 文件锁机制避免并发写入冲突（兼容Windows/Linux/macOS）
- 🛡️ 原子写入避免文件损坏
- 🀄️ 完美支持中文、特殊符号和Emoji

## 使用方法

### 添加待办
```bash
python scripts/todo.py add "待办内容" [--priority high|medium|low] [--tag 标签1 --tag 标签2]
```

示例：
```bash
python scripts/todo.py add "完成项目文档" -p high -t 工作 -t 文档
```

### 查看待办列表
```bash
python scripts/todo.py list [--all] [--completed]
```
- 默认只显示未完成的待办
- `--all` 显示所有待办（包括已完成）
- `--completed` 只显示已完成的待办

### 标记待办完成
```bash
python scripts/todo.py complete <待办ID>
```

### 删除待办
```bash
python scripts/todo.py delete <待办ID>
```

### 搜索待办
```bash
python scripts/todo.py search <关键词>
```

### 导出Markdown日报
```bash
python scripts/todo.py export [--date YYYY-MM-DD] [--output 输出文件路径]
```
- 默认导出今天的日报
- 不指定输出路径则打印到标准输出

示例：
```bash
# 导出今天的日报到文件
python scripts/todo.py export -o 今日待办.md
```

## 数据存储
- 数据文件默认存放在 `~/.todo_data.json`
- 自动创建文件，无需手动配置
- 支持并发写入，不会出现文件损坏
