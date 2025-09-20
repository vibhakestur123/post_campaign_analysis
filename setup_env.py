#!/usr/bin/env python3
"""
Setup script for Campaign Analysis Chatbot
"""

import os
import sys

def setup_environment():
    """Setup environment for the chatbot"""
    print("🚀 Setting up Campaign Analysis Chatbot...")
    
    # Check if .env file exists
    if not os.path.exists('.env'):
        print("📝 Creating .env file from template...")
        
        # Copy from .env.example if it exists
        if os.path.exists('.env.example'):
            with open('.env.example', 'r') as f:
                content = f.read()
            
            with open('.env', 'w') as f:
                f.write(content)
            
            print("✅ .env file created from template")
            print("⚠️  Please edit .env file with your actual API keys and Databricks credentials")
        else:
            print("❌ .env.example file not found")
            return False
    else:
        print("✅ .env file already exists")
    
    # Check Python version
    if sys.version_info < (3, 8):
        print("❌ Python 3.8 or higher is required")
        return False
    else:
        print(f"✅ Python version: {sys.version}")
    
    # Check required packages
    required_packages = [
        'streamlit',
        'pandas', 
        'plotly',
        'databricks-sql-connector',
        'anthropic',
        'langchain',
        'python-dotenv'
    ]
    
    missing_packages = []
    for package in required_packages:
        try:
            __import__(package.replace('-', '_'))
            print(f"✅ {package}")
        except ImportError:
            missing_packages.append(package)
            print(f"❌ {package} - not installed")
    
    if missing_packages:
        print(f"\n📦 Installing missing packages: {', '.join(missing_packages)}")
        os.system(f"pip install {' '.join(missing_packages)}")
    
    print("\n🎉 Setup complete!")
    print("\nNext steps:")
    print("1. Edit .env file with your API keys and Databricks credentials")
    print("2. Run: python test_databricks.py (to test Databricks connection)")
    print("3. Run: streamlit run app.py (to start the application)")
    
    return True

if __name__ == "__main__":
    setup_environment()
