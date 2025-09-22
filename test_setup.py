#!/usr/bin/env python3
"""
Test script to verify Phase 1 setup
"""

import sys
from pathlib import Path

def test_project_structure():
    """Test that all required files and directories exist."""
    print("🧪 Testing Phase 1 Setup")
    print("=" * 30)
    
    required_files = [
        "pyproject.toml",
        "README.md",
        "env.example",
        ".gitignore",
        "setup.py",
        "src/__init__.py",
        "src/merchant_agent/__init__.py",
        "src/merchant_agent/data.py",
        "src/merchant_agent/main.py",
        "src/merchant_agent/models.py",
        "src/merchant_agent/services.py",
        "src/merchant_agent/routers.py",
        "scripts/shopping_agent.py"
    ]
    
    missing_files = []
    
    for file_path in required_files:
        if Path(file_path).exists():
            print(f"✅ {file_path}")
        else:
            print(f"❌ {file_path}")
            missing_files.append(file_path)
    
    if missing_files:
        print(f"\n❌ Missing {len(missing_files)} files")
        return False
    else:
        print(f"\n✅ All {len(required_files)} files present")
        return True

def test_data_import():
    """Test that the data module can be imported."""
    try:
        from src.merchant_agent.data import PRODUCTS
        print(f"✅ Data module imported successfully")
        print(f"📦 Found {len(PRODUCTS)} products in database")
        return True
    except ImportError as e:
        print(f"❌ Failed to import data module: {e}")
        return False

def main():
    """Run all tests."""
    print("🚀 AP2 + Stripe Integration - Phase 1 Setup Test")
    print("=" * 60)
    
    structure_ok = test_project_structure()
    data_ok = test_data_import()
    
    print("\n" + "=" * 60)
    if structure_ok and data_ok:
        print("🎉 Phase 1 setup is complete and working!")
        print("\n📋 Ready for Phase 2 implementation:")
        print("   - FastAPI application")
        print("   - AP2 protocol handlers")
        print("   - Stripe integration")
        print("   - Shopping agent")
        return True
    else:
        print("❌ Phase 1 setup has issues that need to be resolved")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
