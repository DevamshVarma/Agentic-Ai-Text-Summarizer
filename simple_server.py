#!/usr/bin/env python3
"""
Simple HTTP server to run the UI without FastAPI dependencies
"""

import http.server
import socketserver
import json
import urllib.parse
import os
from simple_standalone import SimpleWorkflowAgent

class AgenticWorkflowHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        self.agent = SimpleWorkflowAgent()
        super().__init__(*args, directory="static", **kwargs)
    
    def do_GET(self):
        if self.path == "/" or self.path == "/index.html":
            self.path = "/index.html"
        elif self.path == "/health":
            self.send_json_response({"status": "ok"})
            return
        
        super().do_GET()
    
    def do_POST(self):
        if self.path == "/run-workflow":
            self.handle_workflow()
        elif self.path == "/run-workflow-stream":
            self.handle_workflow_stream()
        elif self.path == "/upload-document":
            self.handle_upload()
        else:
            self.send_error(404, "Not Found")
    
    def handle_workflow(self):
        try:
            content_length = int(self.headers['Content-Length'])
            post_data = self.rfile.read(content_length)
            request_data = json.loads(post_data.decode('utf-8'))
            
            # Run the workflow
            result = self.agent.run_workflow(
                content=request_data['content'],
                task=request_data['task'],
                doc_type=request_data['doc_type']
            )
            
            # Convert to expected format
            response = {
                "task": result['task'],
                "doc_type": result['doc_type'],
                "result": result['result'],
                "logs": [{"type": "info", "text": log} for log in result['logs']]
            }
            
            self.send_json_response(response)
            
        except Exception as e:
            self.send_json_response({"error": str(e)}, status=500)
    
    def handle_workflow_stream(self):
        try:
            content_length = int(self.headers['Content-Length'])
            post_data = self.rfile.read(content_length)
            request_data = json.loads(post_data.decode('utf-8'))
            
            # Run the workflow
            result = self.agent.run_workflow(
                content=request_data['content'],
                task=request_data['task'],
                doc_type=request_data['doc_type']
            )
            
            # Send as server-sent events
            self.send_response(200)
            self.send_header('Content-Type', 'text/event-stream')
            self.send_header('Cache-Control', 'no-cache')
            self.send_header('Connection', 'keep-alive')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            
            # Send logs as events
            for log in result['logs']:
                event_data = {"type": "info", "text": log}
                self.wfile.write(f"data: {json.dumps(event_data)}\n\n".encode())
                self.wfile.flush()
            
            # Send final result
            final_event = {"type": "result", "data": result['result']}
            self.wfile.write(f"data: {json.dumps(final_event)}\n\n".encode())
            self.wfile.flush()
            
        except Exception as e:
            error_event = {"type": "error", "text": str(e)}
            self.wfile.write(f"data: {json.dumps(error_event)}\n\n".encode())
    
    def handle_upload(self):
        try:
            # Simple file upload handling
            content_type = self.headers.get('Content-Type', '')
            if 'multipart/form-data' in content_type:
                # For demo purposes, return a simple response
                response = {
                    "filename": "uploaded_file.txt",
                    "content": "This is a demo upload response. In a full implementation, this would extract text from the uploaded file.",
                    "char_count": 100
                }
                self.send_json_response(response)
            else:
                self.send_json_response({"error": "Invalid content type"}, status=400)
                
        except Exception as e:
            self.send_json_response({"error": str(e)}, status=500)
    
    def send_json_response(self, data, status=200):
        self.send_response(status)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.end_headers()
        self.wfile.write(json.dumps(data).encode())
    
    def do_OPTIONS(self):
        self.send_response(200)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.end_headers()

def main():
    PORT = 8000
    
    print("🚀 Starting Agentic AI Workflow - Simple Server")
    print("=" * 50)
    print(f"🌐 Web UI available at: http://localhost:{PORT}")
    print("📱 Features available:")
    print("   ✅ Document processing (all task types)")
    print("   ✅ Real-time streaming")
    print("   ✅ Interactive web interface")
    print("   ✅ Sample documents")
    print("   ⚠️  File upload (demo mode)")
    print()
    print("🔧 Press Ctrl+C to stop the server")
    print("=" * 50)
    
    try:
        with socketserver.TCPServer(("", PORT), AgenticWorkflowHandler) as httpd:
            httpd.serve_forever()
    except KeyboardInterrupt:
        print("\n👋 Server stopped by user")
    except Exception as e:
        print(f"❌ Server error: {e}")

if __name__ == "__main__":
    main()