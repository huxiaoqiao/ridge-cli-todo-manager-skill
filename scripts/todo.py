#!/usr/bin/env python3
import os
import json
import argparse
from datetime import datetime
from pathlib import Path
import sys

# 兼容Windows的文件锁实现
try:
    import fcntl
    HAS_FCNTL = True
except ImportError:
    import msvcrt
    HAS_FCNTL = False

# 数据文件路径
DATA_FILE = Path.home() / ".todo_data.json"

class TodoManager:
    def __init__(self, data_file=DATA_FILE):
        self.data_file = Path(data_file)
        self.lock_file = self.data_file.with_suffix(".lock")
        self._init_data()
    
    def _init_data(self):
        """初始化数据文件，如果不存在则创建"""
        if not self.data_file.exists():
            self._write_data({"todos": []})
    
    def _read_data(self):
        """读取数据，加文件锁避免并发冲突"""
        with open(self.lock_file, 'w') as lockf:
            if HAS_FCNTL:
                fcntl.flock(lockf, fcntl.LOCK_SH)
            else:
                msvcrt.locking(lockf.fileno(), msvcrt.LK_RLCK, 1)
            try:
                if self.data_file.exists():
                    with open(self.data_file, 'r', encoding='utf-8') as f:
                        return json.load(f)
                return {"todos": []}
            finally:
                if HAS_FCNTL:
                    fcntl.flock(lockf, fcntl.LOCK_UN)
                else:
                    msvcrt.locking(lockf.fileno(), msvcrt.LK_UNLCK, 1)
    
    def _write_data(self, data):
        """写入数据，原子写入避免文件损坏，加排他锁"""
        with open(self.lock_file, 'w') as lockf:
            if HAS_FCNTL:
                fcntl.flock(lockf, fcntl.LOCK_EX)
            else:
                msvcrt.locking(lockf.fileno(), msvcrt.LK_LOCK, 1)
            try:
                # 原子写入：先写临时文件再rename
                temp_file = self.data_file.with_suffix(".tmp")
                with open(temp_file, 'w', encoding='utf-8') as f:
                    json.dump(data, f, ensure_ascii=False, indent=2)
                os.replace(temp_file, self.data_file)
            finally:
                if HAS_FCNTL:
                    fcntl.flock(lockf, fcntl.LOCK_UN)
                else:
                    msvcrt.locking(lockf.fileno(), msvcrt.LK_UNLCK, 1)
    
    def add(self, content, priority="medium", tags=None):
        """添加待办事项"""
        if not content.strip():
            raise ValueError("待办内容不能为空")
        
        data = self._read_data()
        todo_id = max([t["id"] for t in data["todos"]], default=0) + 1
        todo = {
            "id": todo_id,
            "content": content,
            "priority": priority,
            "tags": tags or [],
            "created_at": datetime.now().isoformat(),
            "completed_at": None,
            "completed": False
        }
        data["todos"].append(todo)
        self._write_data(data)
        return todo
    
    def list(self, show_all=False, show_completed=False):
        """列出待办事项"""
        data = self._read_data()
        todos = data["todos"]
        
        if not show_all:
            if show_completed:
                todos = [t for t in todos if t["completed"]]
            else:
                todos = [t for t in todos if not t["completed"]]
        
        # 按优先级排序：high > medium > low
        priority_order = {"high": 0, "medium": 1, "low": 2}
        todos.sort(key=lambda x: (priority_order.get(x["priority"], 99), x["created_at"]))
        return todos
    
    def complete(self, todo_id):
        """标记待办为完成"""
        data = self._read_data()
        for todo in data["todos"]:
            if todo["id"] == todo_id:
                if todo["completed"]:
                    raise ValueError(f"待办 {todo_id} 已经完成了")
                todo["completed"] = True
                todo["completed_at"] = datetime.now().isoformat()
                self._write_data(data)
                return todo
        raise ValueError(f"未找到ID为 {todo_id} 的待办事项")
    
    def delete(self, todo_id):
        """删除待办事项"""
        data = self._read_data()
        original_len = len(data["todos"])
        data["todos"] = [t for t in data["todos"] if t["id"] != todo_id]
        if len(data["todos"]) == original_len:
            raise ValueError(f"未找到ID为 {todo_id} 的待办事项")
        self._write_data(data)
        return True
    
    def search(self, keyword):
        """按关键词搜索待办"""
        if not keyword.strip():
            raise ValueError("搜索关键词不能为空")
        data = self._read_data()
        keyword = keyword.lower()
        results = [
            t for t in data["todos"]
            if keyword in t["content"].lower() or any(keyword in tag.lower() for tag in t["tags"])
        ]
        return results
    
    def export_markdown(self, date=None):
        """导出指定日期的待办为Markdown格式日报"""
        if date is None:
            date = datetime.now().strftime("%Y-%m-%d")
        
        data = self._read_data()
        # 筛选当天创建或完成的待办
        day_todos = []
        for todo in data["todos"]:
            created = todo["created_at"].startswith(date)
            completed = todo["completed_at"] and todo["completed_at"].startswith(date)
            if created or completed:
                day_todos.append(todo)
        
        md_content = f"# 待办日报 {date}\n\n"
        
        # 已完成部分
        completed = [t for t in day_todos if t["completed"]]
        if completed:
            md_content += "## ✅ 已完成\n"
            for t in completed:
                tags = f" `{'` `'.join(t['tags'])}`" if t["tags"] else ""
                md_content += f"- [x] {t['content']}{tags}\n"
            md_content += "\n"
        
        # 待完成部分
        pending = [t for t in day_todos if not t["completed"]]
        if pending:
            md_content += "## ⏳ 待完成\n"
            for t in pending:
                priority = {"high": "🔴", "medium": "🟡", "low": "🟢"}.get(t["priority"], "")
                tags = f" `{'` `'.join(t['tags'])}`" if t["tags"] else ""
                md_content += f"- [ ] {priority} {t['content']}{tags}\n"
        
        return md_content

def main():
    parser = argparse.ArgumentParser(description="命令行待办事项管理工具")
    subparsers = parser.add_subparsers(dest="command", required=True)
    
    # 添加待办
    add_parser = subparsers.add_parser("add", help="添加待办事项")
    add_parser.add_argument("content", help="待办内容")
    add_parser.add_argument("--priority", "-p", choices=["high", "medium", "low"], default="medium", help="优先级")
    add_parser.add_argument("--tag", "-t", action="append", help="标签，可多次使用")
    
    # 列出待办
    list_parser = subparsers.add_parser("list", help="列出待办事项")
    list_parser.add_argument("--all", "-a", action="store_true", help="显示所有待办（包括已完成）")
    list_parser.add_argument("--completed", "-c", action="store_true", help="只显示已完成的待办")
    
    # 标记完成
    complete_parser = subparsers.add_parser("complete", help="标记待办为完成")
    complete_parser.add_argument("id", type=int, help="待办ID")
    
    # 删除待办
    delete_parser = subparsers.add_parser("delete", help="删除待办事项")
    delete_parser.add_argument("id", type=int, help="待办ID")
    
    # 搜索待办
    search_parser = subparsers.add_parser("search", help="搜索待办事项")
    search_parser.add_argument("keyword", help="搜索关键词")
    
    # 导出Markdown
    export_parser = subparsers.add_parser("export", help="导出Markdown格式日报")
    export_parser.add_argument("--date", "-d", help="导出日期，格式YYYY-MM-DD，默认今天")
    export_parser.add_argument("--output", "-o", help="输出文件路径，默认打印到标准输出")
    
    args = parser.parse_args()
    manager = TodoManager()
    
    try:
        if args.command == "add":
            todo = manager.add(args.content, args.priority, args.tag)
            print(f"✅ 已添加待办 #{todo['id']}: {todo['content']}")
        
        elif args.command == "list":
            todos = manager.list(args.all, args.completed)
            if not todos:
                print("📋 没有找到待办事项")
                return
            
            print(f"📋 待办列表 (共{len(todos)}项):")
            print("-" * 50)
            for t in todos:
                status = "✅" if t["completed"] else "⬜"
                priority = {"high": "🔴", "medium": "🟡", "low": "🟢"}.get(t["priority"], "")
                tags = f" [{' '.join(t['tags'])}]" if t["tags"] else ""
                print(f"{status} #{t['id']} {priority} {t['content']}{tags}")
        
        elif args.command == "complete":
            todo = manager.complete(args.id)
            print(f"✅ 已标记待办 #{todo['id']} 为完成: {todo['content']}")
        
        elif args.command == "delete":
            manager.delete(args.id)
            print(f"🗑️  已删除待办 #{args.id}")
        
        elif args.command == "search":
            results = manager.search(args.keyword)
            if not results:
                print(f"🔍 没有找到包含关键词 '{args.keyword}' 的待办事项")
                return
            
            print(f"🔍 搜索结果 (共{len(results)}项):")
            print("-" * 50)
            for t in results:
                status = "✅" if t["completed"] else "⬜"
                print(f"{status} #{t['id']} {t['content']}")
        
        elif args.command == "export":
            md = manager.export_markdown(args.date)
            if args.output:
                with open(args.output, 'w', encoding='utf-8') as f:
                    f.write(md)
                print(f"📝 已导出日报到 {args.output}")
            else:
                print(md)
    
    except ValueError as e:
        print(f"❌ 错误: {e}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"❌ 未知错误: {e}", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()
