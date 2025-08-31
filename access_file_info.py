#!/usr/bin/env python3
"""
File access information and simple HTTP server setup
"""
import os
import webbrowser
from http.server import HTTPServer, SimpleHTTPRequestHandler
import threading

def file_info():
    """Display file information"""
    pdf_files = [
        "/app/AI_Threat_Detection_System_Documentation_Professional.pdf",
        "/app/AI_Threat_Detection_System_Documentation.pdf"
    ]
    
    print("=" * 60)
    print("📄 AI THREAT DETECTION SYSTEM - DOCUMENTATION FILES")
    print("=" * 60)
    
    for pdf_path in pdf_files:
        if os.path.exists(pdf_path):
            file_size = os.path.getsize(pdf_path)
            print(f"📁 File: {os.path.basename(pdf_path)}")
            print(f"📂 Full Path: {pdf_path}")
            print(f"📊 Size: {file_size / 1024:.1f} KB")
            print(f"✅ Status: Available")
            print("-" * 50)
        else:
            print(f"❌ File not found: {pdf_path}")
    
    print("\n🔗 ACCESS METHODS:")
    print("1. Use Emergent platform's file download feature")
    print("2. Look for 'Files' or 'Download' button in your interface")
    print("3. Navigate to /app/ directory in file browser")
    print("4. Download: AI_Threat_Detection_System_Documentation_Professional.pdf")
    
    print(f"\n📝 Current working directory: {os.getcwd()}")
    print(f"📋 Available files in /app/:")
    
    try:
        files = [f for f in os.listdir('/app') if f.endswith('.pdf')]
        for file in files:
            print(f"   • {file}")
    except Exception as e:
        print(f"   Error listing files: {e}")

def start_simple_server():
    """Start a simple HTTP server to serve files"""
    try:
        os.chdir('/app')
        server = HTTPServer(('localhost', 8000), SimpleHTTPRequestHandler)
        print(f"\n🌐 Starting simple HTTP server at http://localhost:8000")
        print(f"📂 Serving files from: /app/")
        print(f"🔗 PDF URL: http://localhost:8000/AI_Threat_Detection_System_Documentation_Professional.pdf")
        print("⚠️  Note: This may not work in containerized environments")
        
        # Start server in background
        server_thread = threading.Thread(target=server.serve_forever)
        server_thread.daemon = True
        server_thread.start()
        
        return server
    except Exception as e:
        print(f"❌ Could not start HTTP server: {e}")
        return None

if __name__ == "__main__":
    file_info()
    
    # Optionally start HTTP server
    response = input("\n❓ Try to start local HTTP server? (y/n): ").lower().strip()
    if response == 'y':
        server = start_simple_server()
        if server:
            input("Press Enter to stop server...")
            server.shutdown()