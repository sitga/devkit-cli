"""
Display Module

This module provides beautiful console output utilities using Rich.
"""

from typing import Any, Optional
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.text import Text

console = Console()


def print_success(message: str, title: Optional[str] = None) -> None:
    """
    Print a success message with green styling.

    Args:
        message: The message to display
        title: Optional title for the panel
    """
    if title:
        console.print(
            Panel.fit(
                f"[bold green]✓[/bold green] {message}",
                title=title,
                border_style="green",
            )
        )
    else:
        console.print(f"[bold green]✓[/bold green] {message}")


def print_error(message: str, title: Optional[str] = None) -> None:
    """
    Print an error message with red styling.

    Args:
        message: The message to display
        title: Optional title for the panel
    """
    if title:
        console.print(
            Panel.fit(
                f"[bold red]✗[/bold red] {message}",
                title=title,
                border_style="red",
            )
        )
    else:
        console.print(f"[bold red]✗[/bold red] {message}")


def print_warning(message: str, title: Optional[str] = None) -> None:
    """
    Print a warning message with yellow styling.

    Args:
        message: The message to display
        title: Optional title for the panel
    """
    if title:
        console.print(
            Panel.fit(
                f"[bold yellow]⚠[/bold yellow] {message}",
                title=title,
                border_style="yellow",
            )
        )
    else:
        console.print(f"[bold yellow]⚠[/bold yellow] {message}")


def print_info(message: str, title: Optional[str] = None) -> None:
    """
    Print an info message with blue styling.

    Args:
        message: The message to display
        title: Optional title for the panel
    """
    if title:
        console.print(
            Panel.fit(
                f"[bold blue]ℹ[/bold blue] {message}",
                title=title,
                border_style="blue",
            )
        )
    else:
        console.print(f"[bold blue]ℹ[/bold blue] {message}")


def create_table(
    title: str,
    columns: list[str],
    rows: list[list[Any]],
    show_header: bool = True,
) -> Table:
    """
    Create a formatted table with colored output.

    Args:
        title: Table title
        columns: Column headers
        rows: Table data rows
        show_header: Whether to show column headers

    Returns:
        Configured Table object
    """
    table = Table(title=title, show_header=show_header, header_style="bold cyan")

    for column in columns:
        table.add_column(column, style="white")

    for row in rows:
        styled_row = [str(cell) for cell in row]
        table.add_row(*styled_row)

    return table
