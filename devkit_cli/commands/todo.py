"""
Todo Command Module

This module provides local task management functionality.
Supports adding, viewing, marking complete, and deleting tasks.
"""

import json
from datetime import datetime
from pathlib import Path
from typing import Optional

import typer
from rich.console import Console
from rich.table import Table
from rich.panel import Panel

from devkit_cli.utils.logger import get_logger
from devkit_cli.utils.display import print_success, print_error, print_warning, print_info

app = typer.Typer(help="✅ Task management")
console = Console()
logger = get_logger()

DATA_DIR = Path.home() / ".devkit" / "data"
DATA_FILE = DATA_DIR / "todos.json"


def ensure_data_dir() -> None:
    """Ensure the data directory exists."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)


def load_todos() -> list[dict]:
    """
    Load todos from the JSON file.

    Returns:
        List of todo dictionaries
    """
    ensure_data_dir()
    try:
        if DATA_FILE.exists():
            with open(DATA_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
    except json.JSONDecodeError as e:
        logger.error(f"Error parsing todo file: {e}")
    except Exception as e:
        logger.error(f"Error loading todos: {e}")
    return []


def save_todos(todos: list[dict]) -> None:
    """
    Save todos to the JSON file.

    Args:
        todos: List of todo dictionaries to save
    """
    ensure_data_dir()
    try:
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump(todos, f, indent=2, ensure_ascii=False)
        logger.info(f"Saved {len(todos)} todo(s)")
    except Exception as e:
        logger.error(f"Error saving todos: {e}")
        raise


def get_next_id(todos: list[dict]) -> int:
    """
    Get the next available todo ID.

    Args:
        todos: List of existing todos

    Returns:
        Next available ID
    """
    if not todos:
        return 1
    return max(todo.get("id", 0) for todo in todos) + 1


def display_todos_table(todos: list[dict], title: str = "📋 Todo List") -> None:
    """
    Display todos in a formatted table.

    Args:
        todos: List of todo dictionaries
        title: Table title
    """
    if not todos:
        print_info("No tasks found. Add a new task with 'devkit todo add'")
        return

    table = Table(title=title, show_header=True, header_style="bold cyan")
    table.add_column("ID", style="dim", width=4, justify="center")
    table.add_column("Status", width=8, justify="center")
    table.add_column("Priority", width=8, justify="center")
    table.add_column("Task", style="white")
    table.add_column("Created", style="dim")

    for todo in todos:
        status = "✅" if todo.get("completed", False) else "⬜"
        status_style = "green" if todo.get("completed", False) else "yellow"

        priority = todo.get("priority", "medium")
        priority_styles = {
            "high": "bold red",
            "medium": "yellow",
            "low": "dim",
        }
        priority_style = priority_styles.get(priority, "white")

        created = todo.get("created", "")
        if created:
            try:
                dt = datetime.fromisoformat(created)
                created = dt.strftime("%Y-%m-%d %H:%M")
            except ValueError:
                pass

        table.add_row(
            str(todo.get("id", "?")),
            f"[{status_style}]{status}[/{status_style}]",
            f"[{priority_style}]{priority.upper()}[/{priority_style}]",
            todo.get("task", ""),
            created,
        )

    console.print(table)

    completed = sum(1 for t in todos if t.get("completed", False))
    total = len(todos)
    console.print()
    console.print(f"[dim]Progress: {completed}/{total} completed ({completed/total*100:.0f}%)[/dim]")


@app.command()
def add(
    task: str = typer.Argument(
        ...,
        help="Task description",
    ),
    priority: str = typer.Option(
        "medium",
        "--priority", "-p",
        help="Task priority: high, medium, low",
    ),
):
    """
    Add a new task to the todo list.

    Examples:
        devkit todo add "Complete the project documentation"
        devkit todo add "Fix critical bug" --priority high
    """
    if priority.lower() not in ["high", "medium", "low"]:
        print_error(f"Invalid priority: {priority}. Must be high, medium, or low.")
        raise typer.Exit(1)

    todos = load_todos()

    new_todo = {
        "id": get_next_id(todos),
        "task": task,
        "priority": priority.lower(),
        "completed": False,
        "created": datetime.now().isoformat(),
        "completed_at": None,
    }

    todos.append(new_todo)
    save_todos(todos)

    logger.info(f"Added task: {task}")
    print_success(f"Task added: {task}")
    console.print(f"[dim]ID: {new_todo['id']} | Priority: {priority}[/dim]")


@app.command()
def list(
    status: Optional[str] = typer.Option(
        None,
        "--status", "-s",
        help="Filter by status: all, pending, completed",
    ),
    priority: Optional[str] = typer.Option(
        None,
        "--priority", "-p",
        help="Filter by priority: high, medium, low",
    ),
):
    """
    List all tasks with optional filtering.

    Examples:
        devkit todo list
        devkit todo list --status pending
        devkit todo list --priority high
    """
    todos = load_todos()

    if status:
        status = status.lower()
        if status == "pending":
            todos = [t for t in todos if not t.get("completed", False)]
        elif status == "completed":
            todos = [t for t in todos if t.get("completed", False)]
        elif status != "all":
            print_error(f"Invalid status: {status}. Must be all, pending, or completed.")
            raise typer.Exit(1)

    if priority:
        priority = priority.lower()
        if priority not in ["high", "medium", "low"]:
            print_error(f"Invalid priority: {priority}. Must be high, medium, or low.")
            raise typer.Exit(1)
        todos = [t for t in todos if t.get("priority", "medium") == priority]

    logger.info(f"Listing {len(todos)} todo(s)")
    display_todos_table(todos)


@app.command()
def complete(
    task_id: int = typer.Argument(
        ...,
        help="Task ID to mark as complete",
    ),
):
    """
    Mark a task as completed.

    Examples:
        devkit todo complete 1
    """
    todos = load_todos()

    for todo in todos:
        if todo.get("id") == task_id:
            if todo.get("completed", False):
                print_warning(f"Task {task_id} is already completed")
                raise typer.Exit(0)

            todo["completed"] = True
            todo["completed_at"] = datetime.now().isoformat()
            save_todos(todos)

            logger.info(f"Completed task {task_id}: {todo.get('task')}")
            print_success(f"Task {task_id} marked as completed: {todo.get('task')}")
            raise typer.Exit(0)

    print_error(f"Task with ID {task_id} not found")
    raise typer.Exit(1)


@app.command()
def uncomplete(
    task_id: int = typer.Argument(
        ...,
        help="Task ID to mark as incomplete",
    ),
):
    """
    Mark a completed task as pending.

    Examples:
        devkit todo uncomplete 1
    """
    todos = load_todos()

    for todo in todos:
        if todo.get("id") == task_id:
            if not todo.get("completed", False):
                print_warning(f"Task {task_id} is already pending")
                raise typer.Exit(0)

            todo["completed"] = False
            todo["completed_at"] = None
            save_todos(todos)

            logger.info(f"Uncompleted task {task_id}: {todo.get('task')}")
            print_success(f"Task {task_id} marked as pending: {todo.get('task')}")
            raise typer.Exit(0)

    print_error(f"Task with ID {task_id} not found")
    raise typer.Exit(1)


@app.command()
def delete(
    task_id: int = typer.Argument(
        ...,
        help="Task ID to delete",
    ),
    yes: bool = typer.Option(
        False,
        "--yes", "-y",
        help="Skip confirmation prompt",
    ),
):
    """
    Delete a task from the todo list.

    Examples:
        devkit todo delete 1
        devkit todo delete 1 --yes
    """
    todos = load_todos()

    for i, todo in enumerate(todos):
        if todo.get("id") == task_id:
            task_text = todo.get("task", "")

            if not yes:
                console.print(f"[yellow]Delete task:[/yellow] {task_text}")
                from rich.prompt import Confirm
                if not Confirm.ask("Are you sure?"):
                    print_warning("Operation cancelled")
                    raise typer.Exit(0)

            todos.pop(i)
            save_todos(todos)

            logger.info(f"Deleted task {task_id}: {task_text}")
            print_success(f"Task {task_id} deleted: {task_text}")
            raise typer.Exit(0)

    print_error(f"Task with ID {task_id} not found")
    raise typer.Exit(1)


@app.command()
def clear(
    status: Optional[str] = typer.Option(
        None,
        "--status", "-s",
        help="Clear tasks by status: all, completed",
    ),
    yes: bool = typer.Option(
        False,
        "--yes", "-y",
        help="Skip confirmation prompt",
    ),
):
    """
    Clear tasks from the todo list.

    Examples:
        devkit todo clear --status completed
        devkit todo clear --status all --yes
    """
    todos = load_todos()

    if not todos:
        print_info("No tasks to clear")
        raise typer.Exit(0)

    if status is None:
        status = "completed"

    status = status.lower()

    if status == "completed":
        to_remove = [t for t in todos if t.get("completed", False)]
        if not to_remove:
            print_info("No completed tasks to clear")
            raise typer.Exit(0)

        if not yes:
            console.print(f"[yellow]Clear {len(to_remove)} completed task(s)?[/yellow]")
            from rich.prompt import Confirm
            if not Confirm.ask("Are you sure?"):
                print_warning("Operation cancelled")
                raise typer.Exit(0)

        todos = [t for t in todos if not t.get("completed", False)]
        save_todos(todos)
        logger.info(f"Cleared {len(to_remove)} completed task(s)")
        print_success(f"Cleared {len(to_remove)} completed task(s)")

    elif status == "all":
        if not yes:
            console.print(f"[red]Clear ALL {len(todos)} task(s)?[/red]")
            from rich.prompt import Confirm
            if not Confirm.ask("Are you sure?"):
                print_warning("Operation cancelled")
                raise typer.Exit(0)

        save_todos([])
        logger.info("Cleared all tasks")
        print_success("Cleared all tasks")

    else:
        print_error(f"Invalid status: {status}. Must be all or completed.")
        raise typer.Exit(1)


@app.command()
def edit(
    task_id: int = typer.Argument(
        ...,
        help="Task ID to edit",
    ),
    task: Optional[str] = typer.Option(
        None,
        "--task", "-t",
        help="New task description",
    ),
    priority: Optional[str] = typer.Option(
        None,
        "--priority", "-p",
        help="New priority: high, medium, low",
    ),
):
    """
    Edit an existing task.

    Examples:
        devkit todo edit 1 --task "Updated task description"
        devkit todo edit 1 --priority high
        devkit todo edit 1 --task "New text" --priority low
    """
    if task is None and priority is None:
        print_error("Please provide at least one option to edit (--task or --priority)")
        raise typer.Exit(1)

    if priority and priority.lower() not in ["high", "medium", "low"]:
        print_error(f"Invalid priority: {priority}. Must be high, medium, or low.")
        raise typer.Exit(1)

    todos = load_todos()

    for todo in todos:
        if todo.get("id") == task_id:
            old_task = todo.get("task", "")
            old_priority = todo.get("priority", "medium")

            if task:
                todo["task"] = task
            if priority:
                todo["priority"] = priority.lower()

            save_todos(todos)

            logger.info(f"Edited task {task_id}")
            print_success(f"Task {task_id} updated")
            console.print(f"[dim]Task: {old_task} → {todo.get('task')}[/dim]")
            console.print(f"[dim]Priority: {old_priority} → {todo.get('priority')}[/dim]")
            raise typer.Exit(0)

    print_error(f"Task with ID {task_id} not found")
    raise typer.Exit(1)


if __name__ == "__main__":
    app()
