"""
系统信息模块 - 查看本机系统信息（CPU、内存、磁盘、系统版本）
"""

import typer
import platform
import psutil
from rich.console import Console
from rich.table import Table
from rich import box

# 初始化控制台
console = Console()
info_app = typer.Typer(help="📊 查看本机系统信息")

def get_size(bytes: int, suffix: str = "B") -> str:
    """
    转换字节数为易读格式
    
    Args:
        bytes: 字节数
        suffix: 单位后缀
        
    Returns:
        格式化后的大小字符串
    """
    factor = 1024
    for unit in ["", "K", "M", "G", "T", "P"]:
        if bytes < factor:
            return f"{bytes:.2f} {unit}{suffix}"
        bytes /= factor
    return f"{bytes:.2f} Y{suffix}"

@info_app.command("show")
def show_info() -> None:
    """
    📊 显示本机系统信息（CPU、内存、磁盘、系统版本）
    """
    # 创建主标题
    console.print("\n[bold magenta]╔════════════════════════════════════════════════════════════╗[/bold magenta]")
    console.print("[bold magenta]║[/bold magenta]               [bold cyan]🖥️  系统信息概览[/bold cyan]                          [bold magenta]║[/bold magenta]")
    console.print("[bold magenta]╚════════════════════════════════════════════════════════════╝[/bold magenta]\n")

    # 1. 系统信息表格
    sys_table = Table(
        title="[bold blue]📋 基本信息[/bold blue]",
        box=box.ROUNDED,
        show_header=True,
        header_style="bold cyan",
        title_justify="left",
    )
    sys_table.add_column("项目", style="bold green", width=12)
    sys_table.add_column("信息", style="yellow")

    uname = platform.uname()
    sys_table.add_row("系统", uname.system)
    sys_table.add_row("版本", platform.version())
    sys_table.add_row("发行版", platform.platform())
    sys_table.add_row("架构", uname.machine)
    sys_table.add_row("主机名", uname.node)
    console.print(sys_table)
    console.print()

    # 2. CPU信息表格
    cpu_table = Table(
        title="[bold blue]⚡ CPU信息[/bold blue]",
        box=box.ROUNDED,
        show_header=True,
        header_style="bold cyan",
        title_justify="left",
    )
    cpu_table.add_column("项目", style="bold green", width=15)
    cpu_table.add_column("信息", style="yellow")

    cpu_freq = psutil.cpu_freq()
    cpu_table.add_row("物理核心数", str(psutil.cpu_count(logical=False)))
    cpu_table.add_row("逻辑核心数", str(psutil.cpu_count(logical=True)))
    cpu_table.add_row("当前频率", f"{cpu_freq.current:.2f} MHz")
    cpu_table.add_row("CPU使用率", f"{psutil.cpu_percent(interval=0.5)}%")
    
    # 每个核心的使用率
    per_cpu = psutil.cpu_percent(percpu=True, interval=0.5)
    cpu_usage_str = ", ".join([f"Core{i}: {u}%" for i, u in enumerate(per_cpu)])
    cpu_table.add_row("各核心使用率", cpu_usage_str)
    console.print(cpu_table)
    console.print()

    # 3. 内存信息表格
    mem_table = Table(
        title="[bold blue]🧠 内存信息[/bold blue]",
        box=box.ROUNDED,
        show_header=True,
        header_style="bold cyan",
        title_justify="left",
    )
    mem_table.add_column("项目", style="bold green", width=12)
    mem_table.add_column("总量", style="cyan")
    mem_table.add_column("已用", style="yellow")
    mem_table.add_column("可用", style="green")
    mem_table.add_column("使用率", style="magenta")

    svmem = psutil.virtual_memory()
    mem_table.add_row(
        "物理内存",
        get_size(svmem.total),
        get_size(svmem.used),
        get_size(svmem.available),
        f"{svmem.percent}%",
    )

    # 交换内存
    swap = psutil.swap_memory()
    mem_table.add_row(
        "交换内存",
        get_size(swap.total),
        get_size(swap.used),
        get_size(swap.free),
        f"{swap.percent}%",
    )
    console.print(mem_table)
    console.print()

    # 4. 磁盘信息表格
    disk_table = Table(
        title="[bold blue]💾 磁盘信息[/bold blue]",
        box=box.ROUNDED,
        show_header=True,
        header_style="bold cyan",
        title_justify="left",
    )
    disk_table.add_column("设备", style="bold green", width=10)
    disk_table.add_column("挂载点", style="cyan")
    disk_table.add_column("文件系统", style="yellow")
    disk_table.add_column("总量", style="blue")
    disk_table.add_column("已用", style="magenta")
    disk_table.add_column("可用", style="green")
    disk_table.add_column("使用率", style="red")

    partitions = psutil.disk_partitions()
    for partition in partitions:
        try:
            usage = psutil.disk_usage(partition.mountpoint)
            disk_table.add_row(
                partition.device,
                partition.mountpoint,
                partition.fstype,
                get_size(usage.total),
                get_size(usage.used),
                get_size(usage.free),
                f"{usage.percent}%",
            )
        except PermissionError:
            continue
    console.print(disk_table)
    console.print()

    # 5. 网络信息
    net_table = Table(
        title="[bold blue]🌐 网络接口[/bold blue]",
        box=box.ROUNDED,
        show_header=True,
        header_style="bold cyan",
        title_justify="left",
    )
    net_table.add_column("接口", style="bold green", width=10)
    net_table.add_column("IP地址", style="cyan")
    net_table.add_column("MAC地址", style="yellow")

    net_io = psutil.net_if_addrs()
    for iface, addrs in net_io.items():
        if iface == "Loopback":
            continue
        ip = ""
        mac = ""
        for addr in addrs:
            if addr.family == 2:  # AF_INET
                ip = addr.address
            elif addr.family == -1:  # AF_PACKET / MAC
                mac = addr.address
        if ip or mac:
            net_table.add_row(iface, ip, mac)
    console.print(net_table)
    console.print()

    # 底部提示
    console.print("[dim]💡 提示：数据为实时采集，CPU使用率可能有波动[/dim]\n")

@info_app.callback()
def info_callback() -> None:
    """📊 查看本机系统信息（CPU、内存、磁盘、系统版本）"""
    pass
