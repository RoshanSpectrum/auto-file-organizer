# Base FileRule and subclasses (Polymorphism)

from abc import ABC, abstractmethod
from datetime import datetime
from pathlib import Path
import re

class FileRule(ABC):
    '''Abstract base class defining the contract for all sorting rules'''

    @abstractmethod
    def matches(self, file_path: Path) -> bool:
        '''Return true -> rule applies to given file'''
        pass

    @abstractmethod
    def get_destination(self, file_path: Path, base_dir: Path) -> Path:
        '''Return the target directory path where the file should be moved'''
        pass

class ExtensionRule(FileRule):
    '''Routes files based on their file extension (e.g., .pdf, .jpg)'''

    def __init__(self, extensions: list[str], folder_name: str) -> None:
        #Normalize extension to lowercase and ensure they start with a dot 
        self.extensions = {
            ext.lower() if ext.startswith(".") else f".{ext.lower()}"
            for ext in extensions
        }
        self.folder_name = folder_name

    def matches(self, file_path: Path) -> bool:
        return file_path.suffix.lower() in self.extensions
    def get_destination(self, file_path: Path, base_dir: Path) -> Path:
        return base_dir / self.folder_name

class RegexRule(FileRule):
    '''Routes files where filename matches a specific regex pattern'''
    def __init__(self, pattern: str, folder_name: str) -> None:
        # Pre-compile the regx once during initialization for better performance
        self.pattern = re.compile(pattern, re.IGNORECASE)
        self.folder_name = folder_name
    def matches(self, file_path: Path) -> bool:
        return bool(self.pattern.search(file_path.name))
    def get_destination(self, file_path: Path, base_dir: Path) -> Path:
         return base_dir / self.folder_name

class DateRule(FileRule):
    """Routes files into date-based folders (e.g., 2026-12) using modification time."""
    def __init__(self, date_format: str = "%Y-%m") -> None:
        self.date_format = date_format
    def matches(self, file_path: Path) -> bool:
        return True
    def get_destination(self, file_path: Path, base_dir: Path) -> Path:
        timestamp = file_path.stat().st_mtime
        folder_name = datetime.fromtimestamp(timestamp).strftime(self.date_format)
        return base_dir / folder_name
