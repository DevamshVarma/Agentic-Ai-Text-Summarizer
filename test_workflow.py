#!/usr/bin/env python3
"""
Simple test script to verify the workflow agent works
"""

import asyncio
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

async def test_workflow():
    """Test the workflow agent with sample content"""
    
    # Check if API key is set
    api_key = os.getenv("ANTHROPIC_API_KEY")
    if not api_key or api_key == "your_api_key_here":
        print("⚠️  Please set your ANTHROPIC_API_KEY in the .env file")
        return
    
    try:
        from agents.workflow_agent import WorkflowAgent
        
        # Sample document content
        sample_content = """
        Artificial Intelligence in Healthcare: A Comprehensive Analysis
        
        The integration of artificial intelligence (AI) in healthcare has revolutionized 
        medical diagnosis, treatment planning, and patient care. Machine learning algorithms 
        can now analyze medical images with accuracy comparable to experienced radiologists.
        
        Key Benefits:
        - Improved diagnostic accuracy
        - Faster processing of medical data
        - Personalized treatment recommendations
        - Reduced healthcare costs
        
        Challenges:
        - Data privacy concerns
        - Need for regulatory approval
        - Integration with existing systems
        - Training healthcare professionals
        
        The future of AI in healthcare looks promising, with potential applications in 
        drug discovery, robotic surgery, and predictive analytics for patient outcomes.
        """
        
        print("🤖 Testing Workflow Agent...")
        print("📄 Sample content: AI in Healthcare analysis")
        
        agent = WorkflowAgent()
        
        # Test summarization task
        print("\n📝 Testing summarization task...")
        result = await agent.run(
            content=sample_content,
            task="summarize",
            doc_type="research_paper"
        )
        
        print("✅ Summarization completed!")
        print(f"Result: {result.result}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error testing workflow: {e}")
        return False

if __name__ == "__main__":
    success = asyncio.run(test_workflow())
    if success:
        print("\n🎉 Workflow agent test completed successfully!")
    else:
        print("\n💥 Workflow agent test failed!")