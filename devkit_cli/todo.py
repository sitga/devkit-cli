"""
任务管理模块 - 本地任务管理，支持添加、查看、标记完成、删除
"""

import os
import json
import typer
from typing import Optional, List
from datetime import datetime
from rich.console import Console
from rich.table import Table
from rich import box
from rich.prompt import Prompt, Confirm, IntPrompt

# 初始化控制台
console = Console()
todo_app = typer.Typer(help="✅ 本地任务管理")

# 数据存储文件路径
TODO_FILE = os.path.join(os.path.expanduser("~"), ".devkit_todo.json")

class TodoItem:
    """任务项数据类"""
    def __init__(
        self,
        id: int,
        title: str,
        description: str = "",
        completed: bool = False,
        created_at: str = None,
        completed_at: str = None,
        priority: str = "medium",
    ):
        self.id = id
        self.title = title
        self.description = description
        self.completed = completed
        self.created_at = created_at or datetime.now().isoformat()
        self.completed_at = completed_at
        self.priority = priority  # high, medium, low

    def to_dict(self) -> dict:
        """转换为字典用于JSON存储"""
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "completed": self.completed,
            "created_at": self.created_at,
            "completed_at": self.completed_at,
            "priority": self.priority,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "TodoItem":
        """从字典创建任务项"""
        return cls(**data)

class TodoManager:
    """任务管理器"""
    def __init__(self):
        self.items: List[TodoItem] = []
        self.next_id: int = 1
        self.load()

    def load(self) -> None:
        """从文件加载任务数据"""
        if os.path.exists(TODO_FILE):
            try:
                with open(TODO_FILE, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    self.items = [TodoItem.from_dict(item) for item in data.get("items", [])]
                    self.next_id = data.get("next_id", 1)
            except json.JSONDecodeError:
                console.print(f"[bold yellow]⚠️  任务文件损坏，将创建新文件[/bold yellow]")
                self.items = []
                self.next_id = 1
            except Exception as e:
                console.print(f"[bold red]❌ 加载任务失败: {str(e)}[/bold red]")
        else:
            # 文件不存在，初始化空列表
            self.items = []
            self.next_id = 1

    def save(self) -> None:
        """保存任务数据到文件"""
        try:
            data = {
                "next_id": self.next_id,
                "items": [item.to_dict() for item in self.items],
            }
            with open(TODO_FILE, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        except Exception as e:
            console.print(f"[bold red]❌ 保存任务失败: {str(e)}[/bold red]")

    def add(self, title: str, description: str = "", priority: str = "medium") -> TodoItem:
        """添加新任务"""
        item = TodoItem(
            id=self.next_id,
            title=title,
            description=description,
            priority=priority,
        )
        self.items.append(item)
        self.next_id += 1
        self.save()
        return item

    def get(self, item_id: int) -> Optional[TodoItem]:
        """根据ID获取任务"""
        for item in self.items:
            if item.id == item_id:
                return item
        return None

    def mark_complete(self, item_id: int) -> bool:
        """标记任务完成"""
        item = self.get(item_id)
        if item:
            item.completed = True
            item.completed_at = datetime.now().isoformat()
            self.save()
            return True
        return False

    def mark_incomplete(self, item_id: int) -> bool:
        """标记任务未完成"""
        item = self.get(item_id)
        if item:
            item.completed = False
            item.completed_at = None
            self.save()
            return True
        return False

    def delete(self, item_id: int) -> bool:
        """删除任务"""
        item = self.get(item_id)
        if item:
            self.items.remove(item)
            self.save()
            return True
        return False

    def clear_completed(self) -> int:
        """清除所有已完成的任务"""
        count = len([item for item in self.items if item.completed])
        self.items = [item for item in self.items if not item.completed]
        self.save()
        return count

    def get_all(self, include_completed: bool = True) -> List[TodoItem]:
        """获取所有任务"""
        if include_completed:
            return self.items
        return [item for item in self.items if not item.completed]

# 初始化任务管理器
todo_manager = TodoManager()

def get_priority_style(priority: str) -> str:
    """获取优先级对应的样式"""
    styles = {
        "high": "[bold red]🔴 高[/bold red]",
        "medium": "[bold yellow]🟡 中[/bold yellow]",
        "low": "[bold green]🟢 低[/bold green]",
    }
    return styles.get(priority.lower(), f"⚪ {priority}")

def format_datetime(iso_str: str) -> str:
    """格式化ISO时间字符串"""
    if not iso_str:
        return "-"
    try:
        dt = datetime.fromisoformat(iso_str)
        return dt.strftime("%Y-%m-%d %H:%M")
    except:
        return iso_str

@todo_app.command("add")
def add_task(
    title: str = typer.Argument(..., help="任务标题"),
    description: str = typer.Option("", "--desc", "-d", help="任务描述"),
    priority: str = typer.Option(
        "medium", "--priority", "-p", help="优先级 (high, medium, low)"
    ),
) -> None:
    """
    ➕ 添加新任务
    
    示例：
    $ devkit-cli todo add "完成项目文档"
    $ devkit-cli todo add "代码审查" --desc "审查张三的PR" --priority high
    """
    # 验证优先级
    priority = priority.lower()
    if priority not in ["high", "medium", "low"]:
        console.print(f"[bold red]❌ 无效的优先级 '{priority}'，请使用: high, medium, low[/bold red]")
        raise typer.Exit(code=1)

    item = todo_manager.add(title, description, priority)
    
    console.print(f"\n[bold green]✅ 任务已添加[/bold green]")
    console.print(f"[cyan]ID:[/cyan] {item.id}")
    console.print(f"[cyan]标题:[/cyan] {item.title}")
    console.print(f"[cyan]描述:[/cyan] {item.description or '-'}")
    console.print(f"[cyan]优先级:[/cyan] {get_priority_style(item.priority)}")
    console.print()

@todo_app.command("list")
def list_tasks(
    all: bool = typer.Option(False, "--all", "-a", help="显示所有任务（包括已完成）"),
    priority: Optional[str] = typer.Option(
        None, "--priority", "-p", help="按优先级过滤 (high, medium, low)"
    ),
) -> None:
    """
    📋 列出所有任务
    
    示例：
    $ devkit-cli todo list
    $ devkit-cli todo list --all
    $ devkit-cli todo list --priority high
    """
    items = todo_manager.get_all(include_completed=all)
    
    # 按优先级过滤
    if priority:
        priority = priority.lower()
        items = [item for item in items if item.priority == priority]

    if not items:
        console.print("\n[bold yellow]📭 没有任务[/bold yellow]\n")
        return

    # 统计信息
    total = len(items)
    completed = len([item for item in items if item.completed])
    pending = total - completed

    console.print(f"\n[bold magenta]📊 统计:[/bold magenta] 共 {total} 个任务 "
                  f"([bold green]{completed} 已完成[/bold green], "
                  f"[bold yellow]{pending} 进行中[/bold yellow])\n")

    # 创建表格
    table = Table(box=box.ROUNDED, show_header=True, header_style="bold cyan")
    table.add_column("ID", style="dim", width=4)
    table.add_column("状态", style="bold", width=6)
    table.add_column("优先级", width=8)
    table.add_column("标题", style="green")
    table.add_column("描述", style="yellow")
    table.add_column("创建时间", style="cyan", width=16)

    for item in items:
        status = "✅" if item.completed else "🔄"
        if item.completed:
            display_title = f"[strike]{item.title}[/strike]"
        else:
            display_title = item.title
        
        table.add_row(
            str(item.id),
            status,
            get_priority_style(item.priority),
            display_title,
            item.description or "-",
            format_datetime(item.created_at),
        )

    console.print(table)
    console.print()

@todo_app.command("show")
def show_task(
    task_id: int = typer.Argument(..., help="任务ID"),
) -> None:
    """
    🔍 查看任务详情
    
    示例：
    $ devkit-cli todo show 1
    """
    item = todo_manager.get(task_id)
    if not item:
        console.print(f"[bold red]❌ 未找到ID为 {task_id} 的任务[/bold red]")
        raise typer.Exit(code=1)

    console.print(f"\n[bold magenta]════════════════════════════════════════[/bold magenta]")
    console.print(f"[bold cyan]📋 任务详情[/bold cyan]")
    console.print(f"[bold magenta]════════════════════════════════════════[/bold magenta]")
    console.print(f"[cyan]ID:[/cyan] {item.id}")
    console.print(f"[cyan]状态:[/cyan] {'✅ 已完成' if item.completed else '🔄 进行中'}")
    console.print(f"[cyan]标题:[/cyan] {item.title}")
    console.print(f"[cyan]描述:[/cyan] {item.description or '-'}")
    console.print(f"[cyan]优先级:[/cyan] {get_priority_style(item.priority)}")
    console.print(f"[cyan]创建时间:[/cyan] {format_datetime(item.created_at)}")
    if item.completed and item.completed_at:
        console.print(f"[cyan]完成时间:[/cyan] {format_datetime(item.completed_at)}")
    console.print("[bold magenta]════════════════════════════════════════[/bold magenta]\n")

@todo_app.command("done")
def mark_done(
    task_id: int = typer.Argument(..., help="任务ID"),
) -> None:
    """
    ✅ 标记任务为完成
    
    示例：
    $ devkit-cli todo done 1
    """
    if todo_manager.mark_complete(task_id):
        console.print(f"[bold green]✅ 任务 {task_id} 已标记为完成[/bold green]\n")
    else:
        console.print(f"[bold red]❌ 未找到ID为 {task_id} 的任务[/bold red]")
        raise typer.Exit(code=1)

@todo_app.command("undone")
def mark_undone(
    task_id: int = typer.Argument(..., help="任务ID"),
) -> None:
    """
    🔄 标记任务为未完成
    
    示例：
    $ devkit-cli todo undone 1
    """
    if todo_manager.mark_incomplete(task_id):
        console.print(f"[bold yellow]🔄 任务 {task_id} 已标记为未完成[/bold yellow]\n")
    else:
        console.print(f"[bold red]❌ 未找到ID为 {task_id} 的任务[/bold red]")
        raise typer.Exit(code=1)

@todo_app.command("delete")
def delete_task(
    task_id: int = typer.Argument(..., help="任务ID"),
    yes: bool = typer.Option(False, "--yes", "-y", help="跳过确认提示"),
) -> None:
    """
    🗑️  删除任务
    
    示例：
    $ devkit-cli todo delete 1
    $ devkit-cli todo delete 1 --yes
    """
    item = todo_manager.get(task_id)
    if not item:
        console.print(f"[bold red]❌ 未找到ID为 {task_id} 的任务[/bold red]")
        raise typer.Exit(code=1)

    if not yes:
        confirm = Confirm.ask(
            f"[bold yellow]⚠️  确定要删除任务 {task_id}: '{item.title}' 吗？[/bold yellow]",
            default=False,
        )
        if not confirm:
            console.print("[bold cyan]ℹ️  操作已取消[/bold cyan]\n")
            return

    if todo_manager.delete(task_id):
        console.print(f"[bold green]🗑️  任务 {task_id} 已删除[/bold green]\n")
    else:
        console.print(f"[bold red]❌ 删除任务 {task_id} 失败[/bold red]")
        raise typer.Exit(code=1)

@todo_app.command("clear")
def clear_completed(
    yes: bool = typer.Option(False, "--yes", "-y", help="跳过确认提示"),
) -> None:
    """
    🧹 清除所有已完成的任务
    
    示例：
    $ devkit-cli todo clear
    $ devkit-cli todo clear --yes
    """
    completed_items = [item for item in todo_manager.items if item.completed]
    if not completed_items:
        console.print("\n[bold yellow]📭 没有已完成的任务需要清除[/bold yellow]\n")
        return

    if not yes:
        confirm = Confirm.ask(
            f"[bold yellow]⚠️  确定要清除 {len(completed_items)} 个已完成的任务吗？[/bold yellow]",
            default=False,
        )
        if not confirm:
            console.print("[bold cyan]ℹ️  操作已取消[/bold cyan]\n")
            return

    count = todo_manager.clear_completed()
    console.print(f"[bold green]🧹 已清除 {count} 个已完成的任务[/bold green]\n")

@todo_app.callback()
def todo_callback() -> None:
    """✅ 本地任务管理，支持添加、查看、标记完成、删除"""
    pass
