#!/usr/bin/env python3
"""
Setup script for AP2 + Stripe Integration Project
This script helps set up the project environment for Phase 1.
"""

import os
import subprocess
import sys
from pathlib import Path

def run_command(command, description):
    """Run a command and handle errors."""
    print(f"🔄 {description}...")
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print(f"✅ {description} completed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ {description} failed: {e.stderr}")
        return False

def check_uv_installed():
    """Check if uv is installed."""
    try:
        subprocess.run(["uv", "--version"], check=True, capture_output=True)
        return True
    except (subprocess.CalledProcessError, FileNotFoundError):
        return False

def install_uv():
    """Install uv if not already installed."""
    if check_uv_installed():
        print("✅ uv is already installed")
        return True
    
    print("📦 Installing uv...")
    install_command = "curl -LsSf https://astral.sh/uv/install.sh | sh"
    return run_command(install_command, "Installing uv")

def setup_environment():
    """Set up the project environment."""
    print("🚀 Setting up AP2 + Stripe Integration Project")
    print("=" * 50)
    
    # Check if we're in the right directory
    if not Path("pyproject.toml").exists():
        print("❌ Please run this script from the project root directory")
        return False
    
    # Install uv if needed
    if not install_uv():
        return False
    
    # Install dependencies
    commands = [
        ("uv sync", "Installing core dependencies"),
        ("uv sync --extra dev", "Installing development dependencies"),
        ("uv sync --extra nlp", "Installing NLP dependencies")
    ]
    
    for command, description in commands:
        if not run_command(command, description):
            return False
    
    # Create .env file if it doesn't exist
    if not Path(".env").exists():
        if Path("env.example").exists():
            run_command("cp env.example .env", "Creating .env file from template")
            print("📝 Please edit .env file with your API keys")
        else:
            print("⚠️  env.example not found, please create .env manually")
    
    print("\n🎉 Setup completed successfully!")
    print("\n📋 Next steps:")
    print("1. Edit .env file with your API keys")
    print("2. Run: uv run uvicorn src.merchant_agent.main:app --reload")
    print("3. Visit: http://localhost:8000")
    
    return True

if __name__ == "__main__":
    success = setup_environment()
    sys.exit(0 if success else 1)
