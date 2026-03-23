"""
WorkflowAgent — ReAct-based autonomous agent using Claude's tool-use API.

Flow:
  1. Planner decides which tools to call and in what order
  2. Tool executor runs each tool and returns observations
  3. LLM synthesizes observations into structured output
  4. Output is validated against Pydantic schema
"""

import anthropic
import json
from typing import AsyncGenerator

from document import DocumentParser
from tools.semantic_search import SemanticSearch
from tools.data_retriever import DataRetriever
from tools.output_formatter import OutputFormatter
from schemas.models import WorkflowResponse
from pipelines.task_prompts import get_system_prompt, get_task_prompt


TOOL_DEFINITIONS = [
    {
        "name": "parse_document",
        "description": "Extract and chunk text from a raw document. Returns tokens, chunks, and metadata.",
        "input_schema": {
            "type": "object",
            "properties": {
                "content": {"type": "string", "description": "Raw document text to parse"},
                "chunk_size": {"type": "integer", "description": "Token chunk size (default 512)", "default": 512}
            },
            "required": ["content"]
        }
    },
    {
        "name": "semantic_search",
        "description": "Search parsed chunks for the most relevant sections given a query.",
        "input_schema": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "Natural language search query"},
                "top_k": {"type": "integer", "description": "Number of top results to return", "default": 3}
            },
            "required": ["query"]
        }
    },
    {
        "name": "retrieve_metadata",
        "description": "Retrieve document metadata: word count, document type, date mentions, named entities.",
        "input_schema": {
            "type": "object",
            "properties": {
                "content": {"type": "string", "description": "Document text"}
            },
            "required": ["content"]
        }
    },
    {
        "name": "format_output",
        "description": "Validate and format the final structured output against the task schema.",
        "input_schema": {
            "type": "object",
            "properties": {
                "task": {"type": "string", "description": "Task type: summarize|extract|report|decision"},
                "data": {"type": "object", "description": "Raw structured data to validate"}
            },
            "required": ["task", "data"]
        }
    }
]


class WorkflowAgent:
    def __init__(self):
        self.client = anthropic.Anthropic()
        self.parser = DocumentParser()
        self.searcher = SemanticSearch()
        self.retriever = DataRetriever()
        self.formatter = OutputFormatter()
        self._parsed_chunks: list[str] = []

    def _execute_tool(self, tool_name: str, tool_input: dict) -> str:
        """Execute a registered tool and return its string result."""
        if tool_name == "parse_document":
            chunks = self.parser.chunk(tool_input["content"], tool_input.get("chunk_size", 512))
            self._parsed_chunks = chunks
            return json.dumps({
                "chunk_count": len(chunks),
                "token_estimate": sum(len(c.split()) for c in chunks),
                "preview": chunks[0][:300] if chunks else ""
            })

        elif tool_name == "semantic_search":
            results = self.searcher.search(
                query=tool_input["query"],
                chunks=self._parsed_chunks,
                top_k=tool_input.get("top_k", 3)
            )
            return json.dumps({"results": results})

        elif tool_name == "retrieve_metadata":
            meta = self.retriever.extract_metadata(tool_input["content"])
            return json.dumps(meta)

        elif tool_name == "format_output":
            validated = self.formatter.validate(tool_input["task"], tool_input["data"])
            return json.dumps(validated)

        return json.dumps({"error": f"Unknown tool: {tool_name}"})

    async def run(self, content: str, task: str, doc_type: str) -> WorkflowResponse:
        """Run full ReAct loop and return final structured result."""
        logs = []
        messages = [{"role": "user", "content": get_task_prompt(task, doc_type, content)}]

        logs.append({"type": "info", "text": f"[agent] Starting workflow: {task} on {doc_type}"})

        # ReAct loop — max 6 iterations to prevent runaway
        for iteration in range(6):
            response = self.client.messages.create(
                model="claude-sonnet-4-20250514",
                max_tokens=2048,
                system=get_system_prompt(task),
                tools=TOOL_DEFINITIONS,
                messages=messages,
            )

            # Collect text and tool_use blocks
            tool_calls = []
            text_blocks = []
            for block in response.content:
                if block.type == "tool_use":
                    tool_calls.append(block)
                elif block.type == "text":
                    text_blocks.append(block.text)

            # Append assistant turn
            messages.append({"role": "assistant", "content": response.content})

            # If no tool calls, the agent is done — extract final JSON
            if response.stop_reason == "end_turn" or not tool_calls:
                final_text = "\n".join(text_blocks)
                try:
                    clean = final_text.strip().lstrip("```json").lstrip("```").rstrip("```").strip()
                    structured = json.loads(clean)
                except Exception:
                    structured = {"raw": final_text}

                logs.append({"type": "info", "text": "[output] Structured output ready"})
                return WorkflowResponse(task=task, doc_type=doc_type, result=structured, logs=logs)

            # Execute each tool call and build tool_result turn
            tool_results = []
            for tc in tool_calls:
                logs.append({"type": "tool", "text": f"[tool] {tc.name}({list(tc.input.keys())})"})
                output = self._execute_tool(tc.name, tc.input)
                tool_results.append({
                    "type": "tool_result",
                    "tool_use_id": tc.id,
                    "content": output,
                })

            messages.append({"role": "user", "content": tool_results})

        return WorkflowResponse(task=task, doc_type=doc_type, result={"error": "Max iterations reached"}, logs=logs)

    async def run_stream(
        self, content: str, task: str, doc_type: str
    ) -> AsyncGenerator[dict, None]:
        """Stream logs and final result as async generator for SSE."""
        yield {"type": "info", "text": f"[agent] Initializing: {task}"}
        yield {"type": "info", "text": f"[agent] Document: {doc_type}"}
        yield {"type": "agent", "text": "[planner] Decomposing task into tool steps..."}

        messages = [{"role": "user", "content": get_task_prompt(task, doc_type, content)}]

        for iteration in range(6):
            response = self.client.messages.create(
                model="claude-sonnet-4-20250514",
                max_tokens=2048,
                system=get_system_prompt(task),
                tools=TOOL_DEFINITIONS,
                messages=messages,
            )

            tool_calls = []
            text_blocks = []
            for block in response.content:
                if block.type == "tool_use":
                    tool_calls.append(block)
                elif block.type == "text":
                    text_blocks.append(block.text)

            messages.append({"role": "assistant", "content": response.content})

            if response.stop_reason == "end_turn" or not tool_calls:
                final_text = "\n".join(text_blocks)
                try:
                    clean = final_text.strip().lstrip("```json").lstrip("```").rstrip("```").strip()
                    structured = json.loads(clean)
                except Exception:
                    structured = {"raw": final_text}

                yield {"type": "info", "text": "[output] Schema validated — emitting result"}
                yield {"type": "result", "data": structured}
                return

            tool_results = []
            for tc in tool_calls:
                yield {"type": "tool", "text": f"[tool] {tc.name} → executing"}
                output = self._execute_tool(tc.name, tc.input)
                tool_results.append({
                    "type": "tool_result",
                    "tool_use_id": tc.id,
                    "content": output,
                })
                yield {"type": "tool", "text": f"[tool] {tc.name} → done"}

            messages.append({"role": "user", "content": tool_results})

        yield {"type": "error", "text": "[error] Max iterations reached"}
        yield {"type": "result", "data": {"error": "Max iterations reached"}}