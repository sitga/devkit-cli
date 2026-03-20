"""
File Command Module

This module provides batch file renaming functionality.
Supports custom prefix and automatic numbering.
"""

import os
import re
from pathlib import Path
from typing import Optional

import typer
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.prompt import Prompt, Confirm

from devkit_cli.utils.logger import get_logger
from devkit_cli.utils.display import print_success, print_error, print_warning, print_info

app = typer.Typer(help="📁 Batch file operations")
console = Console()
logger = get_logger()


def validate_directory(directory: Path) -> bool:
    """
    Validate that the directory exists and is accessible.

    Args:
        directory: Path to the directory

    Returns:
        True if valid, False otherwise
    """
    if not directory.exists():
        print_error(f"Directory does not exist: {directory}")
        return False
    if not directory.is_dir():
        print_error(f"Path is not a directory: {directory}")
        return False
    return True


def get_files(directory: Path, pattern: Optional[str] = None) -> list[Path]:
    """
    Get list of files in directory, optionally filtered by pattern.

    Args:
        directory: Path to the directory
        pattern: Optional regex pattern to filter files

    Returns:
        List of file paths
    """
    files = []
    try:
        for item in directory.iterdir():
            if item.is_file():
                if pattern:
                    if re.search(pattern, item.name):
                        files.append(item)
                else:
                    files.append(item)
        files.sort(key=lambda x: x.name.lower())
    except PermissionError as e:
        logger.error(f"Permission denied: {e}")
        print_error(f"Permission denied accessing directory: {directory}")
    except Exception as e:
        logger.error(f"Error reading directory: {e}")
        print_error(f"Error reading directory: {e}")
    return files


def generate_new_name(
    original_name: str,
    prefix: Optional[str] = None,
    suffix: Optional[str] = None,
    number: Optional[int] = None,
    number_width: int = 3,
    keep_extension: bool = True,
) -> str:
    """
    Generate a new filename based on the provided parameters.

    Args:
        original_name: Original filename
        prefix: Optional prefix to add
        suffix: Optional suffix to add (before extension)
        number: Optional number to include
        number_width: Width of number padding (default: 3, e.g., 001, 002)
        keep_extension: Whether to keep the original extension

    Returns:
        New filename
    """
    path = Path(original_name)
    stem = path.stem
    ext = path.suffix if keep_extension else ""

    new_name = stem

    if number is not None:
        new_name = f"{str(number).zfill(number_width)}_{new_name}"

    if prefix:
        new_name = f"{prefix}{new_name}"

    if suffix:
        new_name = f"{new_name}{suffix}"

    if ext:
        new_name = f"{new_name}{ext}"

    return new_name


def preview_rename(
    files: list[Path],
    prefix: Optional[str] = None,
    suffix: Optional[str] = None,
    start_number: int = 1,
    number_width: int = 3,
) -> list[tuple[Path, Path]]:
    """
    Preview the renaming operation.

    Args:
        files: List of files to rename
        prefix: Optional prefix
        suffix: Optional suffix
        start_number: Starting number for auto-numbering
        number_width: Width of number padding

    Returns:
        List of (old_path, new_path) tuples
    """
    rename_pairs = []
    for i, file_path in enumerate(files):
        new_name = generate_new_name(
            file_path.name,
            prefix=prefix,
            suffix=suffix,
            number=start_number + i,
            number_width=number_width,
        )
        new_path = file_path.parent / new_name
        rename_pairs.append((file_path, new_path))
    return rename_pairs


def display_preview(rename_pairs: list[tuple[Path, Path]]) -> None:
    """
    Display a preview table of the renaming operation.

    Args:
        rename_pairs: List of (old_path, new_path) tuples
    """
    table = Table(title="📋 Rename Preview", show_header=True, header_style="bold cyan")
    table.add_column("Original Name", style="yellow")
    table.add_column("→", style="dim", justify="center", width=3)
    table.add_column("New Name", style="green")

    for old_path, new_path in rename_pairs:
        table.add_row(old_path.name, "→", new_path.name)

    console.print(table)


@app.command()
def rename(
    directory: str = typer.Argument(
        ".",
        help="Directory containing files to rename",
    ),
    prefix: Optional[str] = typer.Option(
        None,
        "--prefix", "-p",
        help="Prefix to add to filenames",
    ),
    suffix: Optional[str] = typer.Option(
        None,
        "--suffix", "-s",
        help="Suffix to add to filenames (before extension)",
    ),
    start: int = typer.Option(
        1,
        "--start", "-n",
        help="Starting number for auto-numbering",
    ),
    width: int = typer.Option(
        3,
        "--width", "-w",
        help="Width of number padding (e.g., 3 gives 001, 002)",
    ),
    pattern: Optional[str] = typer.Option(
        None,
        "--pattern", "-f",
        help="Regex pattern to filter files",
    ),
    dry_run: bool = typer.Option(
        False,
        "--dry-run", "-d",
        help="Preview changes without executing",
    ),
    yes: bool = typer.Option(
        False,
        "--yes", "-y",
        help="Skip confirmation prompt",
    ),
):
    """
    Batch rename files in a directory.

    Examples:
        devkit file rename ./photos --prefix "vacation_" --start 1
        devkit file rename ./docs --suffix "_final" --dry-run
        devkit file rename . --pattern "\\.txt$" --prefix "doc_"
    """
    dir_path = Path(directory).resolve()

    logger.info(f"Starting batch rename in: {dir_path}")

    if not validate_directory(dir_path):
        raise typer.Exit(1)

    files = get_files(dir_path, pattern)

    if not files:
        print_warning("No files found matching the criteria")
        raise typer.Exit(0)

    print_info(f"Found {len(files)} file(s) to process")

    rename_pairs = preview_rename(
        files,
        prefix=prefix,
        suffix=suffix,
        start_number=start,
        number_width=width,
    )

    console.print()
    display_preview(rename_pairs)
    console.print()

    if dry_run:
        print_info("Dry run mode - no changes made")
        raise typer.Exit(0)

    if not yes:
        if not Confirm.ask("Proceed with renaming?"):
            print_warning("Operation cancelled")
            raise typer.Exit(0)

    success_count = 0
    error_count = 0

    for old_path, new_path in rename_pairs:
        try:
            if new_path.exists():
                print_warning(f"Skipping {old_path.name} - target already exists: {new_path.name}")
                error_count += 1
                continue

            old_path.rename(new_path)
            logger.info(f"Renamed: {old_path.name} -> {new_path.name}")
            success_count += 1
        except Exception as e:
            logger.error(f"Error renaming {old_path.name}: {e}")
            print_error(f"Failed to rename {old_path.name}: {e}")
            error_count += 1

    console.print()
    print_success(f"Renaming complete: {success_count} succeeded, {error_count} failed")


@app.command()
def list(
    directory: str = typer.Argument(
        ".",
        help="Directory to list files from",
    ),
    pattern: Optional[str] = typer.Option(
        None,
        "--pattern", "-f",
        help="Regex pattern to filter files",
    ),
    ext: Optional[str] = typer.Option(
        None,
        "--ext", "-e",
        help="Filter by file extension (e.g., .txt)",
    ),
):
    """
    List files in a directory with optional filtering.

    Examples:
        devkit file list ./photos
        devkit file list . --ext .txt
        devkit file list . --pattern "doc_.*\\.pdf$"
    """
    dir_path = Path(directory).resolve()

    logger.info(f"Listing files in: {dir_path}")

    if not validate_directory(dir_path):
        raise typer.Exit(1)

    files = get_files(dir_path, pattern)

    if ext:
        files = [f for f in files if f.suffix.lower() == ext.lower()]

    if not files:
        print_warning("No files found matching the criteria")
        raise typer.Exit(0)

    table = Table(title=f"📁 Files in {dir_path}", show_header=True, header_style="bold cyan")
    table.add_column("#", style="dim", width=4)
    table.add_column("Name", style="green")
    table.add_column("Extension", style="yellow")
    table.add_column("Size", style="blue", justify="right")

    for i, file_path in enumerate(files, 1):
        size = file_path.stat().st_size
        size_str = f"{size:,} B" if size < 1024 else f"{size / 1024:.1f} KB"
        table.add_row(
            str(i),
            file_path.name,
            file_path.suffix or "(none)",
            size_str,
        )

    console.print(table)
    print_info(f"Total: {len(files)} file(s)")


if __name__ == "__main__":
    app()
