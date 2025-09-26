# Python Document Generator

A comprehensive tool for automatically generating documentation from Python projects. This tool analyzes your Python codebase, extracts docstrings, type hints, and code structure to generate beautiful documentation in multiple formats.

## Features

- **Multi-format Output**: Generate documentation in Markdown, HTML, and JSON formats
- **Comprehensive Analysis**: Extracts classes, functions, methods, properties, and constants
- **Type Hint Support**: Includes type annotations in generated documentation
- **Configurable**: Highly customizable through configuration files and command-line options
- **Project Structure**: Automatically builds and documents project structure
- **Dependency Detection**: Identifies and lists project dependencies
- **Private Member Control**: Option to include or exclude private methods and classes
- **Beautiful HTML Output**: Generates styled HTML documentation with navigation
- **Cross-references**: Creates links between related components

## Installation

1. Clone or download this project
2. Install dependencies (optional for enhanced features):
   ```bash
   pip install -r requirements.txt
   ```

## Quick Start

### Basic Usage

Generate documentation for your Python project:

```bash
python main.py /path/to/your/project
```

This will analyze your project and generate Markdown documentation in the `./docs` directory.

### Advanced Usage

```bash
# Generate HTML documentation
python main.py /path/to/project --format html --output ./html_docs

# Include private methods and use custom config
python main.py /path/to/project --include-private --config my_config.json

# Generate all formats with verbose output
python main.py /path/to/project --format all --verbose

# Exclude test files and show what would be processed
python main.py /path/to/project --exclude "test_*" "*_test.py" --dry-run
```

## Command Line Options

- `project_path`: Path to the Python project to document (required)
- `--output, -o`: Output directory for generated documentation (default: ./docs)
- `--format, -f`: Output format: markdown, html, json, or all (default: markdown)
- `--config, -c`: Path to configuration file
- `--include-private`: Include private methods and classes in documentation
- `--exclude`: Patterns to exclude from documentation
- `--verbose, -v`: Enable verbose logging
- `--dry-run`: Show what would be documented without generating files

## Configuration

You can customize the documentation generation using a JSON configuration file:

```json
{
  "project_name": "My Python Project",
  "project_description": "A sample Python project",
  "output_format": "all",
  "include_private": false,
  "include_type_hints": true,
  "exclude_patterns": ["test_*", "__pycache__"]
}
```

### Configuration Options

- **Project Metadata**:
  - `project_name`: Name of your project
  - `project_version`: Version string
  - `project_description`: Brief description
  - `project_author`: Author name

- **Output Settings**:
  - `output_format`: "markdown", "html", "json", or "all"
  - `output_dir`: Output directory path
  - `generate_index`: Generate main index file

- **Analysis Settings**:
  - `include_private`: Include private methods/classes
  - `include_magic_methods`: Include magic methods (__init__, etc.)
  - `include_inherited`: Include inherited methods
  - `include_type_hints`: Include type annotations
  - `exclude_patterns`: List of patterns to exclude

## Output Formats

### Markdown
- Clean, readable Markdown files
- Organized by modules with cross-references
- GitHub-compatible formatting
- Includes API reference and project overview

### HTML
- Beautiful, styled HTML documentation
- Navigation menu and table of contents
- Responsive design
- Syntax highlighting for code blocks
- Search-friendly structure

### JSON
- Machine-readable format
- Complete project structure
- All extracted metadata
- Useful for further processing or integration

## Project Structure

```
python_doc_maker/
├── main.py              # Main entry point
├── config.json          # Sample configuration
├── requirements.txt     # Dependencies
├── README.md           # This file
└── src/
    ├── __init__.py     # Package initialization
    ├── analyzer.py     # Code analysis engine
    ├── generator.py    # Documentation generation
    ├── config.py       # Configuration management
    └── utils.py        # Utility functions
```

## Examples

### Example 1: Document the Short URL Project

```bash
python main.py ../short_url --output ../short_url_docs --format html
```

### Example 2: Generate Complete Documentation

```bash
python main.py /path/to/project --format all --include-private --verbose
```

### Example 3: Custom Configuration

```bash
python main.py /path/to/project --config custom_config.json --exclude "tests/*" "examples/*"
```

## Generated Documentation Structure

```
docs/
├── README.md           # Main project overview
├── API.md             # Complete API reference
├── modules/           # Individual module documentation
│   ├── module1.md
│   ├── module2.md
│   └── ...
├── html/              # HTML documentation (if generated)
│   ├── index.html
│   ├── style.css
│   ├── module1.html
│   └── ...
└── documentation.json # JSON export (if generated)
```

## Features in Detail

### Code Analysis
- **AST Parsing**: Uses Python's AST module for accurate code analysis
- **Docstring Extraction**: Extracts and formats docstrings
- **Type Hint Processing**: Includes function and variable type annotations
- **Decorator Detection**: Identifies and documents decorators
- **Import Analysis**: Tracks and documents dependencies

### Documentation Generation
- **Template System**: Flexible template-based generation
- **Cross-referencing**: Automatic links between components
- **Source Code Links**: Optional links to source files
- **Inheritance Tracking**: Documents class hierarchies
- **Method Classification**: Distinguishes between methods, properties, class methods, etc.

## Contributing

This is a standalone tool, but contributions and improvements are welcome:

1. Code analysis enhancements
2. Additional output formats
3. Template customization
4. Performance improvements
5. Bug fixes and error handling

## License

This project is provided as-is for educational and practical use.

## Requirements

- Python 3.6+
- Standard library only (core functionality)
- Optional dependencies for enhanced features:
  - `markdown` for advanced Markdown processing
  - `jinja2` for template customization
  - `pygments` for syntax highlighting

## Troubleshooting

### Common Issues

1. **Import Errors**: Ensure the target project is in the Python path
2. **Permission Errors**: Check read permissions on project files
3. **Encoding Issues**: Use UTF-8 encoding for source files
4. **Large Projects**: Use `--exclude` to skip unnecessary directories

### Verbose Mode

Use `--verbose` flag to get detailed information about the analysis process:

```bash
python main.py /path/to/project --verbose
```

This will show:
- Files being processed
- Classes and functions discovered
- Any errors or warnings
- Generation progress

---

*Happy documenting! 📚✨*