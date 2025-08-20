#!/usr/bin/env python3
"""
Setup script for Review Scraper
"""

import subprocess
import sys
import os

def install_requirements():
    """Install required packages"""
    print("📦 Installing required packages...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✅ All packages installed successfully!")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Error installing packages: {e}")
        return False

def test_imports():
    """Test if all required modules can be imported"""
    print("🧪 Testing imports...")
    required_modules = [
        'requests',
        'bs4',
        'lxml',
        'selenium',
        'webdriver_manager',
        'dateutil'
    ]
    
    failed_imports = []
    for module in required_modules:
        try:
            __import__(module)
            print(f"  ✅ {module}")
        except ImportError:
            print(f"  ❌ {module}")
            failed_imports.append(module)
    
    if failed_imports:
        print(f"\n❌ Failed to import: {', '.join(failed_imports)}")
        return False
    else:
        print("\n✅ All imports successful!")
        return True

def main():
    print("🚀 Setting up Review Scraper...")
    print("=" * 50)
    
    # Check if requirements.txt exists
    if not os.path.exists('requirements.txt'):
        print("❌ requirements.txt not found!")
        sys.exit(1)
    
    # Install requirements
    if not install_requirements():
        sys.exit(1)
    
    # Test imports
    if not test_imports():
        print("\n⚠️  Some imports failed. You may need to install packages manually.")
        sys.exit(1)
    
    print("\n" + "=" * 50)
    print("🎉 Setup complete! You can now run the scraper:")
    print()
    print("Example usage:")
    print('  python review_scraper.py "Slack" "2023-01-01" "2023-12-31" g2')
    print()
    print("For help:")
    print("  python review_scraper.py --help")

if __name__ == "__main__":
    main()
