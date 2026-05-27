#!/usr/bin/env python3
import os
import json
import tempfile
from pathlib import Path
import pytest
from datetime import datetime, timedelta

# 导入待办管理类
import sys
sys.path.insert(0, str(Path(__file__).parent.parent / "scripts"))
from todo import TodoManager

@pytest.fixture
def temp_data_file():
    """创建临时数据文件用于测试"""
    with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
        json.dump({"todos": []}, f)
        temp_path = Path(f.name)
    yield temp_path
    # 清理
    if temp_path.exists():
        os.unlink(temp_path)
    lock_file = temp_path.with_suffix(".lock")
    if lock_file.exists():
        os.unlink(lock_file)
    tmp_file = temp_path.with_suffix(".tmp")
    if tmp_file.exists():
        os.unlink(tmp_file)

@pytest.fixture
def manager(temp_data_file):
    """创建测试用的TodoManager实例"""
    return TodoManager(temp_data_file)

def test_init_data(temp_data_file):
    """测试初始化数据文件"""
    # 删除文件，测试自动创建
    os.unlink(temp_data_file)
    manager = TodoManager(temp_data_file)
    assert temp_data_file.exists()
    data = json.loads(temp_data_file.read_text(encoding='utf-8'))
    assert data == {"todos": []}

def test_add_todo(manager):
    """测试添加待办"""
    todo = manager.add("测试待办内容", "high", ["工作", "测试"])
    assert todo["id"] == 1
    assert todo["content"] == "测试待办内容"
    assert todo["priority"] == "high"
    assert todo["tags"] == ["工作", "测试"]
    assert todo["completed"] is False
    assert todo["completed_at"] is None
    assert "created_at" in todo
    
    # 测试添加第二个待办，ID自增
    todo2 = manager.add("第二个待办")
    assert todo2["id"] == 2

def test_add_empty_content(manager):
    """测试添加空内容的待办，应该报错"""
    with pytest.raises(ValueError, match="待办内容不能为空"):
        manager.add("")
    with pytest.raises(ValueError, match="待办内容不能为空"):
        manager.add("   ")

def test_add_special_characters(manager):
    """测试添加包含特殊字符、emoji、中文的待办"""
    content = "测试特殊字符：!@#$%^&*()_+ 中文 😊 换行\n测试"
    todo = manager.add(content)
    assert todo["content"] == content
    # 读取回来验证
    todos = manager.list()
    assert len(todos) == 1
    assert todos[0]["content"] == content

def test_list_todos(manager):
    """测试列出待办"""
    # 空列表测试
    todos = manager.list()
    assert todos == []
    
    # 添加几个待办
    manager.add("低优先级待办", "low")
    manager.add("高优先级待办", "high")
    manager.add("中优先级待办", "medium")
    
    # 测试默认只显示未完成的
    todos = manager.list()
    assert len(todos) == 3
    # 应该按优先级排序：high > medium > low
    assert todos[0]["priority"] == "high"
    assert todos[1]["priority"] == "medium"
    assert todos[2]["priority"] == "low"
    
    # 标记一个完成
    manager.complete(2)
    todos = manager.list()
    assert len(todos) == 2  # 只显示未完成的
    todos = manager.list(show_completed=True)
    assert len(todos) == 1  # 只显示已完成的
    assert todos[0]["id"] == 2
    todos = manager.list(show_all=True)
    assert len(todos) == 3  # 显示所有

def test_complete_todo(manager):
    """测试标记待办完成"""
    todo = manager.add("测试待办")
    assert todo["completed"] is False
    
    completed = manager.complete(todo["id"])
    assert completed["completed"] is True
    assert completed["completed_at"] is not None
    
    # 重复标记完成应该报错
    with pytest.raises(ValueError, match="已经完成了"):
        manager.complete(todo["id"])
    
    # 标记不存在的ID应该报错
    with pytest.raises(ValueError, match="未找到ID为"):
        manager.complete(999)

def test_delete_todo(manager):
    """测试删除待办"""
    todo = manager.add("测试待办")
    assert len(manager.list()) == 1
    
    manager.delete(todo["id"])
    assert len(manager.list()) == 0
    
    # 删除不存在的ID应该报错
    with pytest.raises(ValueError, match="未找到ID为"):
        manager.delete(999)

def test_search_todo(manager):
    """测试搜索待办"""
    manager.add("写项目文档", tags=["工作", "文档"])
    manager.add("买牛奶", tags=["生活", "购物"])
    manager.add("写测试用例", tags=["工作", "测试"])
    
    # 搜索内容关键词
    results = manager.search("写")
    assert len(results) == 2
    assert results[0]["content"] == "写项目文档"
    assert results[1]["content"] == "写测试用例"
    
    # 搜索标签关键词
    results = manager.search("购物")
    assert len(results) == 1
    assert results[0]["content"] == "买牛奶"
    
    # 搜索不存在的关键词
    results = manager.search("不存在的关键词")
    assert len(results) == 0
    
    # 空关键词应该报错
    with pytest.raises(ValueError, match="搜索关键词不能为空"):
        manager.search("")
    with pytest.raises(ValueError, match="搜索关键词不能为空"):
        manager.search("   ")

def test_export_markdown(manager):
    """测试导出Markdown日报"""
    today = datetime.now().strftime("%Y-%m-%d")
    yesterday = (datetime.now() - timedelta(days=1)).strftime("%Y-%m-%d")
    
    # 添加今天的待办
    todo1 = manager.add("今天的待办1", "high", ["工作"])
    todo2 = manager.add("今天的待办2", "medium", ["生活"])
    manager.complete(todo1["id"])
    
    # 添加昨天的待办
    todo3 = manager.add("昨天的待办", "low", ["其他"])
    # 修改创建时间为昨天
    data = json.loads(Path(manager.data_file).read_text(encoding='utf-8'))
    for t in data["todos"]:
        if t["id"] == todo3["id"]:
            t["created_at"] = f"{yesterday}T10:00:00"
    Path(manager.data_file).write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding='utf-8')
    
    # 导出今天的日报
    md = manager.export_markdown(today)
    assert "# 待办日报 " + today in md
    assert "## ✅ 已完成" in md
    assert "- [x] 今天的待办1" in md
    assert "`工作`" in md
    assert "## ⏳ 待完成" in md
    assert "🟡 今天的待办2" in md
    assert "`生活`" in md
    # 昨天的待办不应该出现
    assert "昨天的待办" not in md
    
    # 导出昨天的日报
    md_yesterday = manager.export_markdown(yesterday)
    assert "昨天的待办" in md_yesterday
    assert "今天的待办1" not in md_yesterday

def test_file_write_conflict(manager):
    """测试并发写入不会导致文件损坏"""
    # 模拟多次写入
    for i in range(10):
        manager.add(f"待办{i}")
    # 验证数据完整
    todos = manager.list()
    assert len(todos) == 10
    for i in range(10):
        assert any(t["content"] == f"待办{i}" for t in todos)
