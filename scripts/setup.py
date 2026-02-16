#!/usr/bin/env python3
"""
Setup script for Lease Sherpa development environment.
"""

import os
import sys
from pathlib import Path


def create_directories():
    """Create necessary directories."""
    
    directories = [
        "data/vector_db",
        "data/templates", 
        "data/sample_leases",
        "output",
        "logs"
    ]
    
    for directory in directories:
        Path(directory).mkdir(parents=True, exist_ok=True)
        print(f"✅ Created directory: {directory}")


def create_env_file():
    """Create .env file if it doesn't exist."""
    
    env_file = Path(".env")
    
    if env_file.exists():
        print("⚠️  .env file already exists, skipping creation")
        return
    
    env_example = Path(".env.example") 
    
    if env_example.exists():
        # Copy from example
        content = env_example.read_text()
        env_file.write_text(content)
        print("✅ Created .env file from .env.example")
    else:
        # Create basic .env file
        env_content = """# Lease Sherpa Configuration
OPENAI_API_KEY=your_openai_api_key_here
MODEL_NAME=gpt-4-1106-preview
DEBUG=false
LOG_LEVEL=INFO
VECTOR_DB_PATH=./data/vector_db
CHUNK_SIZE=1000
CHUNK_OVERLAP=200
MAX_FILE_SIZE_MB=50
LETTER_TEMPLATES_PATH=./data/templates
OUTPUT_PATH=./output
"""
        env_file.write_text(env_content)
        print("✅ Created basic .env file")
    
    print("\n⚠️  Remember to update .env with your actual OpenAI API key!")


def check_dependencies():
    """Check if required dependencies are available."""
    
    required_packages = [
        "pydantic_ai",
        "pydantic", 
        "openai",
        "chromadb",
        "langchain",
        "pypdf",
        "python-docx",
        "click",
        "rich"
    ]
    
    missing_packages = []
    
    for package in required_packages:
        try:
            __import__(package.replace("-", "_"))
        except ImportError:
            missing_packages.append(package)
    
    if missing_packages:
        print("❌ Missing required packages:")
        for package in missing_packages:
            print(f"   - {package}")
        print("\nRun: uv sync")
        return False
    else:
        print("✅ All required packages are installed")
        return True


def setup_git_hooks():
    """Set up git hooks for development."""
    
    if not Path(".git").exists():
        print("⚠️  Not a git repository, skipping git hooks setup")
        return
    
    hooks_dir = Path(".git/hooks")
    pre_commit_hook = hooks_dir / "pre-commit"
    
    if pre_commit_hook.exists():
        print("⚠️  pre-commit hook already exists, skipping")
        return
    
    hook_content = """#!/bin/bash
# Pre-commit hook for Lease Sherpa

echo "Running pre-commit checks..."

# Run tests
echo "Running tests..."
uv run pytest --quiet
if [ $? -ne 0 ]; then
    echo "❌ Tests failed. Please fix before committing."
    exit 1
fi

# Run linting  
echo "Running linter..."
uv run ruff check src/ 
if [ $? -ne 0 ]; then
    echo "❌ Linting failed. Please fix before committing."
    exit 1
fi

# Run type checking
echo "Running type checker..."
uv run mypy src/ --ignore-missing-imports
if [ $? -ne 0 ]; then
    echo "❌ Type check failed. Please fix before committing."  
    exit 1
fi

echo "✅ All checks passed!"
"""
    
    pre_commit_hook.write_text(hook_content)
    pre_commit_hook.chmod(0o755)
    print("✅ Created pre-commit git hook")


def main():
    """Main setup function."""
    
    print("🏠 Setting up Lease Sherpa development environment...\n")
    
    # Check if we're in the right directory
    if not Path("pyproject.toml").exists():
        print("❌ pyproject.toml not found. Are you in the lease-sherpa directory?")
        sys.exit(1)
    
    # Create directories
    print("📁 Creating directories...")
    create_directories()
    print()
    
    # Create .env file
    print("⚙️  Setting up configuration...")
    create_env_file()
    print()
    
    # Check dependencies
    print("📦 Checking dependencies...")
    deps_ok = check_dependencies()
    print()
    
    # Setup git hooks
    print("🔧 Setting up development tools...")
    setup_git_hooks()
    print()
    
    # Final instructions
    print("🎉 Setup complete!")
    print("\n📋 Next steps:")
    
    if not deps_ok:
        print("1. Install dependencies: uv sync")
        print("2. Update .env with your OpenAI API key")
        print("3. Run: uv run lease-sherpa --help")
    else:
        print("1. Update .env with your OpenAI API key")
        print("2. Run: uv run lease-sherpa interactive")
        print("3. Try: uv run lease-sherpa analyze data/sample_leases/sample_lease_agreement.txt --type lease_agreement")
    
    print("\n📖 Documentation: README.md")
    print("🧪 Run tests: uv run pytest")
    print("💬 Interactive mode: uv run lease-sherpa interactive")


if __name__ == "__main__":
    main()