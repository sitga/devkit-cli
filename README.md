# 🛠️ devkit-cli

A powerful CLI toolkit for developers built with Python + Typer + Rich.

## ✨ Features

- 📊 **System Information** - View CPU, memory, disk, and OS info in beautiful tables
- 📁 **Batch File Rename** - Rename files with custom prefix, suffix, and auto-numbering
- ✅ **Task Management** - Local todo list with priorities and status tracking
- 📝 **Logging** - Automatic logging to `~/.devkit/logs/`
- 🎨 **Beautiful Output** - Colorful, formatted console output using Rich

## 📦 Installation

```bash
pip install -e .
```

## 🚀 Quick Start

### View Help

```bash
devkit --help              # Main help
devkit info --help         # Info command help
devkit file --help         # File command help
devkit todo --help         # Todo command help
```

## 📖 Commands Reference

### 1. System Information (`info`)

View detailed system information in colorful tables.

```bash
devkit info all            # View all system information
devkit info cpu            # CPU information only
devkit info memory         # Memory information only
devkit info disk           # Disk information only
devkit info os             # Operating system information only
```

**Example Output:**

```
                    🖥️ CPU
┏━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
┃ Property          ┃ Value                                               ┃
┡━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┩
│ Processor         │ Intel64 Family 6 Model 190 Stepping 0, GenuineIntel │
│ Physical Cores    │ 4                                                   │
│ Logical Cores     │ 4                                                   │
│ Max Frequency     │ 1700.00 MHz                                         │
│ Current Frequency │ 1700.00 MHz                                         │
│ Usage             │ 35.9%                                               │
└───────────────────┴─────────────────────────────────────────────────────┘
```

### 2. File Operations (`file`)

Batch rename files with powerful options.

#### List Files

```bash
devkit file list                    # List files in current directory
devkit file list ./photos           # List files in specific directory
devkit file list . --ext .txt       # Filter by extension
devkit file list . --pattern "\.py$" # Filter by regex pattern
```

#### Rename Files

```bash
# Add prefix with auto-numbering
devkit file rename ./photos --prefix "vacation_" --start 1

# Add suffix (before extension)
devkit file rename ./docs --suffix "_final"

# Filter by regex pattern and rename
devkit file rename . --pattern "\.txt$" --prefix "doc_"

# Preview changes without executing
devkit file rename . --prefix "test_" --dry-run

# Skip confirmation prompt
devkit file rename . --prefix "file_" --yes
```

**Options:**

| Option | Short | Description |
|--------|-------|-------------|
| `--prefix` | `-p` | Prefix to add to filenames |
| `--suffix` | `-s` | Suffix to add (before extension) |
| `--start` | `-n` | Starting number for auto-numbering (default: 1) |
| `--width` | `-w` | Width of number padding (default: 3, e.g., 001) |
| `--pattern` | `-f` | Regex pattern to filter files |
| `--dry-run` | `-d` | Preview changes without executing |
| `--yes` | `-y` | Skip confirmation prompt |

### 3. Task Management (`todo`)

Manage your tasks locally with priorities.

#### Add Tasks

```bash
devkit todo add "Complete the project documentation"
devkit todo add "Fix critical bug" --priority high
devkit todo add "Update dependencies" --priority medium
devkit todo add "Write unit tests" --priority low
```

#### List Tasks

```bash
devkit todo list                     # List all tasks
devkit todo list --status pending    # Only pending tasks
devkit todo list --status completed  # Only completed tasks
devkit todo list --priority high     # Filter by priority
```

#### Complete/Uncomplete Tasks

```bash
devkit todo complete 1    # Mark task as completed
devkit todo uncomplete 1  # Mark task as pending
```

#### Edit Tasks

```bash
devkit todo edit 1 --task "New task description"
devkit todo edit 1 --priority high
devkit todo edit 1 --task "New text" --priority low
```

#### Delete Tasks

```bash
devkit todo delete 1       # Delete task (with confirmation)
devkit todo delete 1 --yes # Delete without confirmation
```

#### Clear Tasks

```bash
devkit todo clear --status completed  # Clear all completed tasks
devkit todo clear --status all        # Clear all tasks
devkit todo clear --status all --yes  # Clear all without confirmation
```

**Example Output:**

```
                                  📋 Todo List
┏━━━━━━┳━━━━━━━━━━┳━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━┓
┃  ID  ┃  Status  ┃ Priority ┃ Task                         ┃ Created          ┃
┡━━━━━━╇━━━━━━━━━━╇━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━┩
│  1   │    ✅    │   HIGH   │ Complete the project         │ 2026-03-20 13:45 │
│  2   │    ⬜    │   HIGH   │ Fix critical bug             │ 2026-03-20 13:45 │
│  3   │    ⬜    │  MEDIUM  │ Update dependencies          │ 2026-03-20 13:45 │
│  4   │    ⬜    │   LOW    │ Write unit tests             │ 2026-03-20 13:45 │
└──────┴──────────┴──────────┴──────────────────────────────┴──────────────────┘

Progress: 1/4 completed (25%)
```

## 📁 Data Storage

- **Logs**: `~/.devkit/logs/devkit_YYYYMMDD.log`
- **Todos**: `~/.devkit/data/todos.json`

## 📋 Requirements

- Python >= 3.8
- typer >= 0.9.0
- rich >= 13.0.0
- psutil >= 5.9.0

## 📜 License

MIT License
