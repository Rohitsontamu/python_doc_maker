"""
Document generation module for Python Document Generator.

Generates documentation in various formats (Markdown, HTML, JSON) from analyzed code.
"""

import json
import logging
from pathlib import Path
from typing import List, Dict, Any, Optional
from datetime import datetime
import re

from .config import Config
from .analyzer import ProjectAnalysis, ModuleInfo, ClassInfo, FunctionInfo


class DocumentGenerator:
    """Generates documentation from analyzed Python code."""
    
    def __init__(self, config: Config):
        self.config = config
        self.logger = logging.getLogger(__name__)
    
    def generate(self, analysis: ProjectAnalysis, output_dir: Path) -> List[Path]:
        """Generate documentation in specified formats."""
        output_dir.mkdir(parents=True, exist_ok=True)
        generated_files = []
        
        formats = self.config.get_output_formats()
        
        for format_type in formats:
            self.logger.info(f"Generating {format_type} documentation...")
            
            if format_type == "markdown":
                files = self._generate_markdown(analysis, output_dir)
            elif format_type == "html":
                files = self._generate_html(analysis, output_dir)
            elif format_type == "json":
                files = self._generate_json(analysis, output_dir)
            else:
                self.logger.warning(f"Unknown format: {format_type}")
                continue
            
            generated_files.extend(files)
        
        return generated_files
    
    def _generate_markdown(self, analysis: ProjectAnalysis, output_dir: Path) -> List[Path]:
        """Generate Markdown documentation."""
        generated_files = []
        
        # Generate main index
        if self.config.generate_index:
            index_file = output_dir / "README.md"
            self._write_markdown_index(analysis, index_file)
            generated_files.append(index_file)
        
        # Generate module documentation
        modules_dir = output_dir / "modules"
        modules_dir.mkdir(exist_ok=True)
        
        for module in analysis.modules:
            module_file = modules_dir / f"{module.name.replace('.', '_')}.md"
            self._write_markdown_module(module, module_file)
            generated_files.append(module_file)
        
        # Generate API reference
        api_file = output_dir / "API.md"
        self._write_markdown_api(analysis, api_file)
        generated_files.append(api_file)
        
        return generated_files
    
    def _generate_html(self, analysis: ProjectAnalysis, output_dir: Path) -> List[Path]:
        """Generate HTML documentation."""
        generated_files = []
        
        # Create HTML structure
        html_dir = output_dir / "html"
        html_dir.mkdir(exist_ok=True)
        
        # Generate CSS
        css_file = html_dir / "style.css"
        self._write_html_css(css_file)
        generated_files.append(css_file)
        
        # Generate main index
        if self.config.generate_index:
            index_file = html_dir / "index.html"
            self._write_html_index(analysis, index_file)
            generated_files.append(index_file)
        
        # Generate module pages
        for module in analysis.modules:
            module_file = html_dir / f"{module.name.replace('.', '_')}.html"
            self._write_html_module(module, module_file)
            generated_files.append(module_file)
        
        return generated_files
    
    def _generate_json(self, analysis: ProjectAnalysis, output_dir: Path) -> List[Path]:
        """Generate JSON documentation."""
        json_file = output_dir / "documentation.json"
        
        # Convert analysis to JSON-serializable format
        doc_data = {
            "project_path": str(analysis.project_path),
            "generated_at": datetime.now().isoformat(),
            "modules": [self._module_to_dict(module) for module in analysis.modules],
            "dependencies": list(analysis.dependencies),
            "project_structure": analysis.project_structure,
            "config": {
                "include_private": self.config.include_private,
                "include_type_hints": self.config.include_type_hints,
                "output_format": self.config.output_format
            }
        }
        
        with open(json_file, "w", encoding="utf-8") as f:
            json.dump(doc_data, f, indent=2, ensure_ascii=False)
        
        return [json_file]
    
    def _write_markdown_index(self, analysis: ProjectAnalysis, output_file: Path) -> None:
        """Write main README.md file."""
        content = []
        
        # Header
        project_name = self.config.project_name or analysis.project_path.name
        content.append(f"# {project_name}")
        content.append("")
        
        if self.config.project_description:
            content.append(self.config.project_description)
            content.append("")
        
        # Project overview
        content.append("## Project Overview")
        content.append("")
        content.append(f"- **Total Modules:** {len(analysis.modules)}")
        total_classes = sum(len(module.classes) for module in analysis.modules)
        total_functions = sum(len(module.functions) for module in analysis.modules)
        content.append(f"- **Total Classes:** {total_classes}")
        content.append(f"- **Total Functions:** {total_functions}")
        content.append("")
        
        # Dependencies
        if analysis.dependencies:
            content.append("## Dependencies")
            content.append("")
            for dep in sorted(analysis.dependencies):
                if not dep.startswith("_"):  # Skip built-in modules
                    content.append(f"- `{dep}`")
            content.append("")
        
        # Module structure
        content.append("## Module Structure")
        content.append("")
        for module in sorted(analysis.modules, key=lambda m: m.name):
            module_link = f"modules/{module.name.replace('.', '_')}.md"
            content.append(f"- [`{module.name}`]({module_link})")
            if module.docstring:
                # Use first line of docstring as description
                first_line = module.docstring.split('\n')[0].strip()
                if first_line:
                    content.append(f"  - {first_line}")
        content.append("")
        
        # API Reference
        content.append("## API Reference")
        content.append("")
        content.append("See [API.md](API.md) for detailed API documentation.")
        content.append("")
        
        # Generation info
        content.append("---")
        content.append(f"*Documentation generated on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*")
        
        with open(output_file, "w", encoding="utf-8") as f:
            f.write("\n".join(content))
    
    def _write_markdown_module(self, module: ModuleInfo, output_file: Path) -> None:
        """Write module documentation in Markdown."""
        content = []
        
        # Module header
        content.append(f"# Module: {module.name}")
        content.append("")
        
        if module.docstring:
            content.append(module.docstring)
            content.append("")
        
        # File info
        content.append("## File Information")
        content.append("")
        content.append(f"- **File Path:** `{module.file_path}`")
        content.append("")
        
        # Classes
        if module.classes:
            content.append("## Classes")
            content.append("")
            for class_info in module.classes:
                content.extend(self._format_class_markdown(class_info))
                content.append("")
        
        # Functions
        if module.functions:
            content.append("## Functions")
            content.append("")
            for func_info in module.functions:
                content.extend(self._format_function_markdown(func_info))
                content.append("")
        
        # Constants
        if module.constants:
            content.append("## Constants")
            content.append("")
            for constant in module.constants:
                content.append(f"- `{constant}`")
            content.append("")
        
        # Imports
        if module.imports and len(module.imports) > 0:
            content.append("## Imports")
            content.append("")
            for import_name in sorted(set(module.imports)):
                content.append(f"- `{import_name}`")
            content.append("")
        
        with open(output_file, "w", encoding="utf-8") as f:
            f.write("\n".join(content))
    
    def _write_markdown_api(self, analysis: ProjectAnalysis, output_file: Path) -> None:
        """Write API reference in Markdown."""
        content = []
        
        content.append("# API Reference")
        content.append("")
        content.append("Complete API reference for all modules, classes, and functions.")
        content.append("")
        
        for module in sorted(analysis.modules, key=lambda m: m.name):
            content.append(f"## {module.name}")
            content.append("")
            
            if module.docstring:
                content.append(module.docstring)
                content.append("")
            
            # Classes
            for class_info in module.classes:
                content.append(f"### {class_info.name}")
                content.append("")
                
                if class_info.docstring:
                    content.append(class_info.docstring)
                    content.append("")
                
                # Methods
                if class_info.methods:
                    content.append("#### Methods")
                    content.append("")
                    for method in class_info.methods:
                        content.append(f"##### {method.signature}")
                        content.append("")
                        if method.docstring:
                            content.append(method.docstring)
                            content.append("")
            
            # Module functions
            for func_info in module.functions:
                content.append(f"### {func_info.signature}")
                content.append("")
                if func_info.docstring:
                    content.append(func_info.docstring)
                    content.append("")
        
        with open(output_file, "w", encoding="utf-8") as f:
            f.write("\n".join(content))
    
    def _format_class_markdown(self, class_info: ClassInfo) -> List[str]:
        """Format class information as Markdown."""
        content = []
        
        # Class signature
        signature = f"class {class_info.name}"
        if class_info.base_classes:
            signature += f"({', '.join(class_info.base_classes)})"
        content.append(f"### {signature}")
        content.append("")
        
        if class_info.docstring:
            content.append(class_info.docstring)
            content.append("")
        
        # Decorators
        if class_info.decorators:
            content.append("**Decorators:** " + ", ".join(f"`{dec}`" for dec in class_info.decorators))
            content.append("")
        
        # Methods
        if class_info.methods:
            content.append("#### Methods")
            content.append("")
            for method in class_info.methods:
                content.extend(self._format_function_markdown(method, indent="##### "))
        
        # Properties
        if class_info.properties:
            content.append("#### Properties")
            content.append("")
            for prop in class_info.properties:
                content.extend(self._format_function_markdown(prop, indent="##### "))
        
        return content
    
    def _format_function_markdown(self, func_info: FunctionInfo, indent: str = "### ") -> List[str]:
        """Format function information as Markdown."""
        content = []
        
        # Function signature
        content.append(f"{indent}`{func_info.signature}`")
        content.append("")
        
        if func_info.docstring:
            content.append(func_info.docstring)
            content.append("")
        
        # Additional info
        info_items = []
        if func_info.is_async:
            info_items.append("async")
        if func_info.is_property:
            info_items.append("property")
        if func_info.is_classmethod:
            info_items.append("classmethod")
        if func_info.is_staticmethod:
            info_items.append("staticmethod")
        if func_info.is_private:
            info_items.append("private")
        
        if info_items:
            content.append("**Type:** " + ", ".join(info_items))
            content.append("")
        
        if func_info.decorators:
            content.append("**Decorators:** " + ", ".join(f"`{dec}`" for dec in func_info.decorators))
            content.append("")
        
        return content
    
    def _write_html_css(self, output_file: Path) -> None:
        """Write CSS for HTML documentation."""
        css_content = """
/* Python Documentation Generator CSS */

body {
    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
    line-height: 1.6;
    margin: 0;
    padding: 20px;
    background-color: #f8f9fa;
    color: #333;
}

.container {
    max-width: 1200px;
    margin: 0 auto;
    background: white;
    padding: 30px;
    border-radius: 8px;
    box-shadow: 0 2px 10px rgba(0,0,0,0.1);
}

h1, h2, h3, h4, h5, h6 {
    color: #2c3e50;
    margin-top: 30px;
    margin-bottom: 15px;
}

h1 {
    border-bottom: 3px solid #3498db;
    padding-bottom: 10px;
}

h2 {
    border-bottom: 2px solid #ecf0f1;
    padding-bottom: 8px;
}

code {
    background-color: #f4f4f4;
    padding: 2px 6px;
    border-radius: 3px;
    font-family: 'Monaco', 'Menlo', 'Ubuntu Mono', monospace;
    font-size: 0.9em;
}

pre {
    background-color: #2c3e50;
    color: #ecf0f1;
    padding: 15px;
    border-radius: 5px;
    overflow-x: auto;
    margin: 15px 0;
}

pre code {
    background: none;
    color: inherit;
    padding: 0;
}

.module-info {
    background-color: #e8f5e8;
    padding: 15px;
    border-left: 4px solid #27ae60;
    margin: 20px 0;
    border-radius: 0 5px 5px 0;
}

.class-info {
    background-color: #e8f4fd;
    padding: 15px;
    border-left: 4px solid #3498db;
    margin: 20px 0;
    border-radius: 0 5px 5px 0;
}

.function-info {
    background-color: #fdf6e3;
    padding: 15px;
    border-left: 4px solid #f39c12;
    margin: 15px 0;
    border-radius: 0 5px 5px 0;
}

.signature {
    font-family: 'Monaco', 'Menlo', 'Ubuntu Mono', monospace;
    background-color: #2c3e50;
    color: #ecf0f1;
    padding: 10px;
    border-radius: 5px;
    margin: 10px 0;
}

.docstring {
    font-style: italic;
    color: #555;
    margin: 10px 0;
    padding: 10px;
    background-color: #f9f9f9;
    border-left: 3px solid #bdc3c7;
}

.nav {
    background-color: #34495e;
    padding: 15px;
    margin: -30px -30px 30px -30px;
    border-radius: 8px 8px 0 0;
}

.nav a {
    color: #ecf0f1;
    text-decoration: none;
    margin-right: 20px;
    padding: 8px 15px;
    border-radius: 3px;
    transition: background-color 0.3s;
}

.nav a:hover {
    background-color: #2c3e50;
}

.toc {
    background-color: #f8f9fa;
    padding: 20px;
    border-radius: 5px;
    margin: 20px 0;
}

.toc ul {
    list-style-type: none;
    padding-left: 0;
}

.toc li {
    margin: 5px 0;
}

.toc a {
    color: #3498db;
    text-decoration: none;
}

.toc a:hover {
    text-decoration: underline;
}

.metadata {
    font-size: 0.9em;
    color: #7f8c8d;
    margin-top: 30px;
    padding-top: 20px;
    border-top: 1px solid #ecf0f1;
    text-align: center;
}

ul, ol {
    padding-left: 25px;
}

li {
    margin: 5px 0;
}

a {
    color: #3498db;
    text-decoration: none;
}

a:hover {
    text-decoration: underline;
}

.badge {
    display: inline-block;
    padding: 3px 8px;
    font-size: 0.8em;
    background-color: #95a5a6;
    color: white;
    border-radius: 12px;
    margin: 2px;
}

.badge.async { background-color: #e74c3c; }
.badge.property { background-color: #9b59b6; }
.badge.classmethod { background-color: #f39c12; }
.badge.staticmethod { background-color: #16a085; }
.badge.private { background-color: #34495e; }
"""
        
        with open(output_file, "w", encoding="utf-8") as f:
            f.write(css_content)
    
    def _write_html_index(self, analysis: ProjectAnalysis, output_file: Path) -> None:
        """Write main HTML index file."""
        project_name = self.config.project_name or analysis.project_path.name
        
        html_content = f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{project_name} - Documentation</title>
    <link rel="stylesheet" href="style.css">
</head>
<body>
    <div class="container">
        <div class="nav">
            <a href="index.html">Home</a>
            <a href="#modules">Modules</a>
            <a href="#dependencies">Dependencies</a>
        </div>
        
        <h1>{project_name}</h1>
        
        {f'<p>{self.config.project_description}</p>' if self.config.project_description else ''}
        
        <div class="module-info">
            <h2>Project Overview</h2>
            <ul>
                <li><strong>Total Modules:</strong> {len(analysis.modules)}</li>
                <li><strong>Total Classes:</strong> {sum(len(module.classes) for module in analysis.modules)}</li>
                <li><strong>Total Functions:</strong> {sum(len(module.functions) for module in analysis.modules)}</li>
            </ul>
        </div>
        
        <h2 id="modules">Modules</h2>
        <div class="toc">
            <ul>
"""
        
        for module in sorted(analysis.modules, key=lambda m: m.name):
            module_file = f"{module.name.replace('.', '_')}.html"
            html_content += f'                <li><a href="{module_file}">{module.name}</a>'
            if module.docstring:
                first_line = module.docstring.split('\n')[0].strip()
                if first_line:
                    html_content += f' - {first_line}'
            html_content += '</li>\n'
        
        html_content += """
            </ul>
        </div>
        
        <h2 id="dependencies">Dependencies</h2>
        <ul>
"""
        
        for dep in sorted(analysis.dependencies):
            if not dep.startswith("_"):
                html_content += f'            <li><code>{dep}</code></li>\n'
        
        html_content += f"""
        </ul>
        
        <div class="metadata">
            <p><em>Documentation generated on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</em></p>
        </div>
    </div>
</body>
</html>
"""
        
        with open(output_file, "w", encoding="utf-8") as f:
            f.write(html_content)
    
    def _write_html_module(self, module: ModuleInfo, output_file: Path) -> None:
        """Write module documentation in HTML."""
        html_content = f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Module: {module.name}</title>
    <link rel="stylesheet" href="style.css">
</head>
<body>
    <div class="container">
        <div class="nav">
            <a href="index.html">Home</a>
            <a href="#classes">Classes</a>
            <a href="#functions">Functions</a>
        </div>
        
        <h1>Module: {module.name}</h1>
        
        {f'<div class="docstring">{module.docstring}</div>' if module.docstring else ''}
        
        <div class="module-info">
            <h2>File Information</h2>
            <p><strong>File Path:</strong> <code>{module.file_path}</code></p>
        </div>
"""
        
        # Classes
        if module.classes:
            html_content += '\n        <h2 id="classes">Classes</h2>\n'
            for class_info in module.classes:
                html_content += self._format_class_html(class_info)
        
        # Functions
        if module.functions:
            html_content += '\n        <h2 id="functions">Functions</h2>\n'
            for func_info in module.functions:
                html_content += self._format_function_html(func_info)
        
        # Constants
        if module.constants:
            html_content += '\n        <h2>Constants</h2>\n        <ul>\n'
            for constant in module.constants:
                html_content += f'            <li><code>{constant}</code></li>\n'
            html_content += '        </ul>\n'
        
        html_content += f"""
        <div class="metadata">
            <p><em>Documentation generated on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</em></p>
        </div>
    </div>
</body>
</html>
"""
        
        with open(output_file, "w", encoding="utf-8") as f:
            f.write(html_content)
    
    def _format_class_html(self, class_info: ClassInfo) -> str:
        """Format class information as HTML."""
        signature = f"class {class_info.name}"
        if class_info.base_classes:
            signature += f"({', '.join(class_info.base_classes)})"
        
        html = f"""
        <div class="class-info">
            <h3>{signature}</h3>
            <div class="signature">class {class_info.name}</div>
            
            {f'<div class="docstring">{class_info.docstring}</div>' if class_info.docstring else ''}
            
            {self._format_badges(class_info)}
"""
        
        # Methods
        if class_info.methods:
            html += '\n            <h4>Methods</h4>\n'
            for method in class_info.methods:
                html += self._format_function_html(method, is_method=True)
        
        # Properties
        if class_info.properties:
            html += '\n            <h4>Properties</h4>\n'
            for prop in class_info.properties:
                html += self._format_function_html(prop, is_method=True)
        
        html += '\n        </div>\n'
        return html
    
    def _format_function_html(self, func_info: FunctionInfo, is_method: bool = False) -> str:
        """Format function information as HTML."""
        container_class = "function-info" if not is_method else ""
        
        html = f"""
        <div class="{container_class}">
            <h{4 if is_method else 3}>{func_info.name}</h{4 if is_method else 3}>
            <div class="signature">{func_info.signature}</div>
            
            {f'<div class="docstring">{func_info.docstring}</div>' if func_info.docstring else ''}
            
            {self._format_badges(func_info)}
        </div>
"""
        return html
    
    def _format_badges(self, obj) -> str:
        """Format badges for class or function attributes."""
        badges = []
        
        if hasattr(obj, 'is_async') and obj.is_async:
            badges.append('<span class="badge async">async</span>')
        if hasattr(obj, 'is_property') and obj.is_property:
            badges.append('<span class="badge property">property</span>')
        if hasattr(obj, 'is_classmethod') and obj.is_classmethod:
            badges.append('<span class="badge classmethod">classmethod</span>')
        if hasattr(obj, 'is_staticmethod') and obj.is_staticmethod:
            badges.append('<span class="badge staticmethod">staticmethod</span>')
        if hasattr(obj, 'is_private') and obj.is_private:
            badges.append('<span class="badge private">private</span>')
        
        if badges:
            return f'\n            <div>{"".join(badges)}</div>\n'
        return ''
    
    def _module_to_dict(self, module: ModuleInfo) -> Dict[str, Any]:
        """Convert ModuleInfo to dictionary for JSON serialization."""
        return {
            "name": module.name,
            "file_path": str(module.file_path),
            "docstring": module.docstring,
            "classes": [self._class_to_dict(cls) for cls in module.classes],
            "functions": [self._function_to_dict(func) for func in module.functions],
            "imports": module.imports,
            "constants": module.constants,
            "variables": module.variables
        }
    
    def _class_to_dict(self, class_info: ClassInfo) -> Dict[str, Any]:
        """Convert ClassInfo to dictionary for JSON serialization."""
        return {
            "name": class_info.name,
            "docstring": class_info.docstring,
            "line_number": class_info.line_number,
            "base_classes": class_info.base_classes,
            "methods": [self._function_to_dict(method) for method in class_info.methods],
            "properties": [self._function_to_dict(prop) for prop in class_info.properties],
            "class_variables": class_info.class_variables,
            "is_private": class_info.is_private,
            "decorators": class_info.decorators
        }
    
    def _function_to_dict(self, func_info: FunctionInfo) -> Dict[str, Any]:
        """Convert FunctionInfo to dictionary for JSON serialization."""
        return {
            "name": func_info.name,
            "docstring": func_info.docstring,
            "signature": func_info.signature,
            "line_number": func_info.line_number,
            "is_async": func_info.is_async,
            "is_property": func_info.is_property,
            "is_classmethod": func_info.is_classmethod,
            "is_staticmethod": func_info.is_staticmethod,
            "is_private": func_info.is_private,
            "args": func_info.args,
            "return_type": func_info.return_type,
            "decorators": func_info.decorators
        }