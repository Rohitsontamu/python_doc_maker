#!/usr/bin/env python3
"""
Python Document Generator - Main Entry Point

A comprehensive tool for automatically generating documentation from Python projects.
Analyzes code structure, extracts docstrings, and creates formatted documentation
in multiple output formats (Markdown, HTML, etc.).

Author: Python Document Generator
Version: 1.0.0
"""

import argparse
import sys
import os
from pathlib import Path
from typing import List, Optional

from src.analyzer import CodeAnalyzer
from src.generator import DocumentGenerator
from src.config import Config
from src.utils import setup_logging, validate_path


def main():
    """Main entry point for the Python Document Generator."""
    parser = argparse.ArgumentParser(
        description="Generate comprehensive documentation for Python projects",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py /path/to/project --output docs/
  python main.py . --format markdown --include-private
  python main.py /path/to/project --config custom_config.json
        """
    )
    
    parser.add_argument(
        "project_path",
        help="Path to the Python project to document"
    )
    
    parser.add_argument(
        "--output", "-o",
        default="./docs",
        help="Output directory for generated documentation (default: ./docs)"
    )
    
    parser.add_argument(
        "--format", "-f",
        choices=["markdown", "html", "json", "all"],
        default="markdown",
        help="Output format for documentation (default: markdown)"
    )
    
    parser.add_argument(
        "--config", "-c",
        help="Path to configuration file"
    )
    
    parser.add_argument(
        "--include-private",
        action="store_true",
        help="Include private methods and classes in documentation"
    )
    
    parser.add_argument(
        "--exclude",
        nargs="*",
        default=[],
        help="Patterns to exclude from documentation (e.g., test_*, *_test.py)"
    )
    
    parser.add_argument(
        "--verbose", "-v",
        action="store_true",
        help="Enable verbose logging"
    )
    
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Show what would be documented without generating files"
    )
    
    args = parser.parse_args()
    
    # Setup logging
    setup_logging(verbose=args.verbose)
    
    try:
        # Validate project path
        project_path = Path(args.project_path).resolve()
        if not validate_path(project_path):
            print(f"Error: Invalid project path: {project_path}")
            sys.exit(1)
        
        # Load configuration
        config = Config.from_file_and_args(
            config_file=args.config,
            include_private=args.include_private,
            exclude_patterns=args.exclude,
            output_format=args.format,
            output_dir=args.output
        )
        
        print(f"🔍 Analyzing Python project: {project_path}")
        
        # Analyze the project
        analyzer = CodeAnalyzer(config)
        analysis_result = analyzer.analyze_project(project_path)
        
        if args.dry_run:
            print("\n📋 Dry run - Files that would be documented:")
            for module in analysis_result.modules:
                print(f"  • {module.file_path}")
            print(f"\nTotal modules: {len(analysis_result.modules)}")
            print(f"Total classes: {sum(len(m.classes) for m in analysis_result.modules)}")
            print(f"Total functions: {sum(len(m.functions) for m in analysis_result.modules)}")
            return
        
        print(f"📝 Generating documentation...")
        
        # Generate documentation
        generator = DocumentGenerator(config)
        output_files = generator.generate(analysis_result, Path(args.output))
        
        print(f"✅ Documentation generated successfully!")
        print(f"📁 Output directory: {Path(args.output).resolve()}")
        print(f"📄 Generated files:")
        for file_path in output_files:
            print(f"  • {file_path}")
        
    except KeyboardInterrupt:
        print("\n❌ Operation cancelled by user")
        sys.exit(1)
    except Exception as e:
        print(f"❌ Error: {e}")
        if args.verbose:
            import traceback
            traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()