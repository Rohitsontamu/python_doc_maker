"""
Utility functions for Python Document Generator.

Common utilities, helpers, and validation functions.
"""

import logging
import sys
from pathlib import Path
from typing import Optional, List, Union
import re


def setup_logging(verbose: bool = False) -> None:
    """Setup logging configuration."""
    level = logging.DEBUG if verbose else logging.INFO
    
    logging.basicConfig(
        level=level,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    # Reduce noise from third-party libraries
    logging.getLogger('urllib3').setLevel(logging.WARNING)


def validate_path(path: Path) -> bool:
    """Validate that a path exists and contains Python files."""
    if not path.exists():
        return False
    
    if path.is_file():
        return path.suffix == '.py'
    
    if path.is_dir():
        # Check if directory contains any Python files
        for py_file in path.rglob('*.py'):
            return True
        return False
    
    return False


def sanitize_filename(filename: str) -> str:
    """Sanitize a string to be used as a filename."""
    # Replace invalid characters
    sanitized = re.sub(r'[<>:"/\\|?*]', '_', filename)
    
    # Remove multiple underscores
    sanitized = re.sub(r'_{2,}', '_', sanitized)
    
    # Remove leading/trailing underscores and dots
    sanitized = sanitized.strip('_.')
    
    # Ensure it's not empty
    if not sanitized:
        sanitized = 'unnamed'
    
    return sanitized


def format_docstring(docstring: Optional[str], indent: int = 0) -> str:
    """Format a docstring with proper indentation and cleanup."""
    if not docstring:
        return ""
    
    lines = docstring.strip().split('\n')
    
    # Remove common leading whitespace
    if len(lines) > 1:
        # Find minimum indentation (excluding first line and empty lines)
        indents = []
        for line in lines[1:]:
            if line.strip():
                indents.append(len(line) - len(line.lstrip()))
        
        if indents:
            min_indent = min(indents)
            # Remove common indentation from all lines except the first
            lines = [lines[0]] + [line[min_indent:] if line.strip() else line 
                                  for line in lines[1:]]
    
    # Apply new indentation
    if indent > 0:
        indent_str = ' ' * indent
        lines = [indent_str + line if line.strip() else line for line in lines]
    
    return '\n'.join(lines)


def extract_summary_from_docstring(docstring: Optional[str]) -> str:
    """Extract the summary (first line) from a docstring."""
    if not docstring:
        return ""
    
    lines = docstring.strip().split('\n')
    return lines[0].strip() if lines else ""


def is_python_file(file_path: Path) -> bool:
    """Check if a file is a Python file."""
    return file_path.suffix == '.py'


def get_relative_path(file_path: Path, base_path: Path) -> Path:
    """Get relative path from base path, handling cases where it's not relative."""
    try:
        return file_path.relative_to(base_path)
    except ValueError:
        return file_path


def ensure_directory(directory: Path) -> None:
    """Ensure a directory exists, creating it if necessary."""
    directory.mkdir(parents=True, exist_ok=True)


def read_file_safe(file_path: Path, encoding: str = 'utf-8') -> Optional[str]:
    """Safely read a file, handling encoding errors."""
    try:
        with open(file_path, 'r', encoding=encoding) as f:
            return f.read()
    except (UnicodeDecodeError, IOError) as e:
        logging.warning(f"Could not read file {file_path}: {e}")
        return None


def write_file_safe(file_path: Path, content: str, encoding: str = 'utf-8') -> bool:
    """Safely write to a file, handling errors."""
    try:
        ensure_directory(file_path.parent)
        with open(file_path, 'w', encoding=encoding) as f:
            f.write(content)
        return True
    except IOError as e:
        logging.error(f"Could not write file {file_path}: {e}")
        return False


def find_python_files(
    directory: Path, 
    exclude_patterns: Optional[List[str]] = None,
    max_depth: Optional[int] = None
) -> List[Path]:
    """
    Find all Python files in a directory with optional exclusion patterns.
    
    Args:
        directory: Directory to search
        exclude_patterns: List of glob patterns to exclude
        max_depth: Maximum depth to search (None for unlimited)
    
    Returns:
        List of Python file paths
    """
    if exclude_patterns is None:
        exclude_patterns = []
    
    python_files = []
    
    def should_exclude(path: Path) -> bool:
        path_str = str(path)
        for pattern in exclude_patterns:
            if pattern in path_str or path.match(pattern):
                return True
        return False
    
    def search_directory(current_dir: Path, current_depth: int = 0):
        if max_depth is not None and current_depth > max_depth:
            return
        
        try:
            for item in current_dir.iterdir():
                if should_exclude(item):
                    continue
                
                if item.is_file() and is_python_file(item):
                    python_files.append(item)
                elif item.is_dir():
                    search_directory(item, current_depth + 1)
        except PermissionError:
            logging.warning(f"Permission denied accessing {current_dir}")
    
    search_directory(directory)
    return sorted(python_files)


def get_python_version() -> str:
    """Get the current Python version string."""
    return f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}"


def pluralize(word: str, count: int) -> str:
    """Simple pluralization helper."""
    return word if count == 1 else f"{word}s"


def truncate_string(text: str, max_length: int = 100, suffix: str = "...") -> str:
    """Truncate a string to a maximum length."""
    if len(text) <= max_length:
        return text
    return text[:max_length - len(suffix)] + suffix


def clean_module_name(module_name: str) -> str:
    """Clean and normalize a module name."""
    # Remove leading dots (relative imports)
    cleaned = module_name.lstrip('.')
    
    # Replace any remaining invalid characters
    cleaned = re.sub(r'[^a-zA-Z0-9._]', '_', cleaned)
    
    return cleaned


def format_file_size(size_bytes: int) -> str:
    """Format file size in human-readable format."""
    if size_bytes < 1024:
        return f"{size_bytes} B"
    elif size_bytes < 1024 * 1024:
        return f"{size_bytes / 1024:.1f} KB"
    elif size_bytes < 1024 * 1024 * 1024:
        return f"{size_bytes / (1024 * 1024):.1f} MB"
    else:
        return f"{size_bytes / (1024 * 1024 * 1024):.1f} GB"


def escape_html(text: str) -> str:
    """Escape HTML special characters."""
    return (text
            .replace('&', '&amp;')
            .replace('<', '&lt;')
            .replace('>', '&gt;')
            .replace('"', '&quot;')
            .replace("'", '&#x27;'))


def escape_markdown(text: str) -> str:
    """Escape Markdown special characters."""
    special_chars = r'\`*_{}[]()#+-.!'
    for char in special_chars:
        text = text.replace(char, f'\\{char}')
    return text


class ProgressTracker:
    """Simple progress tracking utility."""
    
    def __init__(self, total: int, description: str = "Processing"):
        self.total = total
        self.current = 0
        self.description = description
    
    def update(self, increment: int = 1) -> None:
        """Update progress."""
        self.current += increment
        self._print_progress()
    
    def set_current(self, current: int) -> None:
        """Set current progress."""
        self.current = current
        self._print_progress()
    
    def _print_progress(self) -> None:
        """Print current progress."""
        if self.total > 0:
            percentage = (self.current / self.total) * 100
            print(f"\r{self.description}: {self.current}/{self.total} ({percentage:.1f}%)", end="", flush=True)
        else:
            print(f"\r{self.description}: {self.current}", end="", flush=True)
    
    def finish(self) -> None:
        """Finish progress tracking."""
        print()  # New line