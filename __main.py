#!/usr/bin/env python3
"""
Setup script for Lead Generator
This script helps set up the environment and validate API keys
"""

import os
import sys
import subprocess
from pathlib import Path

def check_python_version():
    """Check if Python version is 3.8+"""
    if sys.version_info < (3, 8):
        print("❌ Python 3.8 or higher is required")
        print(f"Current version: {sys.version}")
        return False
    print(f"✅ Python version: {sys.version.split()[0]}")
    return True

def install_dependencies():
    """Install required Python packages"""
    print("\n📦 Installing Python dependencies...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✅ Dependencies installed successfully")
        return True
    except subprocess.CalledProcessError:
        print("❌ Failed to install dependencies")
        return False

def install_playwright():
    """Install Playwright browsers"""
    print("\n🌐 Installing Playwright browsers...")
    try:
        subprocess.check_call([sys.executable, "-m", "playwright", "install"])
        print("✅ Playwright browsers installed successfully")
        return True
    except subprocess.CalledProcessError:
        print("❌ Failed to install Playwright browsers")
        return False

def setup_env_file():
    """Create .env file from template"""
    env_file = Path(".env")
    env_template = Path(".env.template")
    
    if env_file.exists():
        print("✅ .env file already exists")
        return True
    
    if not env_template.exists():
        print("❌ .env.template file not found")
        return False
    
    try:
        # Copy template to .env
        with open(env_template, 'r') as template:
            content = template.read()
        
        with open(env_file, 'w') as env:
            env.write(content)
        
        print("✅ .env file created from template")
        print("⚠️  Please edit .env file and add your API keys before running the application")
        return True
        
    except Exception as e:
        print(f"❌ Failed to create .env file: {e}")
        return False

def validate_env_file():
    """Validate that .env file has required keys"""
    env_file = Path(".env")
    if not env_file.exists():
        print("❌ .env file not found")
        return False
    
    required_keys = ["GEMINI_API_KEY", "APOLLO_API_KEY", "BROWSERLESS_API_KEY"]
    
    try:
        with open(env_file, 'r') as f:
            content = f.read()
        
        missing_keys = []
        placeholder_keys = []
        
        for key in required_keys:
            if key not in content:
                missing_keys.append(key)
            elif f"{key}=your_" in content or f"{key}=" in content and f"{key}=\n" in content:
                placeholder_keys.append(key)
        
        if missing_keys:
            print(f"❌ Missing keys in .env file: {', '.join(missing_keys)}")
            return False
        
        if placeholder_keys:
            print(f"⚠️  Placeholder values detected for: {', '.join(placeholder_keys)}")
            print("   Please replace with actual API keys")
            return False
        
        print("✅ .env file appears to be properly configured")
        return True
        
    except Exception as e:
        print(f"❌ Error reading .env file: {e}")
        return False

def create_directories():
    """Create necessary directories"""
    directories = ["reports"]
    
    for directory in directories:
        path = Path(directory)
        path.mkdir(exist_ok=True)
        print(f"✅ Directory created/verified: {directory}/")
    
    return True

def main():
    """Main setup function"""
    print("🚀 Lead Generator Setup Script")
    print("=" * 50)
    
    success = True
    
    # Check Python version
    success &= check_python_version()
    
    # Install dependencies
    success &= install_dependencies()
    
    # Install Playwright
    success &= install_playwright()
    
    # Setup environment file
    success &= setup_env_file()
    
    # Create directories
    success &= create_directories()
    
    print("\n" + "=" * 50)
    
    if success:
        print("🎉 Setup completed successfully!")
        print("\n📋 Next steps:")
        print("1. Edit the .env file and add your API keys")
        print("2. Run: python lead_generator.py")
        
        print("\n🔗 API Key Resources:")
        print("- Gemini API: https://makersuite.google.com/app/apikey")
        print("- Apollo.io API: https://app.apollo.io/#/settings/integrations/api")
        print("- Browserless.io: https://www.browserless.io/")
        
    else:
        print("❌ Setup encountered errors. Please fix the issues above and try again.")
        sys.exit(1)

if __name__ == "__main__":
    main()