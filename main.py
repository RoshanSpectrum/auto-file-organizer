import argparse
from pathlib import Path

from organizer.engine import Organizer
from organizer.rules import DateRule, ExtensionRule, FileRule, RegexRule
from organizer.watcher import DirectoryWatcher


def build_default_rules() -> list[FileRule]:
    """Define sorting rules in priority order (most specific to most general)."""
    return [
        RegexRule(pattern=r"^invoice_\d+", folder_name="Invoices"),
        RegexRule(pattern=r"^screenshot", folder_name="Screenshots"),
        ExtensionRule(extensions=[".pdf", ".docx", ".txt", ".xlsx", ".csv"], folder_name="Documents"),
        ExtensionRule(extensions=[".jpg", ".jpeg", ".png", ".gif", ".webp"], folder_name="Images"),
        ExtensionRule(extensions=[".zip", ".tar", ".gz", ".rar", ".7z"], folder_name="Archives"),
        ExtensionRule(extensions=[".py", ".js", ".html", ".css", ".json"], folder_name="Code"),
        DateRule(date_format="%Y-%m"),  # Fallback catch-all
    ]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Automated File & Directory Organizer with Rollback Support."
    )
    parser.add_argument(
        "path",
        type=Path,
        nargs="?",
        default=Path("./sandbox"),
        help="Target directory to organize (default: ./sandbox)",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Simulate file moves without modifying the disk",
    )
    parser.add_argument(
        "--undo",
        action="store_true",
        help="Roll back previous moves using manifest.json",
    )
    parser.add_argument(
        "--watch",
        action="store_true",
        help="Run continuously in daemon/watch mode",
    )
    parser.add_argument(
        "--interval",
        type=int,
        default=5,
        help="Polling interval in seconds for --watch mode (default: 5)",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    rules = build_default_rules()
    organizer = Organizer(target_dir=args.path, rules=rules, dry_run=args.dry_run)

    if args.undo:
        organizer.undo()
    elif args.watch:
        watcher = DirectoryWatcher(organizer=organizer, interval=args.interval)
        watcher.start()
    else:
        organizer.run()


if __name__ == "__main__":
    main()