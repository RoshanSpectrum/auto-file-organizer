# Automated File & Directory Organizer

A modular CLI and background daemon written in Python that automatically sorts cluttered directories using polymorphic rules, decorator-driven dry runs, and JSON-backed rollback logs.

## Features
- **Polymorphic Rule Engine (`organizer/rules.py`):** Abstract `FileRule` base class with `RegexRule`, `ExtensionRule`, and `DateRule` subclasses evaluated in priority order.
- **Decorator & Closure Pipeline (`organizer/decorators.py`):**
  - `@dry_run` intercepts disk writes to preview actions safely.
  - `@log_transaction` uses a closure to record every completed move to `manifest.json`.
- **Transactional Rollback (`--undo`):** Reverses previous sorting sessions in reverse chronological order and cleans up empty folders.
- **Daemon Mode (`--watch`):** Polls target directories continuously at configurable intervals with graceful `Ctrl+C` shutdown.

## Project Structure
```text
auto-file-organizer/
├── organizer/
│   ├── __init__.py
│   ├── rules.py          # FileRule ABC & concrete subclasses
│   ├── decorators.py     # @dry_run and @log_transaction decorators
│   ├── engine.py         # Organizer engine, conflict resolution & undo logic
│   └── watcher.py        # DirectoryWatcher polling daemon
├── tests/                # Sandbox folder for testing
├── main.py               # CLI entry point (argparse)
├── .gitignore
└── README.md

``` Bash
# Preview changes without touching disk
python main.py ./tests --dry-run

# Sort target directory
python main.py ./tests

# Roll back the last sorting run
python main.py ./tests --undo

# Run continuously in daemon mode (every 5 seconds)
python main.py ./tests --watch --interval 5