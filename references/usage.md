# 使用技巧与最佳实践

## 飞书集成技巧

### 一键导出日报到飞书
可以结合系统剪贴板工具，快速粘贴到飞书：

**Linux:**
```bash
python scripts/todo.py export | xclip -selection clipboard
```

**macOS:**
```bash
python scripts/todo.py export | pbcopy
```

**Windows (Git Bash):**
```bash
python scripts/todo.py export | clip
```

然后直接在飞书输入框粘贴即可，Markdown格式完美适配。

## Shell 别名配置

为了更方便使用，可以在 `.bashrc`、`.zshrc` 或者 PowerShell 配置文件中添加别名：

**Bash/Zsh:**
```bash
alias t='python /path/to/ridge-cli-todo-manager-skill/scripts/todo.py'
alias ta='t add'
alias tl='t list'
alias tc='t complete'
alias td='t delete'
alias ts='t search'
alias te='t export'
```

**PowerShell:**
```powershell
function t { python C:\path\to\ridge-cli-todo-manager-skill\scripts\todo.py $args }
function ta { t add $args }
function tl { t list }
function tc { t complete $args }
function td { t delete $args }
function ts { t search $args }
function te { t export $args }
```

这样就可以用很短的命令操作了：
```bash
ta "完成代码评审" -p high -t 工作
tl
tc 1
te -o today.md
```

## 多设备同步

如果需要在多台设备之间同步待办数据，可以将数据文件放到云盘目录（比如Dropbox、OneDrive、飞书云盘），然后创建软链接：

**Linux/macOS:**
```bash
mv ~/.todo_data.json ~/OneDrive/
ln -s ~/OneDrive/.todo_data.json ~/.todo_data.json
```

**Windows (管理员模式):**
```powershell
move %USERPROFILE%\.todo_data.json %USERPROFILE%\OneDrive\
mklink %USERPROFILE%\.todo_data.json %USERPROFILE%\OneDrive\.todo_data.json
```

## 快捷键建议

可以在你的终端模拟器中配置快捷键，比如：
- `Ctrl+Alt+T` 打开待办列表
- `Ctrl+Alt+A` 快速添加待办
- `Ctrl+Alt+E` 导出今日日报

## 常见问题

### Q: 数据文件损坏了怎么办？
A: 工具采用原子写入技术，几乎不会出现损坏。如果真的出现问题，可以检查同目录下的 `.todo_data.tmp` 文件，这是上次写入的临时备份。

### Q: 可以自定义数据文件路径吗？
A: 可以，修改 `scripts/todo.py` 中的 `DATA_FILE` 变量即可，或者在初始化 `TodoManager` 类的时候传入自定义路径。

### Q: 支持多人协作吗？
A: 目前版本是单用户设计，数据存在本地。如果需要多人协作，可以将数据文件放到共享目录，工具的跨平台文件锁机制可以支持少量并发操作。
