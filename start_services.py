#!/usr/bin/env python3
"""
Supply Chain AI Tools Launcher
Starts all three services: Main Supply Chain, Forecast, and Voice Query AI
"""

import subprocess
import sys
import os
import time
import webbrowser
from pathlib import Path

def start_service(name, path, port, command="python manage.py runserver"):
    """Start a Django service"""
    try:
        print(f"Starting {name} on port {port}...")
        
        # Change to the service directory
        os.chdir(path)
        
        # Start the service
        if sys.platform == "win32":
            # Windows
            subprocess.Popen([
                "cmd", "/k", f"{command} {port}"
            ], creationflags=subprocess.CREATE_NEW_CONSOLE)
        else:
            # Unix/Linux/Mac
            subprocess.Popen([
                "gnome-terminal", "--", "bash", "-c", 
                f"{command} {port}; exec bash"
            ])
        
        print(f"✓ {name} started successfully")
        return True
        
    except Exception as e:
        print(f"✗ Failed to start {name}: {e}")
        return False

def main():
    """Main launcher function"""
    print("=" * 60)
    print("🚀 SUPPLY CHAIN AI TOOLS LAUNCHER")
    print("=" * 60)
    print()
    
    # Define services
    base_path = Path(__file__).parent.absolute()
    
    services = [
        {
            "name": "Main Supply Chain Service",
            "path": str(base_path),
            "port": "8000",
            "url": "http://127.0.0.1:8000"
        },
        {
            "name": "Forecast Service",
            "path": str(base_path / "forecast 4am"),
            "port": "8001", 
            "url": "http://127.0.0.1:8001"
        },
        {
            "name": "Voice Query AI Service",
            "path": str(base_path / "voicequery-ai"),
            "port": "8002",
            "url": "http://127.0.0.1:8002"
        }
    ]
    
    # Start all services
    success_count = 0
    for service in services:
        if os.path.exists(service["path"]):
            if start_service(service["name"], service["path"], service["port"]):
                success_count += 1
            time.sleep(2)  # Wait between starts
        else:
            print(f"✗ Path not found: {service['path']}")
    
    print()
    print("=" * 60)
    print("📊 SERVICE STATUS")
    print("=" * 60)
    
    for service in services:
        print(f"• {service['name']}: {service['url']}")
    
    print()
    print(f"✓ {success_count}/{len(services)} services started")
    
    if success_count > 0:
        print()
        print("🌐 Opening main dashboard in browser...")
        time.sleep(3)
        webbrowser.open("http://127.0.0.1:8000")
    
    print()
    print("Press Ctrl+C to stop all services")
    
    try:
        # Keep the script running
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n👋 Shutting down services...")
        print("Note: You may need to manually close the service windows")

if __name__ == "__main__":
    main()
