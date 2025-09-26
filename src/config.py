"""
Configuration management for Python Document Generator.

Handles loading and managing configuration settings from files and command-line arguments.
"""

import json
import logging
from pathlib import Path
from typing import List, Optional, Dict, Any
from dataclasses import dataclass, field


@dataclass
class Config:
    """Configuration class for the document generator."""
    
    # Output settings
    output_format: str = "markdown"
    output_dir: str = "./docs"
    
    # Analysis settings
    include_private: bool = False
    include_magic_methods: bool = False
    include_inherited: bool = True
    exclude_patterns: List[str] = field(default_factory=lambda: [
        "__pycache__",
        "*.pyc",
        ".git",
        ".pytest_cache",
        "venv",
        "env",
        ".venv"
    ])
    
    # Documentation settings
    include_source_links: bool = True
    include_type_hints: bool = True
    include_examples: bool = True
    generate_index: bool = True
    
    # Template settings
    template_dir: Optional[str] = None
    custom_css: Optional[str] = None
    
    # Project metadata
    project_name: Optional[str] = None
    project_version: Optional[str] = None
    project_description: Optional[str] = None
    project_author: Optional[str] = None
    
    def __post_init__(self):
        """Post-initialization setup."""
        # Ensure exclude_patterns is a list if not set
        if not hasattr(self, 'exclude_patterns') or self.exclude_patterns is None:
            self.exclude_patterns = [
                "__pycache__",
                "*.pyc",
                ".git",
                ".pytest_cache",
                "venv",
                "env",
                ".venv"
            ]
    
    @classmethod
    def from_file_and_args(cls, config_file: Optional[str] = None, **kwargs):
        """Create configuration from file and additional arguments."""
        # Create instance with defaults
        instance = cls()
        
        # Load from config file if provided
        if config_file:
            instance.load_from_file(config_file)
        
        # Apply any additional overrides
        for key, value in kwargs.items():
            if hasattr(instance, key):
                setattr(instance, key, value)
        
        return instance
    
    def load_from_file(self, config_file: str) -> None:
        """Load configuration from a JSON file."""
        try:
            config_path = Path(config_file)
            if not config_path.exists():
                logging.warning(f"Config file not found: {config_file}")
                return
            
            with open(config_path, "r", encoding="utf-8") as f:
                data = json.load(f)
            
            for key, value in data.items():
                if hasattr(self, key):
                    setattr(self, key, value)
                else:
                    logging.warning(f"Unknown config option: {key}")
        
        except Exception as e:
            logging.error(f"Error loading config file {config_file}: {e}")
    
    def save_to_file(self, config_file: str) -> None:
        """Save current configuration to a JSON file."""
        try:
            config_path = Path(config_file)
            config_path.parent.mkdir(parents=True, exist_ok=True)
            
            # Convert dataclass to dict
            config_dict = {}
            for key in dir(self):
                if not key.startswith('_') and not callable(getattr(self, key)):
                    value = getattr(self, key)
                    if value is not None:
                        config_dict[key] = value
            
            with open(config_path, "w", encoding="utf-8") as f:
                json.dump(config_dict, f, indent=2, ensure_ascii=False)
        
        except Exception as e:
            logging.error(f"Error saving config file {config_file}: {e}")
    
    def get_output_formats(self) -> List[str]:
        """Get list of output formats to generate."""
        if self.output_format == "all":
            return ["markdown", "html", "json"]
        return [self.output_format]
    
    def should_exclude(self, path: Path) -> bool:
        """Check if a path should be excluded based on patterns."""
        path_str = str(path)
        for pattern in self.exclude_patterns:
            if pattern in path_str or path.match(pattern):
                return True
        return False