#!/usr/bin/env python3
"""
Standalone Agentic Workflow - Run without server dependencies
"""

import json
import os
from typing import Dict, Any, List
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Import our core components
from tools.document_parser import DocumentParser
from tools.semantic_search import SemanticSearch
from tools.data_retriever import DataRetriever
from tools.output_formatter import OutputFormatter


class StandaloneWorkflowAgent:
    """Simplified workflow agent that works without Anthropic API"""
    
    def __init__(self):
        self.parser = DocumentParser()
        self.searcher = SemanticSearch()
        self.retriever = DataRetriever()
        self.formatter = OutputFormatter()
        self._parsed_chunks: List[str] = []
    
    def run_mock_workflow(self, content: str, task: str, doc_type: str) -> Dict[str, Any]:
        """Run a mock workflow without API calls"""
        
        print(f"🤖 Starting mock workflow: {task} on {doc_type}")
        
        # Step 1: Parse document
        print("📄 Parsing document...")
        chunks = self.parser.chunk(content, chunk_size=100, overlap=20)
        self._parsed_chunks = chunks
        print(f"   Created {len(chunks)} chunks")
        
        # Step 2: Extract metadata
        print("🔍 Extracting metadata...")
        metadata = self.retriever.extract_metadata(content)
        print(f"   Found {metadata['statistics']['word_count']} words")
        
        # Step 3: Semantic search for relevant content
        print("🔎 Searching for relevant content...")
        if task == "summarize":
            query = "main points key information summary"
        elif task == "extract":
            query = "entities facts data numbers"
        elif task == "report":
            query = "analysis findings recommendations"
        else:
            query = "decision options alternatives"
        
        results = self.searcher.search(query, chunks, top_k=3)
        print(f"   Found {len(results)} relevant sections")
        
        # Step 4: Generate mock output based on task
        print("📝 Generating structured output...")
        if task == "summarize":
            output = self._generate_mock_summary(content, metadata, results)
        elif task == "extract":
            output = self._generate_mock_extraction(content, metadata, results)
        elif task == "report":
            output = self._generate_mock_report(content, metadata, results)
        else:
            output = self._generate_mock_decision(content, metadata, results)
        
        # Step 5: Validate output
        print("✅ Validating output...")
        validated = self.formatter.validate(task, output)
        
        return {
            "task": task,
            "doc_type": doc_type,
            "result": validated,
            "metadata": {
                "chunks_processed": len(chunks),
                "word_count": metadata['statistics']['word_count'],
                "relevant_sections": len(results)
            }
        }
    
    def _generate_mock_summary(self, content: str, metadata: Dict, results: List) -> Dict[str, Any]:
        """Generate a mock summary"""
        # Extract first sentence as title
        sentences = content.split('.')
        title = sentences[0].strip() if sentences else "Document Summary"
        
        # Use top search results for key points
        key_points = []
        for result in results[:3]:
            chunk = result['chunk']
            # Extract meaningful phrases
            sentences = chunk.split('.')
            for sentence in sentences[:2]:
                if len(sentence.strip()) > 20:
                    key_points.append(sentence.strip())
        
        return {
            "title": title,
            "executive_summary": f"This document discusses {title.lower()} with {metadata['statistics']['word_count']} words covering key aspects of the topic.",
            "key_points": key_points[:5],
            "word_count": metadata['statistics']['word_count'],
            "confidence_score": 0.75
        }
    
    def _generate_mock_extraction(self, content: str, metadata: Dict, results: List) -> Dict[str, Any]:
        """Generate mock extraction"""
        return {
            "entities": metadata.get('entities', {}),
            "key_facts": [result['chunk'][:100] + "..." for result in results[:3]],
            "dates": metadata.get('dates', []),
            "numbers": [{"value": metadata['statistics']['word_count'], "context": "total words"}],
            "metadata": metadata['statistics']
        }
    
    def _generate_mock_report(self, content: str, metadata: Dict, results: List) -> Dict[str, Any]:
        """Generate mock report"""
        return {
            "title": "Analysis Report",
            "sections": [
                {"title": "Overview", "content": f"Document contains {metadata['statistics']['word_count']} words"},
                {"title": "Key Findings", "content": results[0]['chunk'][:200] if results else "No specific findings"},
                {"title": "Analysis", "content": "Based on the document content, several important themes emerge."}
            ],
            "recommendations": [
                "Review the key findings section",
                "Consider the implications of the analysis",
                "Follow up on identified action items"
            ],
            "risk_assessment": "Low to moderate risk based on available information",
            "next_steps": ["Detailed review", "Stakeholder consultation", "Implementation planning"]
        }
    
    def _generate_mock_decision(self, content: str, metadata: Dict, results: List) -> Dict[str, Any]:
        """Generate mock decision analysis"""
        return {
            "decision_question": "What is the best course of action based on this document?",
            "options": [
                {"name": "Option A", "description": "Proceed with current approach", "pros": ["Low risk"], "cons": ["Limited impact"]},
                {"name": "Option B", "description": "Implement changes", "pros": ["Higher impact"], "cons": ["More resources needed"]}
            ],
            "recommendation": "Option B - Implement changes for better outcomes",
            "reasoning": "Based on the document analysis, implementing changes would provide better long-term value",
            "confidence": 0.8,
            "risks": ["Resource constraints", "Timeline pressure"]
        }


def main():
    """Main function to run the standalone workflow"""
    
    print("🚀 Agentic AI Workflow - Standalone Mode")
    print("=" * 50)
    
    # Sample document content
    sample_content = """
    Digital Transformation Strategy for Healthcare Organizations
    
    The healthcare industry is undergoing a significant digital transformation. 
    Organizations must adapt to new technologies, changing patient expectations, 
    and evolving regulatory requirements. This document outlines key strategies 
    for successful digital transformation in healthcare settings.
    
    Key Areas of Focus:
    1. Electronic Health Records (EHR) optimization
    2. Telemedicine platform implementation
    3. Data analytics and AI integration
    4. Cybersecurity enhancement
    5. Staff training and change management
    
    Implementation Timeline:
    - Phase 1 (Months 1-3): EHR system upgrade
    - Phase 2 (Months 4-6): Telemedicine rollout
    - Phase 3 (Months 7-9): AI analytics deployment
    - Phase 4 (Months 10-12): Security and training
    
    Expected Outcomes:
    - 30% improvement in patient satisfaction
    - 25% reduction in administrative costs
    - 40% increase in operational efficiency
    - Enhanced data security and compliance
    
    Budget Requirements:
    - Technology infrastructure: $2.5M
    - Software licensing: $800K
    - Training and support: $600K
    - Total investment: $3.9M
    
    Contact Information:
    Project Manager: sarah.johnson@healthcare.org
    Technical Lead: mike.chen@healthcare.org
    Website: https://digital-health-transformation.org
    """
    
    # Initialize agent
    agent = StandaloneWorkflowAgent()
    
    # Test different task types
    tasks = ["summarize", "extract", "report", "decision"]
    
    for task in tasks:
        print(f"\n{'='*20} {task.upper()} TASK {'='*20}")
        
        try:
            result = agent.run_mock_workflow(
                content=sample_content,
                task=task,
                doc_type="business_report"
            )
            
            print(f"\n📊 Results for {task}:")
            print(f"   Task: {result['task']}")
            print(f"   Document Type: {result['doc_type']}")
            print(f"   Chunks Processed: {result['metadata']['chunks_processed']}")
            print(f"   Word Count: {result['metadata']['word_count']}")
            
            # Display key results
            if task == "summarize":
                print(f"   Title: {result['result']['title']}")
                print(f"   Key Points: {len(result['result']['key_points'])}")
            elif task == "extract":
                print(f"   Entities Found: {len(result['result']['entities'])}")
                print(f"   Key Facts: {len(result['result']['key_facts'])}")
            elif task == "report":
                print(f"   Report Sections: {len(result['result']['sections'])}")
                print(f"   Recommendations: {len(result['result']['recommendations'])}")
            else:
                print(f"   Options Analyzed: {len(result['result']['options'])}")
                print(f"   Confidence: {result['result']['confidence']}")
            
            print("   ✅ Task completed successfully")
            
        except Exception as e:
            print(f"   ❌ Error in {task} task: {e}")
    
    print(f"\n{'='*60}")
    print("🎉 Standalone workflow demonstration completed!")
    print("\n💡 This demonstrates the core agentic workflow capabilities:")
    print("   • Document parsing and chunking")
    print("   • Semantic search for relevant content")
    print("   • Metadata extraction")
    print("   • Task-specific output generation")
    print("   • Output validation and formatting")
    print("\n🔗 To use with real AI:")
    print("   1. Set ANTHROPIC_API_KEY in .env file")
    print("   2. Use the full WorkflowAgent with API calls")
    print("   3. Run the FastAPI server for web interface")


if __name__ == "__main__":
    main()