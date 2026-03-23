"""
Agentic AI Workflow - FastAPI Backend
Autonomous multi-step document processing pipeline using Claude's tool-use API
"""

from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
import json
import asyncio
import os

from agents.workflow_agent import WorkflowAgent
from schemas.models import WorkflowRequest, WorkflowResponse

app = FastAPI(title="Agentic AI Workflow API", version="1.0.0")

# Mount static files
app.mount("/static", StaticFiles(directory="static"), name="static")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

agent = WorkflowAgent()


@app.get("/")
async def read_root():
    """Serve the main UI"""
    return FileResponse('static/index.html')


@app.post("/run-workflow", response_model=WorkflowResponse)
async def run_workflow(request: WorkflowRequest):
    """Execute agentic workflow on provided text content."""
    try:
        result = await agent.run(
            content=request.content,
            task=request.task,
            doc_type=request.doc_type,
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/run-workflow-stream")
async def run_workflow_stream(request: WorkflowRequest):
    """Stream agent execution logs as server-sent events."""
    async def event_generator():
        async for log_line in agent.run_stream(
            content=request.content,
            task=request.task,
            doc_type=request.doc_type,
        ):
            yield f"data: {json.dumps(log_line)}\n\n"
            await asyncio.sleep(0)

    return StreamingResponse(event_generator(), media_type="text/event-stream")


@app.post("/upload-document")
async def upload_document(file: UploadFile = File(...)):
    """Upload and extract text from PDF or TXT document."""
    from tools.document_parser import DocumentParser
    parser = DocumentParser()
    text = await parser.extract_from_upload(file)
    return {"filename": file.filename, "content": text, "char_count": len(text)}


@app.get("/health")
def health():
    return {"status": "ok"}


# Fallback agent for when Anthropic API is not available
class FallbackAgent:
    def __init__(self):
        from simple_standalone import SimpleWorkflowAgent
        self.simple_agent = SimpleWorkflowAgent()
    
    async def run(self, content: str, task: str, doc_type: str) -> WorkflowResponse:
        """Run fallback workflow without API"""
        try:
            result = self.simple_agent.run_workflow(content, task, doc_type)
            return WorkflowResponse(
                task=result['task'],
                doc_type=result['doc_type'],
                result=result['result'],
                logs=[{"type": "info", "text": log} for log in result['logs']]
            )
        except Exception as e:
            return WorkflowResponse(
                task=task,
                doc_type=doc_type,
                result={"error": str(e)},
                logs=[{"type": "error", "text": f"Fallback error: {str(e)}"}]
            )
    
    async def run_stream(self, content: str, task: str, doc_type: str):
        """Stream fallback workflow"""
        try:
            result = self.simple_agent.run_workflow(content, task, doc_type)
            
            # Simulate streaming by yielding logs
            for log in result['logs']:
                yield {"type": "info", "text": log}
                await asyncio.sleep(0.1)
            
            # Yield final result
            yield {"type": "result", "data": result['result']}
            
        except Exception as e:
            yield {"type": "error", "text": f"Fallback error: {str(e)}"}


# Check if we should use fallback agent
try:
    import anthropic
    api_key = os.getenv("ANTHROPIC_API_KEY")
    if not api_key or api_key == "your_api_key_here":
        print("⚠️  No Anthropic API key found, using fallback agent")
        agent = FallbackAgent()
    else:
        print("✅ Using Anthropic API agent")
except ImportError:
    print("⚠️  Anthropic library not available, using fallback agent")
    agent = FallbackAgent()