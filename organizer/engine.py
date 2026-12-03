import json
from pathlib import Path
import shutil

from organizer.decorators import dry_run, log_transaction
from organizer.rules import FileRule


class Organizer:
    """Core sorting engine that evaluates rules polymorphically and supports rollbacks."""

    MANIFEST_NAME = "manifest.json"

    def __init__(
        self,
        target_dir: Path,
        rules: list[FileRule],
        dry_run: bool = False,
    ) -> None:
        self.target_dir = target_dir.resolve()
        self.rules = rules
        self.dry_run = dry_run

    def _resolve_conflict(self, dest_path: Path) -> Path:
        """Append _1, _2, etc. if a file with the same name already exists at destination."""
        if not dest_path.exists():
            return dest_path

        counter = 1
        stem = dest_path.stem      # e.g., "report" from "report.pdf"
        suffix = dest_path.suffix  # e.g., ".pdf" from "report.pdf"
        parent = dest_path.parent

        while True:
            candidate = parent / f"{stem}_{counter}{suffix}"
            if not candidate.exists():
                return candidate
            counter += 1

    @dry_run
    @log_transaction(manifest_filename=MANIFEST_NAME)
    def move_file(self, src: Path, dest: Path) -> None:
        """Create destination directory if needed and move the file on disk."""
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(str(src), str(dest))
        print(f"[MOVED] {src.name} -> {dest.relative_to(self.target_dir)}")

    def run(self) -> None:
        """Scan target_dir once and sort all matching files."""
        if not self.target_dir.exists() or not self.target_dir.is_dir():
            raise FileNotFoundError(f"Target directory does not exist: {self.target_dir}")

        for item in self.target_dir.iterdir():
            # Skip subdirectories, hidden files, and our own rollback log
            if item.is_dir() or item.name.startswith(".") or item.name == self.MANIFEST_NAME:
                continue

            for rule in self.rules:
                if rule.matches(item):
                    dest_folder = rule.get_destination(item, self.target_dir)
                    raw_dest = dest_folder / item.name
                    final_dest = self._resolve_conflict(raw_dest)

                    try:
                        self.move_file(item, final_dest)
                    except (PermissionError, OSError) as exc:
                        print(f"[SKIPPED] Could not move '{item.name}': {exc}")

                    break  # Stop after the first matching rule wins

    def undo(self) -> None:
        """Roll back the previous sorting session using manifest.json in reverse order."""
        manifest_path = self.target_dir / self.MANIFEST_NAME

        if not manifest_path.exists():
            print("Nothing to undo: no manifest.json found.")
            return

        with manifest_path.open("r", encoding="utf-8") as f:
            try:
                history = json.load(f)
            except json.JSONDecodeError:
                print("Error: manifest.json is corrupted.")
                return

        if not history:
            print("Nothing to undo: manifest is empty.")
            return

        remaining_history = []

        for entry in reversed(history):
            original_src = Path(entry["src"])
            current_dest = Path(entry["dest"])

            if not current_dest.exists():
                print(f"[MISSING] Cannot restore '{current_dest.name}', file not found.")
                continue

            try:
                original_src.parent.mkdir(parents=True, exist_ok=True)
                shutil.move(str(current_dest), str(original_src))
                print(f"[RESTORED] {current_dest.name} -> {original_src}")
            except (PermissionError, OSError) as exc:
                print(f"[FAILED] Could not restore '{current_dest.name}': {exc}")
                remaining_history.append(entry)
                continue

            # Best-effort cleanup: remove empty category folder if not locked by OS/OneDrive
            try:
                if current_dest.parent != self.target_dir and not any(current_dest.parent.iterdir()):
                    current_dest.parent.rmdir()
            except OSError:
                pass  # Folder is still locked by OneDrive/Explorer; safe to leave empty

        if remaining_history:
            with manifest_path.open("w", encoding="utf-8") as f:
                json.dump(list(reversed(remaining_history)), f, indent=4)
        else:
            manifest_path.unlink()  # Delete manifest once everything is restored
            print("Undo complete. Manifest cleared.")