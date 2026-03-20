"""
devkit-cli Main Entry Point

This module defines the main CLI application and registers all subcommands.
"""

import typer
from rich.console import Console
from rich.panel import Panel

from devkit_cli.commands import info, file, todo

app = typer.Typer(
    name="devkit",
    help="🛠️ DevKit CLI - A powerful developer toolkit",
    add_completion=False,
)
console = Console()


@app.callback()
def main():
    """
    🛠️ DevKit CLI - A powerful developer toolkit

    A collection of useful command-line tools for developers.
    Use --help with any command to see more details.
    """
    pass


app.add_typer(info.app, name="info", help="📊 View system information")
app.add_typer(file.app, name="file", help="📁 Batch file operations")
app.add_typer(todo.app, name="todo", help="✅ Task management")


@app.command()
def version():
    """Show the current version of devkit-cli."""
    from devkit_cli import __version__
    console.print(
        Panel.fit(
            f"[bold green]devkit-cli[/bold green] version [bold cyan]{__version__}[/bold cyan]",
            title="Version",
            border_style="blue",
        )
    )


if __name__ == "__main__":
    app()
