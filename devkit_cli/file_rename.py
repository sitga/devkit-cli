"""
文件操作模块 - 批量文件重命名，支持自定义前缀、自动编号
"""

import os
import typer
from typing import Optional, List
from rich.console import Console
from rich.table import Table
from rich import box
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn, TaskProgressColumn
from rich.prompt import Confirm, Prompt

# 初始化控制台
console = Console()
file_app = typer.Typer(help="📁 批量文件重命名")

def is_valid_directory(path: str) -> bool:
    """检查路径是否为有效目录"""
    return os.path.isdir(path)

def get_file_list(directory: str, extensions: Optional[List[str]] = None) -> List[str]:
    """
    获取目录中的文件列表
    
    Args:
        directory: 目标目录
        extensions: 文件扩展名过滤列表（如 ['.txt', '.jpg']）
        
    Returns:
        文件名列表（仅文件，排除子目录）
    """
    files = []
    for f in os.listdir(directory):
        file_path = os.path.join(directory, f)
        if os.path.isfile(file_path):
            if extensions:
                file_ext = os.path.splitext(f)[1].lower()
                if file_ext in extensions:
                    files.append(f)
            else:
                files.append(f)
    return files

@file_app.command("rename")
def batch_rename(
    directory: str = typer.Argument(".", help="目标目录路径，默认为当前目录"),
    prefix: str = typer.Option(..., "--prefix", "-p", help="文件名前缀"),
    start_number: int = typer.Option(1, "--start", "-s", min=1, help="起始编号，默认为 1"),
    digits: int = typer.Option(3, "--digits", "-d", min=1, max=10, help="编号位数，默认为 3"),
    extension: Optional[List[str]] = typer.Option(
        None, "--ext", "-e", help="指定文件扩展名（可多次使用，如 -e .txt -e .jpg）"
    ),
    recursive: bool = typer.Option(False, "--recursive", "-r", help="递归处理子目录（暂不支持）"),
    dry_run: bool = typer.Option(False, "--dry-run", "-n", help="预览重命名结果，不实际执行"),
    yes: bool = typer.Option(False, "--yes", "-y", help="跳过确认提示"),
) -> None:
    """
    📝 批量文件重命名，支持自定义前缀、自动编号
    
    示例：
    $ devkit-cli file rename --prefix vacation_ --digits 4 --ext .jpg
    $ devkit-cli file rename ./photos --prefix img_ --start 100
    $ devkit-cli file rename --prefix test_ --dry-run
    """
    # 验证目录
    if not is_valid_directory(directory):
        console.print(f"[bold red]❌ 错误：目录 '{directory}' 不存在或无效[/bold red]")
        raise typer.Exit(code=1)

    # 规范化扩展名（转换为小写）
    if extension:
        extension = [ext.lower() if ext.startswith(".") else f".{ext.lower()}" for ext in extension]

    # 获取文件列表
    files = get_file_list(directory, extension)
    
    if not files:
        if extension:
            console.print(f"[bold yellow]⚠️  在目录 '{directory}' 中没有找到指定扩展名的文件[/bold yellow]")
        else:
            console.print(f"[bold yellow]⚠️  在目录 '{directory}' 中没有找到任何文件[/bold yellow]")
        raise typer.Exit(code=0)

    # 按名称排序
    files.sort()

    # 显示预览表格
    console.print(f"\n[bold magenta]📍 目录:[/bold magenta] {os.path.abspath(directory)}")
    console.print(f"[bold magenta]📦 找到文件数:[/bold magenta] {len(files)}\n")

    preview_table = Table(
        title="[bold blue]🔍 重命名预览[/bold blue]",
        box=box.ROUNDED,
        show_header=True,
        header_style="bold cyan",
        title_justify="left",
    )
    preview_table.add_column("#", style="dim", width=4)
    preview_table.add_column("原文件名", style="yellow")
    preview_table.add_column("→", style="magenta", width=3)
    preview_table.add_column("新文件名", style="green")

    rename_map = []  # 存储 (原文件名, 新文件名) 对
    for idx, filename in enumerate(files, start=start_number):
        file_name, file_ext = os.path.splitext(filename)
        new_filename = f"{prefix}{str(idx).zfill(digits)}{file_ext}"
        rename_map.append((filename, new_filename))
        preview_table.add_row(str(idx - start_number + 1), filename, "→", new_filename)

    console.print(preview_table)

    # 如果是预览模式，在此结束
    if dry_run:
        console.print("\n[bold cyan]ℹ️  预览模式，未执行实际重命名操作[/bold cyan]\n")
        return

    # 确认操作
    if not yes:
        confirm = Confirm.ask(
            f"\n[bold yellow]⚠️  即将重命名 {len(files)} 个文件，是否继续？[/bold yellow]",
            default=False,
        )
        if not confirm:
            console.print("[bold cyan]ℹ️  操作已取消[/bold cyan]")
            raise typer.Exit(code=0)

    # 执行重命名
    success_count = 0
    error_count = 0

    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        BarColumn(),
        TaskProgressColumn(),
        console=console,
    ) as progress:
        task = progress.add_task("[cyan]正在重命名文件...", total=len(rename_map))

        for old_name, new_name in rename_map:
            old_path = os.path.join(directory, old_name)
            new_path = os.path.join(directory, new_name)

            try:
                # 检查新文件名是否已存在
                if os.path.exists(new_path):
                    console.print(f"[bold red]❌ 冲突：[/bold red] '{new_name}' 已存在，跳过 '{old_name}'")
                    error_count += 1
                else:
                    os.rename(old_path, new_path)
                    success_count += 1
            except Exception as e:
                console.print(f"[bold red]❌ 重命名失败 '{old_name}': {str(e)}[/bold red]")
                error_count += 1

            progress.advance(task)

    # 显示结果摘要
    console.print("\n[bold magenta]════════════════════════════════════════[/bold magenta]")
    console.print(f"[bold green]✅ 成功:[/bold green] {success_count} 个文件")
    console.print(f"[bold red]❌ 失败:[/bold red] {error_count} 个文件")
    console.print("[bold magenta]════════════════════════════════════════[/bold magenta]\n")

@file_app.command("list")
def list_files(
    directory: str = typer.Argument(".", help="目标目录路径，默认为当前目录"),
    extension: Optional[List[str]] = typer.Option(
        None, "--ext", "-e", help="指定文件扩展名过滤"
    ),
) -> None:
    """
    📋 列出目录中的文件，用于预览筛选结果
    
    示例：
    $ devkit-cli file list
    $ devkit-cli file list ./photos --ext .jpg
    """
    if not is_valid_directory(directory):
        console.print(f"[bold red]❌ 错误：目录 '{directory}' 不存在或无效[/bold red]")
        raise typer.Exit(code=1)

    if extension:
        extension = [ext.lower() if ext.startswith(".") else f".{ext.lower()}" for ext in extension]

    files = get_file_list(directory, extension)
    files.sort()

    if not files:
        console.print(f"[bold yellow]⚠️  目录 '{directory}' 为空或没有匹配的文件[/bold yellow]")
        return

    console.print(f"\n[bold magenta]📍 目录:[/bold magenta] {os.path.abspath(directory)}")
    console.print(f"[bold magenta]📦 文件数:[/bold magenta] {len(files)}\n")

    file_table = Table(box=box.ROUNDED, show_header=True, header_style="bold cyan")
    file_table.add_column("#", style="dim", width=4)
    file_table.add_column("文件名", style="green")
    file_table.add_column("大小", style="yellow", justify="right")

    for idx, filename in enumerate(files, 1):
        file_path = os.path.join(directory, filename)
        size = os.path.getsize(file_path)
        # 格式化大小
        if size < 1024:
            size_str = f"{size} B"
        elif size < 1024 * 1024:
            size_str = f"{size / 1024:.1f} KB"
        elif size < 1024 * 1024 * 1024:
            size_str = f"{size / (1024 * 1024):.1f} MB"
        else:
            size_str = f"{size / (1024 * 1024 * 1024):.1f} GB"

        file_table.add_row(str(idx), filename, size_str)

    console.print(file_table)
    console.print()

@file_app.callback()
def file_callback() -> None:
    """📁 批量文件重命名，支持自定义前缀、自动编号"""
    pass
