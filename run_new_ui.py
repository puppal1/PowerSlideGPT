# 2025-01-11 17:58:00 - Launcher script for new UI
"""
Launcher script for the new template-aware UI
"""

import subprocess
import sys
import os

def main():
    """Launch the new UI"""
    print("🚀 Launching PowerSlideGPT - Template-Aware System")
    print("=" * 60)
    
    # Check if we're in the right directory
    if not os.path.exists('app_new.py'):
        print("❌ Error: app_new.py not found in current directory")
        print("Please run this script from the PowerSlideGPT directory")
        return
    
    # Check if streamlit is available
    try:
        import streamlit
        print(f"✅ Streamlit found: {streamlit.__version__}")
    except ImportError:
        print("❌ Error: Streamlit not found")
        print("Please install streamlit: pip install streamlit")
        return
    
    print("🌐 Starting web interface...")
    print("📱 The interface will open in your default browser")
    print("🛑 Press Ctrl+C to stop the server")
    print("-" * 60)
    
    try:
        # Launch streamlit app
        subprocess.run([
            sys.executable, "-m", "streamlit", "run", "app_new.py",
            "--server.port", "8502",
            "--server.headless", "false"
        ])
    except KeyboardInterrupt:
        print("\n🛑 Server stopped by user")
    except Exception as e:
        print(f"❌ Error launching server: {e}")

if __name__ == "__main__":
    main()
