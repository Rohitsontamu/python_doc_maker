#!/usr/bin/env python3
"""
Test script for the Python Document Generator.

This script demonstrates how to use the document generator
and tests it on the example module.
"""

import sys
import os
from pathlib import Path

# Add the src directory to the path so we can import our modules
sys.path.insert(0, str(Path(__file__).parent / "src"))

from src.config import Config
from src.analyzer import CodeAnalyzer
from src.generator import DocumentGenerator
from src.utils import setup_logging


def test_basic_functionality():
    """Test basic functionality of the document generator."""
    print("🧪 Testing Python Document Generator")
    print("=" * 50)
    
    # Setup logging
    setup_logging(verbose=True)
    
    # Test configuration
    print("\n1. Testing Configuration...")
    config = Config(
        project_name="Test Project",
        include_private=True,
        output_format="all"
    )
    print(f"   ✅ Config created: {config.project_name}")
    
    # Test analyzer
    print("\n2. Testing Code Analysis...")
    analyzer = CodeAnalyzer(config)
    
    # Analyze the examples directory
    examples_dir = Path(__file__).parent / "examples"
    analysis = analyzer.analyze_project(examples_dir)
    
    print(f"   ✅ Found {len(analysis.modules)} modules")
    for module in analysis.modules:
        print(f"      📄 {module.name} ({len(module.classes)} classes, {len(module.functions)} functions)")
    
    # Test generator
    print("\n3. Testing Documentation Generation...")
    generator = DocumentGenerator(config)
    
    output_dir = Path(__file__).parent / "test_output"
    generated_files = generator.generate(analysis, output_dir)
    
    print(f"   ✅ Generated {len(generated_files)} files:")
    for file_path in generated_files:
        file_size = file_path.stat().st_size if file_path.exists() else 0
        print(f"      📄 {file_path.name} ({file_size} bytes)")
    
    print("\n4. Testing Project Structure...")
    print("   📁 Project Dependencies:")
    for dep in sorted(analysis.dependencies):
        if not dep.startswith('_'):
            print(f"      📦 {dep}")
    
    print(f"\n✅ Test completed successfully!")
    print(f"📁 Output directory: {output_dir.resolve()}")
    
    return output_dir


def demonstrate_cli_usage():
    """Demonstrate CLI usage examples."""
    print("\n" + "=" * 50)
    print("📋 CLI Usage Examples")
    print("=" * 50)
    
    examples = [
        "# Basic usage - generate Markdown docs",
        "python main.py examples/",
        "",
        "# Generate HTML documentation",
        "python main.py examples/ --format html --output html_docs/",
        "",
        "# Include private methods and use verbose output",
        "python main.py examples/ --include-private --verbose",
        "",
        "# Generate all formats with custom config",
        "python main.py examples/ --format all --config config.json",
        "",
        "# Dry run to see what would be processed",
        "python main.py examples/ --dry-run",
        "",
        "# Exclude patterns",
        "python main.py examples/ --exclude '*test*' '__pycache__'",
    ]
    
    for example in examples:
        print(f"  {example}")


def test_with_real_project():
    """Test the generator with the short_url project."""
    print("\n" + "=" * 50)
    print("🚀 Testing with Real Project (short_url)")
    print("=" * 50)
    
    # Path to the short_url project
    short_url_path = Path(__file__).parent.parent / "short_url"
    
    if not short_url_path.exists():
        print("   ⚠️  Short URL project not found, skipping real project test")
        return
    
    print(f"   📂 Analyzing project: {short_url_path}")
    
    # Configure for real project
    config = Config(
        project_name="Short URL Service",
        project_description="A URL shortening service with web interface",
        include_private=False,
        output_format="markdown"
    )
    
    # Analyze the project
    analyzer = CodeAnalyzer(config)
    analysis = analyzer.analyze_project(short_url_path)
    
    print(f"   ✅ Analysis complete:")
    print(f"      📄 Modules: {len(analysis.modules)}")
    
    total_classes = sum(len(module.classes) for module in analysis.modules)
    total_functions = sum(len(module.functions) for module in analysis.modules)
    
    print(f"      🏗️  Classes: {total_classes}")
    print(f"      ⚙️  Functions: {total_functions}")
    print(f"      📦 Dependencies: {len(analysis.dependencies)}")
    
    # Generate documentation
    generator = DocumentGenerator(config)
    output_dir = Path(__file__).parent / "short_url_docs"
    generated_files = generator.generate(analysis, output_dir)
    
    print(f"   ✅ Generated documentation:")
    print(f"      📁 Output: {output_dir.resolve()}")
    print(f"      📄 Files: {len(generated_files)}")
    
    return output_dir


if __name__ == "__main__":
    try:
        # Test basic functionality
        output_dir = test_basic_functionality()
        
        # Show CLI examples
        demonstrate_cli_usage()
        
        # Test with real project
        test_with_real_project()
        
        print("\n" + "🎉" * 20)
        print("All tests completed successfully!")
        print("🎉" * 20)
        
        print(f"\n📖 Check the generated documentation:")
        print(f"   • Markdown: {output_dir / 'README.md'}")
        print(f"   • HTML: {output_dir / 'html' / 'index.html'}")
        print(f"   • JSON: {output_dir / 'documentation.json'}")
        
    except Exception as e:
        print(f"\n❌ Test failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)