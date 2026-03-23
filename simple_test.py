#!/usr/bin/env python3
"""
Simple test to check if the project components work
"""

def test_imports():
    """Test basic imports"""
    try:
        print("Testing basic imports...")
        
        # Test document parser
        from tools.document_parser import DocumentParser
        parser = DocumentParser()
        print("✅ DocumentParser imported successfully")
        
        # Test semantic search
        from tools.semantic_search import SemanticSearch
        searcher = SemanticSearch()
        print("✅ SemanticSearch imported successfully")
        
        # Test data retriever
        from tools.data_retriever import DataRetriever
        retriever = DataRetriever()
        print("✅ DataRetriever imported successfully")
        
        # Test output formatter
        from tools.output_formatter import OutputFormatter
        formatter = OutputFormatter()
        print("✅ OutputFormatter imported successfully")
        
        # Test schemas
        from schemas.models import WorkflowRequest, TaskType, DocumentType
        print("✅ Schemas imported successfully")
        
        return True
        
    except Exception as e:
        print(f"❌ Import error: {e}")
        return False

def test_basic_functionality():
    """Test basic functionality without API calls"""
    try:
        print("\nTesting basic functionality...")
        
        from tools.document_parser import DocumentParser
        from tools.semantic_search import SemanticSearch
        from tools.data_retriever import DataRetriever
        from tools.output_formatter import OutputFormatter
        
        # Test document parsing
        parser = DocumentParser()
        sample_text = "This is a test document. It has multiple sentences. We will test chunking."
        chunks = parser.chunk(sample_text, chunk_size=5, overlap=1)
        print(f"✅ Document chunking works: {len(chunks)} chunks created")
        
        # Test semantic search (fallback mode)
        searcher = SemanticSearch()
        results = searcher.search("test", chunks, top_k=2)
        print(f"✅ Semantic search works: {len(results)} results found")
        
        # Test data retrieval
        retriever = DataRetriever()
        metadata = retriever.extract_metadata(sample_text)
        print(f"✅ Metadata extraction works: {metadata['statistics']['word_count']} words")
        
        # Test output formatting
        formatter = OutputFormatter()
        test_data = {
            "title": "Test Summary",
            "executive_summary": "This is a test",
            "key_points": ["Point 1", "Point 2"],
            "word_count": 10,
            "confidence_score": 0.8
        }
        validated = formatter.validate("summarize", test_data)
        print(f"✅ Output formatting works: {validated['title']}")
        
        return True
        
    except Exception as e:
        print(f"❌ Functionality error: {e}")
        return False

if __name__ == "__main__":
    print("🧪 Running simple project tests...\n")
    
    imports_ok = test_imports()
    functionality_ok = test_basic_functionality()
    
    if imports_ok and functionality_ok:
        print("\n🎉 All basic tests passed!")
        print("📝 The project structure is working correctly.")
        print("💡 To run the full server, you'll need to:")
        print("   1. Set ANTHROPIC_API_KEY in .env file")
        print("   2. Install remaining dependencies")
        print("   3. Run: python run_server.py")
    else:
        print("\n💥 Some tests failed. Check the errors above.")