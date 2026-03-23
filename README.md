# Agentic AI Workflow

An autonomous multi-step document processing pipeline using Claude's tool-use API and FastAPI.

## Features

- **Autonomous Agent**: ReAct-based workflow agent using Claude's tool-use capabilities
- **Multiple Task Types**: Summarization, extraction, reporting, and decision analysis
- **Document Processing**: PDF and text file upload support
- **Semantic Search**: Find relevant document sections using sentence transformers
- **Structured Output**: Validated responses using Pydantic schemas
- **Streaming API**: Real-time agent execution logs via Server-Sent Events

## Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Set Up API Key

Create a `.env` file and add your Anthropic API key:

```bash
ANTHROPIC_API_KEY=your_actual_api_key_here
```

Get your API key from: https://console.anthropic.com/

### 3. Run the Server

```bash
python run_server.py
```

The API will be available at: http://localhost:8000

### 4. Test the Workflow

```bash
python test_workflow.py
```

## API Endpoints

### POST /run-workflow
Execute agentic workflow on provided text content.

**Request Body:**
```json
{
  "content": "Your document text here...",
  "task": "summarize",
  "doc_type": "research_paper"
}
```

**Task Types:**
- `summarize`: Create structured summaries
- `extract`: Extract entities and key information
- `report`: Generate analytical reports
- `decision`: Support decision-making analysis

**Document Types:**
- `research_paper`
- `business_report`
- `legal_document`
- `technical_spec`
- `general`

### POST /run-workflow-stream
Stream agent execution logs as Server-Sent Events.

### POST /upload-document
Upload and extract text from PDF or TXT files.

### GET /health
Health check endpoint.

## Project Structure

```
├── agents/
│   ├── workflow_agent.py    # Main ReAct agent implementation
│   └── __init__.py
├── tools/
│   ├── document_parser.py   # Text chunking and PDF extraction
│   ├── semantic_search.py   # Semantic similarity search
│   ├── data_retriever.py    # Metadata and entity extraction
│   └── output_formatter.py  # Response validation
├── schemas/
│   └── models.py           # Pydantic models for API
├── pipelines/
│   └── task_prompts.py     # System and task prompts
├── main.py                 # FastAPI application
├── run_server.py          # Server startup script
└── test_workflow.py       # Test script
```

## How It Works

1. **Document Parsing**: Input text is chunked into overlapping segments
2. **Semantic Search**: Agent searches for relevant sections using queries
3. **Metadata Extraction**: Extracts entities, dates, and document statistics
4. **Tool Execution**: Agent autonomously calls tools based on task requirements
5. **Output Formatting**: Results are validated against task-specific schemas

## Example Usage

```python
from agents.workflow_agent import WorkflowAgent

agent = WorkflowAgent()

result = await agent.run(
    content="Your document content...",
    task="summarize",
    doc_type="research_paper"
)

print(result.result)
```

## API Documentation

Once the server is running, visit http://localhost:8000/docs for interactive API documentation.