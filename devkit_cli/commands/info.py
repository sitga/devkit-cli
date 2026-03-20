"""
Info Command Module

This module provides system information viewing functionality.
Displays CPU, memory, disk, and OS information in a formatted table.
"""

import platform
from typing import Optional

import psutil
import typer
from rich.console import Console
from rich.table import Table
from rich.panel import Panel

from devkit_cli.utils.logger import get_logger

app = typer.Typer(help="📊 View system information")
console = Console()
logger = get_logger()


def get_size(bytes_value: int, suffix: str = "B") -> str:
    """
    Convert bytes to human-readable format.

    Args:
        bytes_value: Size in bytes
        suffix: Unit suffix (default: B for bytes)

    Returns:
        Human-readable size string
    """
    factor = 1024
    for unit in ["", "K", "M", "G", "T", "P"]:
        if bytes_value < factor:
            return f"{bytes_value:.2f} {unit}{suffix}"
        bytes_value /= factor
    return f"{bytes_value:.2f} P{suffix}"


def get_cpu_info() -> dict[str, str]:
    """
    Get CPU information.

    Returns:
        Dictionary containing CPU details
    """
    try:
        cpu_freq = psutil.cpu_freq()
        cpu_count_logical = psutil.cpu_count(logical=True)
        cpu_count_physical = psutil.cpu_count(logical=False)
        cpu_percent = psutil.cpu_percent(interval=0.5)

        return {
            "Processor": platform.processor() or "Unknown",
            "Physical Cores": str(cpu_count_physical) if cpu_count_physical else "N/A",
            "Logical Cores": str(cpu_count_logical) if cpu_count_logical else "N/A",
            "Max Frequency": f"{cpu_freq.max:.2f} MHz" if cpu_freq else "N/A",
            "Current Frequency": f"{cpu_freq.current:.2f} MHz" if cpu_freq else "N/A",
            "Usage": f"{cpu_percent:.1f}%",
        }
    except Exception as e:
        logger.error(f"Error getting CPU info: {e}")
        return {"Error": str(e)}


def get_memory_info() -> dict[str, str]:
    """
    Get memory information.

    Returns:
        Dictionary containing memory details
    """
    try:
        mem = psutil.virtual_memory()
        swap = psutil.swap_memory()

        return {
            "Total RAM": get_size(mem.total),
            "Available RAM": get_size(mem.available),
            "Used RAM": get_size(mem.used),
            "RAM Usage": f"{mem.percent}%",
            "Total Swap": get_size(swap.total),
            "Used Swap": get_size(swap.used),
            "Swap Usage": f"{swap.percent}%",
        }
    except Exception as e:
        logger.error(f"Error getting memory info: {e}")
        return {"Error": str(e)}


def get_disk_info() -> list[dict[str, str]]:
    """
    Get disk information for all partitions.

    Returns:
        List of dictionaries containing disk details
    """
    disks = []
    try:
        partitions = psutil.disk_partitions()
        for partition in partitions:
            try:
                usage = psutil.disk_usage(partition.mountpoint)
                disks.append({
                    "Device": partition.device,
                    "Mountpoint": partition.mountpoint,
                    "File System": partition.fstype,
                    "Total Size": get_size(usage.total),
                    "Used": get_size(usage.used),
                    "Free": get_size(usage.free),
                    "Usage": f"{usage.percent}%",
                })
            except PermissionError:
                continue
            except Exception as e:
                logger.warning(f"Error accessing partition {partition.mountpoint}: {e}")
                continue
    except Exception as e:
        logger.error(f"Error getting disk info: {e}")
        disks.append({"Error": str(e)})
    return disks


def get_os_info() -> dict[str, str]:
    """
    Get operating system information.

    Returns:
        Dictionary containing OS details
    """
    try:
        return {
            "System": platform.system(),
            "Node Name": platform.node(),
            "Release": platform.release(),
            "Version": platform.version(),
            "Machine": platform.machine(),
            "Processor": platform.processor() or "Unknown",
            "Python Version": platform.python_version(),
        }
    except Exception as e:
        logger.error(f"Error getting OS info: {e}")
        return {"Error": str(e)}


def create_info_table(title: str, data: dict[str, str]) -> Table:
    """
    Create a formatted table for displaying information.

    Args:
        title: Table title
        data: Dictionary of key-value pairs to display

    Returns:
        Configured Table object
    """
    table = Table(title=title, show_header=True, header_style="bold cyan")
    table.add_column("Property", style="green", no_wrap=True)
    table.add_column("Value", style="white")

    for key, value in data.items():
        table.add_row(key, value)

    return table


@app.command()
def cpu():
    """Display CPU information."""
    logger.info("Fetching CPU information")
    cpu_data = get_cpu_info()
    table = create_info_table("🖥️ CPU Information", cpu_data)
    console.print(table)


@app.command()
def memory():
    """Display memory information."""
    logger.info("Fetching memory information")
    mem_data = get_memory_info()
    table = create_info_table("💾 Memory Information", mem_data)
    console.print(table)


@app.command()
def disk():
    """Display disk information."""
    logger.info("Fetching disk information")
    disk_data = get_disk_info()

    if not disk_data:
        console.print("[yellow]No disk information available[/yellow]")
        return

    table = Table(title="💿 Disk Information", show_header=True, header_style="bold cyan")
    table.add_column("Device", style="green")
    table.add_column("Mountpoint", style="blue")
    table.add_column("File System", style="yellow")
    table.add_column("Total", style="white")
    table.add_column("Used", style="white")
    table.add_column("Free", style="white")
    table.add_column("Usage", style="magenta")

    for disk in disk_data:
        if "Error" not in disk:
            table.add_row(
                disk.get("Device", "N/A"),
                disk.get("Mountpoint", "N/A"),
                disk.get("File System", "N/A"),
                disk.get("Total Size", "N/A"),
                disk.get("Used", "N/A"),
                disk.get("Free", "N/A"),
                disk.get("Usage", "N/A"),
            )

    console.print(table)


@app.command()
def os():
    """Display operating system information."""
    logger.info("Fetching OS information")
    os_data = get_os_info()
    table = create_info_table("🖥️ Operating System Information", os_data)
    console.print(table)


@app.command()
def all():
    """Display all system information."""
    logger.info("Fetching all system information")

    console.print()
    console.print(Panel.fit("[bold cyan]📊 System Information Report[/bold cyan]", border_style="blue"))

    console.print()
    cpu_data = get_cpu_info()
    console.print(create_info_table("🖥️ CPU", cpu_data))

    console.print()
    mem_data = get_memory_info()
    console.print(create_info_table("💾 Memory", mem_data))

    console.print()
    disk_data = get_disk_info()
    if disk_data:
        disk_table = Table(title="💿 Disk", show_header=True, header_style="bold cyan")
        disk_table.add_column("Device", style="green")
        disk_table.add_column("Mountpoint", style="blue")
        disk_table.add_column("Total", style="white")
        disk_table.add_column("Usage", style="magenta")
        for disk in disk_data:
            if "Error" not in disk:
                disk_table.add_row(
                    disk.get("Device", "N/A"),
                    disk.get("Mountpoint", "N/A"),
                    disk.get("Total Size", "N/A"),
                    disk.get("Usage", "N/A"),
                )
        console.print(disk_table)

    console.print()
    os_data = get_os_info()
    console.print(create_info_table("🖥️ Operating System", os_data))

    console.print()


if __name__ == "__main__":
    app()
