"""
Code analysis module for Python Document Generator.

Analyzes Python source code to extract classes, functions, docstrings,
and other relevant information for documentation generation.
"""

import ast
import inspect
import logging
from pathlib import Path
from typing import List, Dict, Any, Optional, Set, Union
from dataclasses import dataclass, field
import importlib.util
import sys

from .config import Config


@dataclass
class FunctionInfo:
    """Information about a function or method."""
    name: str
    docstring: Optional[str]
    signature: str
    line_number: int
    is_async: bool = False
    is_property: bool = False
    is_classmethod: bool = False
    is_staticmethod: bool = False
    is_private: bool = False
    args: List[str] = field(default_factory=list)
    return_type: Optional[str] = None
    decorators: List[str] = field(default_factory=list)


@dataclass
class ClassInfo:
    """Information about a class."""
    name: str
    docstring: Optional[str]
    line_number: int
    base_classes: List[str] = field(default_factory=list)
    methods: List[FunctionInfo] = field(default_factory=list)
    properties: List[FunctionInfo] = field(default_factory=list)
    class_variables: List[str] = field(default_factory=list)
    is_private: bool = False
    decorators: List[str] = field(default_factory=list)


@dataclass
class ModuleInfo:
    """Information about a Python module."""
    name: str
    file_path: Path
    docstring: Optional[str]
    classes: List[ClassInfo] = field(default_factory=list)
    functions: List[FunctionInfo] = field(default_factory=list)
    imports: List[str] = field(default_factory=list)
    constants: List[str] = field(default_factory=list)
    variables: List[str] = field(default_factory=list)


@dataclass
class ProjectAnalysis:
    """Complete analysis of a Python project."""
    project_path: Path
    modules: List[ModuleInfo] = field(default_factory=list)
    project_structure: Dict[str, Any] = field(default_factory=dict)
    dependencies: Set[str] = field(default_factory=set)


class CodeAnalyzer:
    """Analyzes Python code to extract documentation information."""
    
    def __init__(self, config: Config):
        self.config = config
        self.logger = logging.getLogger(__name__)
    
    def analyze_project(self, project_path: Path) -> ProjectAnalysis:
        """Analyze an entire Python project."""
        self.logger.info(f"Starting analysis of project: {project_path}")
        
        analysis = ProjectAnalysis(project_path=project_path)
        
        # Find all Python files
        python_files = self._find_python_files(project_path)
        self.logger.info(f"Found {len(python_files)} Python files")
        
        # Analyze each file
        for file_path in python_files:
            try:
                module_info = self.analyze_file(file_path, project_path)
                if module_info:
                    analysis.modules.append(module_info)
            except Exception as e:
                self.logger.error(f"Error analyzing {file_path}: {e}")
        
        # Extract dependencies
        analysis.dependencies = self._extract_dependencies(analysis.modules)
        
        # Build project structure
        analysis.project_structure = self._build_project_structure(analysis.modules)
        
        self.logger.info(f"Analysis complete: {len(analysis.modules)} modules processed")
        return analysis
    
    def analyze_file(self, file_path: Path, project_root: Path) -> Optional[ModuleInfo]:
        """Analyze a single Python file."""
        try:
            # Read the file
            with open(file_path, "r", encoding="utf-8") as f:
                content = f.read()
            
            # Parse AST
            tree = ast.parse(content, filename=str(file_path))
            
            # Create module info
            module_name = self._get_module_name(file_path, project_root)
            module_info = ModuleInfo(
                name=module_name,
                file_path=file_path,
                docstring=ast.get_docstring(tree)
            )
            
            # Analyze AST nodes
            for node in ast.walk(tree):
                if isinstance(node, ast.ClassDef):
                    class_info = self._analyze_class(node)
                    if self._should_include_class(class_info):
                        module_info.classes.append(class_info)
                
                elif isinstance(node, ast.FunctionDef) or isinstance(node, ast.AsyncFunctionDef):
                    # Only include top-level functions (not methods)
                    if self._is_top_level_function(node, tree):
                        func_info = self._analyze_function(node)
                        if self._should_include_function(func_info):
                            module_info.functions.append(func_info)
                
                elif isinstance(node, ast.Import) or isinstance(node, ast.ImportFrom):
                    imports = self._extract_imports(node)
                    module_info.imports.extend(imports)
                
                elif isinstance(node, ast.Assign):
                    constants = self._extract_constants(node)
                    module_info.constants.extend(constants)
            
            return module_info
        
        except Exception as e:
            self.logger.error(f"Error analyzing file {file_path}: {e}")
            return None
    
    def _find_python_files(self, project_path: Path) -> List[Path]:
        """Find all Python files in the project."""
        python_files = []
        
        for file_path in project_path.rglob("*.py"):
            if not self.config.should_exclude(file_path):
                python_files.append(file_path)
        
        return sorted(python_files)
    
    def _get_module_name(self, file_path: Path, project_root: Path) -> str:
        """Get the module name from file path."""
        try:
            relative_path = file_path.relative_to(project_root)
            module_parts = relative_path.parts[:-1]  # Remove filename
            if relative_path.stem != "__init__":
                module_parts += (relative_path.stem,)
            return ".".join(module_parts) if module_parts else relative_path.stem
        except ValueError:
            return file_path.stem
    
    def _analyze_class(self, node: ast.ClassDef) -> ClassInfo:
        """Analyze a class definition."""
        class_info = ClassInfo(
            name=node.name,
            docstring=ast.get_docstring(node),
            line_number=node.lineno,
            base_classes=[self._get_name(base) for base in node.bases],
            is_private=node.name.startswith("_"),
            decorators=[self._get_decorator_name(dec) for dec in node.decorator_list]
        )
        
        # Analyze methods and properties
        for item in node.body:
            if isinstance(item, ast.FunctionDef) or isinstance(item, ast.AsyncFunctionDef):
                func_info = self._analyze_function(item)
                if self._is_property(item):
                    class_info.properties.append(func_info)
                else:
                    class_info.methods.append(func_info)
            elif isinstance(item, ast.Assign):
                # Class variables
                for target in item.targets:
                    if isinstance(target, ast.Name):
                        class_info.class_variables.append(target.id)
        
        return class_info
    
    def _analyze_function(self, node: Union[ast.FunctionDef, ast.AsyncFunctionDef]) -> FunctionInfo:
        """Analyze a function definition."""
        func_info = FunctionInfo(
            name=node.name,
            docstring=ast.get_docstring(node),
            signature=self._get_function_signature(node),
            line_number=node.lineno,
            is_async=isinstance(node, ast.AsyncFunctionDef),
            is_private=node.name.startswith("_"),
            decorators=[self._get_decorator_name(dec) for dec in node.decorator_list]
        )
        
        # Extract argument names
        func_info.args = [arg.arg for arg in node.args.args]
        
        # Check for special method types
        func_info.is_property = self._is_property(node)
        func_info.is_classmethod = self._is_classmethod(node)
        func_info.is_staticmethod = self._is_staticmethod(node)
        
        # Extract return type if available
        if node.returns and self.config.include_type_hints:
            func_info.return_type = ast.unparse(node.returns)
        
        return func_info
    
    def _get_function_signature(self, node: Union[ast.FunctionDef, ast.AsyncFunctionDef]) -> str:
        """Generate function signature string."""
        try:
            # Build signature parts
            args = []
            
            # Regular arguments
            for arg in node.args.args:
                arg_str = arg.arg
                if arg.annotation and self.config.include_type_hints:
                    arg_str += f": {ast.unparse(arg.annotation)}"
                args.append(arg_str)
            
            # Default values
            defaults = node.args.defaults
            if defaults:
                for i, default in enumerate(defaults):
                    arg_index = len(args) - len(defaults) + i
                    if arg_index >= 0:
                        args[arg_index] += f" = {ast.unparse(default)}"
            
            # *args
            if node.args.vararg:
                vararg = f"*{node.args.vararg.arg}"
                if node.args.vararg.annotation and self.config.include_type_hints:
                    vararg += f": {ast.unparse(node.args.vararg.annotation)}"
                args.append(vararg)
            
            # **kwargs
            if node.args.kwarg:
                kwarg = f"**{node.args.kwarg.arg}"
                if node.args.kwarg.annotation and self.config.include_type_hints:
                    kwarg += f": {ast.unparse(node.args.kwarg.annotation)}"
                args.append(kwarg)
            
            signature = f"{node.name}({', '.join(args)})"
            
            # Return type
            if node.returns and self.config.include_type_hints:
                signature += f" -> {ast.unparse(node.returns)}"
            
            return signature
        
        except Exception:
            return f"{node.name}(...)"
    
    def _is_property(self, node: ast.FunctionDef) -> bool:
        """Check if a function is a property."""
        return any(self._get_decorator_name(dec) == "property" for dec in node.decorator_list)
    
    def _is_classmethod(self, node: ast.FunctionDef) -> bool:
        """Check if a function is a classmethod."""
        return any(self._get_decorator_name(dec) == "classmethod" for dec in node.decorator_list)
    
    def _is_staticmethod(self, node: ast.FunctionDef) -> bool:
        """Check if a function is a staticmethod."""
        return any(self._get_decorator_name(dec) == "staticmethod" for dec in node.decorator_list)
    
    def _get_decorator_name(self, decorator) -> str:
        """Get decorator name from AST node."""
        if isinstance(decorator, ast.Name):
            return decorator.id
        elif isinstance(decorator, ast.Attribute):
            return ast.unparse(decorator)
        else:
            return ast.unparse(decorator)
    
    def _get_name(self, node) -> str:
        """Get name from AST node."""
        if isinstance(node, ast.Name):
            return node.id
        elif isinstance(node, ast.Attribute):
            return ast.unparse(node)
        else:
            return ast.unparse(node)
    
    def _is_top_level_function(self, node: ast.FunctionDef, tree: ast.AST) -> bool:
        """Check if a function is defined at module level."""
        for parent in ast.walk(tree):
            if hasattr(parent, 'body') and node in parent.body:
                return isinstance(parent, ast.Module)
        return False
    
    def _should_include_class(self, class_info: ClassInfo) -> bool:
        """Check if a class should be included in documentation."""
        if class_info.is_private and not self.config.include_private:
            return False
        return True
    
    def _should_include_function(self, func_info: FunctionInfo) -> bool:
        """Check if a function should be included in documentation."""
        if func_info.is_private and not self.config.include_private:
            return False
        if func_info.name.startswith("__") and func_info.name.endswith("__"):
            return self.config.include_magic_methods
        return True
    
    def _extract_imports(self, node: Union[ast.Import, ast.ImportFrom]) -> List[str]:
        """Extract import statements."""
        imports = []
        if isinstance(node, ast.Import):
            for alias in node.names:
                imports.append(alias.name)
        elif isinstance(node, ast.ImportFrom):
            module = node.module or ""
            for alias in node.names:
                imports.append(f"{module}.{alias.name}" if module else alias.name)
        return imports
    
    def _extract_constants(self, node: ast.Assign) -> List[str]:
        """Extract constant definitions."""
        constants = []
        for target in node.targets:
            if isinstance(target, ast.Name) and target.id.isupper():
                constants.append(target.id)
        return constants
    
    def _extract_dependencies(self, modules: List[ModuleInfo]) -> Set[str]:
        """Extract project dependencies from imports."""
        dependencies = set()
        for module in modules:
            for import_name in module.imports:
                # Extract top-level package name
                top_level = import_name.split('.')[0]
                if not top_level.startswith('.'):  # Skip relative imports
                    dependencies.add(top_level)
        return dependencies
    
    def _build_project_structure(self, modules: List[ModuleInfo]) -> Dict[str, Any]:
        """Build project structure tree."""
        structure = {}
        for module in modules:
            parts = module.name.split('.')
            current = structure
            for part in parts:
                if part not in current:
                    current[part] = {}
                current = current[part]
        return structure