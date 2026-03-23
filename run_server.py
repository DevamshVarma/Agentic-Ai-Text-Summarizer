#!/usr/bin/env python3
"""
Simple script to run the FastAPI server with UI
"""

import uvicorn
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

if __name__ == "__main__":
    print("🚀 Starting Agentic AI Workflow with Web UI...")
    
    # Check if API key is set
    api_key = os.getenv("ANTHROPIC_API_KEY")
    if not api_key or api_key == "your_api_key_here":
        print("⚠️  No Anthropic API key found - using fallback mode")
        print("   For full AI capabilities, set ANTHROPIC_API_KEY in .env file")
        print("   Get your API key from: https://console.anthropic.com/")
    else:
        print("✅ Anthropic API key found - using full AI agent")
    
    print("🌐 Web UI will be available at: http://localhost:8000")
    print("📖 API docs available at: http://localhost:8000/docs")
    print("🔧 Press Ctrl+C to stop the server")
    print()
    
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )