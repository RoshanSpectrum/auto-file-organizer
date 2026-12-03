from datetime import datetime
from functools import wraps
import json
from pathlib import Path
from typing import Callable

def dry_run(func: Callable) -> Callable:
    '''Intercepts file ops and simulates them if self.dry_run is True'''

    @wraps(func)
    def wrapper(self, src: Path, dest: Path,*args, **kwargs):
        if getattr(self, "dry_run", False):
            print(f"[DRY RUN] Would move: {src.name} -> {dest}")
            return None #exit early withput touching the disk!
        return func(self, src, dest, *args, **kwargs)
    return wrapper

def log_transaction(manifest_filename: str ="manifest.json") -> Callable:
    '''Decorator factory using a closure to log file moves to a JSON manifest.'''

    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(self, src: Path, dest: Path, *args, **kwargs):
        # 1. Execute the actual file move first
        
            result = func(self, src, dest, *args, **kwargs)
            # 2. Record the transaction only if the move succeeded
            manifest_path = self.target_dir / manifest_filename
            history = []
        
            if manifest_path.exists():
                with manifest_path.open("r", encoding="utf-8") as f:
                    try:
                        history = json.load(f)
                    except json.JSONDecodeError:
                        history = []

            history.append({
                "src": str(src),
                "dest": str(dest),
                "timestamp": datetime.now().isoformat(),
            })

            with manifest_path.open("w", encoding="utf-8") as f:
                json.dump(history, f, indent=4)

            return result

        return wrapper

    return decorator
