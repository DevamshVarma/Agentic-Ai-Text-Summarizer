#!/usr/bin/env python3
"""
Test the UI components without running the full server
"""

import os
import sys

def test_static_files():
    """Test if static files exist"""
    print("🧪 Testing UI Components...")
    
    static_files = [
        "static/index.html",
        "static/style.css", 
        "static/script.js"
    ]
    
    all_exist = True
    for file_path in static_files:
        if os.path.exists(file_path):
            size = os.path.getsize(file_path)
            print(f"✅ {file_path} - {size} bytes")
        else:
            print(f"❌ {file_path} - Missing")
            all_exist = False
    
    return all_exist

def test_imports():
    """Test if core modules can be imported"""
    print("\n🔍 Testing Core Imports...")
    
    try:
        from simple_standalone import SimpleWorkflowAgent
        print("✅ SimpleWorkflowAgent imported successfully")
        
        # Test basic functionality
        agent = SimpleWorkflowAgent()
        sample_text = "This is a test document for the agentic workflow system."
        
        result = agent.run_workflow(sample_text, "summarize", "general")
        print(f"✅ Workflow test completed - {len(result['logs'])} steps")
        
        return True
        
    except Exception as e:
        print(f"❌ Import error: {e}")
        return False

def test_web_structure():
    """Test if the web structure is correct"""
    print("\n🌐 Testing Web Structure...")
    
    # Check HTML structure
    try:
        with open("static/index.html", "r", encoding="utf-8") as f:
            html_content = f.read()
        
        required_elements = [
            "Agentic AI Workflow",
            "upload-area",
            "textInput",
            "taskSelect",
            "processBtn",
            "resultsDisplay"
        ]
        
        missing_elements = []
        for element in required_elements:
            if element not in html_content:
                missing_elements.append(element)
        
        if missing_elements:
            print(f"❌ Missing HTML elements: {missing_elements}")
            return False
        else:
            print("✅ All required HTML elements found")
            return True
            
    except Exception as e:
        print(f"❌ HTML structure error: {e}")
        return False

def main():
    """Run all tests"""
    print("🚀 Agentic AI Workflow - UI Test Suite")
    print("=" * 50)
    
    tests = [
        ("Static Files", test_static_files),
        ("Core Imports", test_imports),
        ("Web Structure", test_web_structure)
    ]
    
    results = []
    for test_name, test_func in tests:
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"❌ {test_name} failed with error: {e}")
            results.append((test_name, False))
    
    print("\n" + "=" * 50)
    print("📊 Test Results:")
    
    passed = 0
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"   {status} - {test_name}")
        if result:
            passed += 1
    
    print(f"\n🎯 Summary: {passed}/{len(results)} tests passed")
    
    if passed == len(results):
        print("\n🎉 All tests passed! The UI is ready to use.")
        print("\n🚀 To run the full application:")
        print("   1. Set ANTHROPIC_API_KEY in .env (optional)")
        print("   2. Install dependencies: pip install fastapi uvicorn")
        print("   3. Run: python run_server.py")
        print("   4. Open: http://localhost:8000")
    else:
        print(f"\n💥 {len(results) - passed} tests failed. Check the errors above.")

if __name__ == "__main__":
    main()