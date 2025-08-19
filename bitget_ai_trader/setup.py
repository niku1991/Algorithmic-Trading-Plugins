#!/usr/bin/env python3
"""
Setup script for BitGet AI Trading System
"""

import subprocess
import sys
import os
from pathlib import Path

def install_requirements():
    """Install Python requirements"""
    print("📦 Installing Python dependencies...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✅ Python dependencies installed successfully!")
    except subprocess.CalledProcessError:
        print("❌ Failed to install Python dependencies")
        return False
    return True

def setup_redis():
    """Setup Redis server"""
    print("🔧 Setting up Redis...")
    
    # Check if Redis is already running
    try:
        import redis
        r = redis.Redis(host='localhost', port=6379, db=0)
        r.ping()
        print("✅ Redis is already running!")
        return True
    except:
        pass
    
    # Try to start Redis
    try:
        if os.name == 'nt':  # Windows
            print("⚠️ Please install and start Redis manually on Windows")
            print("Download from: https://redis.io/download")
        else:  # Linux/macOS
            subprocess.Popen(['redis-server'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            print("✅ Redis server started!")
        return True
    except:
        print("⚠️ Could not start Redis automatically. Please start it manually.")
        return False

def create_directories():
    """Create necessary directories"""
    print("📁 Creating directories...")
    
    directories = [
        'models',
        'logs',
        'data/cache',
        'backtests',
        'exports'
    ]
    
    for directory in directories:
        Path(directory).mkdir(parents=True, exist_ok=True)
    
    print("✅ Directories created!")

def setup_environment():
    """Setup environment file"""
    print("🔧 Setting up environment...")
    
    if not os.path.exists('.env'):
        # Copy example environment file
        with open('.env.example', 'r') as f:
            env_content = f.read()
        
        with open('.env', 'w') as f:
            f.write(env_content)
        
        print("✅ Environment file created from template")
        print("⚠️ Please edit .env file with your BitGet API credentials!")
    else:
        print("✅ Environment file already exists")

def validate_setup():
    """Validate the setup"""
    print("🔍 Validating setup...")
    
    # Check Python packages
    required_packages = ['pandas', 'numpy', 'scikit-learn', 'tensorflow', 'ccxt', 'streamlit']
    missing_packages = []
    
    for package in required_packages:
        try:
            __import__(package)
        except ImportError:
            missing_packages.append(package)
    
    if missing_packages:
        print(f"❌ Missing packages: {', '.join(missing_packages)}")
        return False
    
    # Check environment file
    if not os.path.exists('.env'):
        print("❌ Environment file not found")
        return False
    
    print("✅ Setup validation passed!")
    return True

def main():
    """Main setup function"""
    print("🚀 BitGet AI Trading System Setup")
    print("=" * 50)
    
    # Create directories
    create_directories()
    
    # Install requirements
    if not install_requirements():
        print("❌ Setup failed during dependency installation")
        return
    
    # Setup Redis
    setup_redis()
    
    # Setup environment
    setup_environment()
    
    # Validate setup
    if validate_setup():
        print("\n🎉 Setup completed successfully!")
        print("\n📋 Next Steps:")
        print("1. Edit .env file with your BitGet API credentials")
        print("2. Start with sandbox mode: BITGET_SANDBOX=true")
        print("3. Run analysis mode first: python main.py --mode analyze")
        print("4. Test with backtesting: python main.py --mode backtest")
        print("5. Start live trading: python main.py --mode live")
        print("\n🌐 Or launch the web dashboard:")
        print("python main.py --mode dashboard")
        print("\n⚠️ IMPORTANT: Always test in sandbox mode first!")
    else:
        print("❌ Setup validation failed. Please check the errors above.")

if __name__ == "__main__":
    main()