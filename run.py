#!/usr/bin/env python3
"""
CodeMentor AI - Professional VirtuHack Submission
================================================

A complete, professional-grade AI-powered programming tutor built with Python Flask.
This is a fully functional web application with modular architecture.

🎯 HACKATHON DEMO READY!

Features:
✅ Professional modular Flask architecture
✅ Intelligent language detection and code analysis
✅ Real-time error detection with educational feedback
✅ Student/Teacher role differentiation
✅ Professional UI/UX design
✅ Comprehensive analytics and progress tracking
✅ Robust error handling and fallbacks
"""

import os
import sys
import subprocess

def install_package(package):
    """Install a Python package using pip"""
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", package])
        return True
    except subprocess.CalledProcessError:
        return False

def check_and_install_dependencies():
    """Check and install required packages"""
    required_packages = [
        'flask',
        'flask-cors',
        'openai',
        'requests'
    ]
    
    for package in required_packages:
        try:
            if package == 'flask-cors':
                __import__('flask_cors')
            else:
                __import__(package)
            print(f"✅ {package.capitalize()} found")
        except ImportError:
            print(f"❌ {package.capitalize()} not found. Installing...")
            if install_package(package):
                print(f"✅ {package.capitalize()} installed successfully")
            else:
                print(f"⚠️  Failed to install {package}. Continuing without it...")

def main():
    print("🚀 CodeMentor AI - Professional Edition")
    print("=" * 60)
    print("🏆 MODULAR FLASK ARCHITECTURE")
    print("=" * 60)
    
    # Check Python version
    if sys.version_info < (3, 6):
        print("❌ Python 3.6+ required. Please upgrade Python.")
        return
    
    print(f"✅ Python {sys.version.split()[0]} detected")
    
    # Check dependencies
    print("\n📦 Checking dependencies...")
    check_and_install_dependencies()
    
    print("\n🎯 Starting Professional CodeMentor AI...")
    print("📝 Demo Accounts:")
    print("   👨‍🎓 Student: student@demo.com / demo123")
    print("   👩‍🏫 Teacher: teacher@demo.com / demo123")
    print("\n🌐 Application: http://localhost:5000")
    print("\n" + "=" * 60)
    print("🚀 LAUNCHING...")
    print("=" * 60)
    
    try:
        # Import the application factory
        from codementor_ai import create_app
        
        # Create the app
        app = create_app()
        
        print("✅ Application initialized successfully")
        print("🌟 CodeMentor AI is running!")
        print("📱 Open: http://localhost:5000")
        print("\n💡 Ctrl+C to stop")
        print("-" * 60)
        
        # Run the app
        app.run(debug=False, host='0.0.0.0', port=5000)
        
    except ImportError as e:
        print(f"❌ Import error: {e}")
        print("🔧 Make sure all files are in place")
    except Exception as e:
        print(f"❌ Error: {e}")
        print("🔧 Check the application structure")

if __name__ == '__main__':
    main()