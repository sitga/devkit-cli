"""
devkit-cli - 开发者工具集命令行工具

功能模块：
1. info - 查看本机系统信息
2. file - 批量文件重命名
3. todo - 本地任务管理
"""

import typer
from rich.console import Console
from typing import Optional

# 初始化控制台
console = Console()
app = typer.Typer(
    name="devkit-cli",
    help="开发者工具集命令行工具",
    add_completion=False,
    rich_markup_mode="rich",
)

# 导入子命令模块
from .info import info_app
from .file_rename import file_app
from .todo import todo_app

# 注册子命令
app.add_typer(info_app, name="info", help="📊 查看本机系统信息")
app.add_typer(file_app, name="file", help="📁 批量文件重命名")
app.add_typer(todo_app, name="todo", help="✅ 本地任务管理")

# 版本信息
__version__ = "1.0.0"

def version_callback(value: bool) -> None:
    """显示版本信息"""
    if value:
        console.print(f"[bold green]devkit-cli[/bold green] version: [cyan]{__version__}[/cyan]")
        raise typer.Exit()

@app.callback(invoke_without_command=True)
def main(
    ctx: typer.Context,
    version: Optional[bool] = typer.Option(
        None, "--version", "-v", callback=version_callback, is_eager=True, help="显示版本信息"
    ),
) -> None:
    """
    [bold green]devkit-cli[/bold green] - 开发者工具集命令行工具

    使用示例：
    $ devkit-cli info
    $ devkit-cli file rename --prefix test_
    $ devkit-cli todo add "完成项目文档"
    """
    if ctx.invoked_subcommand is None:
        console.print("[bold yellow]⚠️  请指定一个子命令[/bold yellow]")
        console.print("使用 --help 查看帮助信息")
        console.print("\n可用子命令：")
        console.print("  [cyan]info[/cyan]   📊 查看本机系统信息")
        console.print("  [cyan]file[/cyan]   📁 批量文件重命名")
        console.print("  [cyan]todo[/cyan]   ✅ 本地任务管理")

if __name__ == "__main__":
    app()
