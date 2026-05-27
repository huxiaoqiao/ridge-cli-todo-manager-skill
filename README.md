# ridge-cli-todo-manager-skill

Hermes 技能格式的命令行待办事项管理工具。

## 功能特性

- ✅ 添加待办事项，支持优先级（high/medium/low）和多标签
- 📋 查看待办列表，按优先级自动排序
- ✔️  标记待办为完成
- 🗑️  删除待办事项
- 🔍 按关键词搜索待办（同时搜索内容和标签）
- 📝 导出Markdown格式日报，完美适配飞书发送
- 🔒 文件锁机制避免并发写入冲突（兼容Windows/Linux/macOS）
- 🛡️ 原子写入保证数据不会损坏
- 🀄️ 原生支持中文、特殊符号和Emoji
- 📦 零依赖，仅使用Python标准库，无需安装额外包

## 快速开始

### 环境要求
- Python 3.6+

### 安装
1. 克隆仓库到本地：
```bash
git clone https://github.com/huxiaoqiao/ridge-cli-todo-manager-skill.git
cd ridge-cli-todo-manager-skill
```

2. 给脚本添加执行权限：
```bash
chmod +x scripts/todo.py
```

3. （可选）创建软链接到PATH目录，方便全局使用：
```bash
# Linux/macOS
ln -s $(pwd)/scripts/todo.py /usr/local/bin/todo

# Windows (PowerShell 管理员模式)
New-Item -ItemType SymbolicLink -Path "C:\Windows\System32\todo.exe" -Target "C:\path\to\scripts\todo.py"
```

## 部署到 Hermes 技能目录

要在 Hermes Agent 中使用这个技能，将整个目录复制到 Hermes 技能目录：

```bash
# Linux/macOS
cp -r ridge-cli-todo-manager-skill ~/.hermes/skills/

# Windows
xcopy ridge-cli-todo-manager-skill %USERPROFILE%\.hermes\skills\ /E /H /C /I
```

### 验证安装
在 Hermes 会话中使用 `skill_view()` 函数验证技能是否正确加载：

```python
skill_view(name="ridge-cli-todo-manager")
```

如果返回了 SKILL.md 的内容，说明技能已经正确安装，可以使用了。

## 使用示例

### 1. 添加待办
```bash
# 添加普通待办
python scripts/todo.py add "完成项目需求文档"

# 添加高优先级待办，带标签
python scripts/todo.py add "修复线上bug" -p high -t 工作 -t 紧急

# 添加生活类待办
python scripts/todo.py add "买牛奶和水果" -p low -t 生活 -t 购物
```

### 2. 查看待办列表
```bash
# 查看未完成的待办
python scripts/todo.py list

# 查看所有待办（包括已完成）
python scripts/todo.py list --all

# 只查看已完成的待办
python scripts/todo.py list --completed
```

输出示例：
```
📋 待办列表 (共2项):
--------------------------------------------------
⬜ #2 🔴 修复线上bug [工作 紧急]
⬜ #1 🟡 完成项目需求文档 [工作]
```

### 3. 标记待办完成
```bash
python scripts/todo.py complete 2
```

### 4. 删除待办
```bash
python scripts/todo.py delete 3
```

### 5. 搜索待办
```bash
# 搜索包含"项目"的待办
python scripts/todo.py search 项目
```

### 6. 导出Markdown日报
```bash
# 导出今天的日报，打印到屏幕
python scripts/todo.py export

# 导出今天的日报到文件
python scripts/todo.py export -o 今日待办.md

# 导出指定日期的日报
python scripts/todo.py export -d 2024-05-20 -o 2024-05-20日报.md
```

导出的Markdown示例：
```markdown
# 待办日报 2024-05-20

## ✅ 已完成
- [x] 修复线上bug `工作` `紧急`

## ⏳ 待完成
- [ ] 🟡 完成项目需求文档 `工作`
- [ ] 🟢 买牛奶和水果 `生活` `购物`
```

## 运行测试
项目使用pytest编写了完整的测试用例，运行以下命令执行测试：

```bash
# 创建虚拟环境（推荐）
uv venv
source .venv/bin/activate  # Linux/macOS
.venv\Scripts\activate     # Windows

# 安装pytest
uv pip install pytest

# 运行测试
pytest tests/ -v
```

所有测试应该全部通过。

## 项目结构
```
ridge-cli-todo-manager-skill/
├── SKILL.md              # Hermes技能入口文件
├── README.md             # 项目说明文档
├── .gitignore            # Git忽略文件
├── scripts/
│   └── todo.py           # 主程序代码
├── references/
│   └── usage.md          # 额外使用说明
└── tests/
    └── test_todo.py      # 测试用例
```

## 数据存储
- 待办数据默认存储在 `~/.todo_data.json` 文件中
- 首次运行时自动创建，无需手动配置
- 采用文件锁和原子写入技术，保证数据安全
- 可以直接备份这个文件来迁移数据

## 版本历史
- v1.0.0 初始版本，实现所有核心功能
  - 支持添加、查看、标记完成、删除、搜索待办
  - 支持导出Markdown格式日报
  - 处理了以下边界情况：
    - 空列表崩溃：空列表时友好提示，不会报错
    - 特殊符号乱码：原生支持UTF-8编码，完美处理中文、Emoji、特殊字符
    - 文件写入冲突：跨平台文件锁机制，支持并发写入
    - 文件损坏：原子写入技术，写入过程中断电也不会损坏已有数据
    - 非法操作：空内容、重复标记完成、删除不存在的ID等操作都有友好的错误提示
  - 完整的测试覆盖，所有功能都有对应的测试用例

## 许可证
MIT
