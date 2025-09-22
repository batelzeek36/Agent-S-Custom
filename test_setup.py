#!/usr/bin/env python3
"""
Test script to verify the UI-TARS MLX + OpenAI GPT-4o setup
"""

import requests
import os
import json

def test_openai_connection():
    """Test OpenAI API connection"""
    try:
        import openai
        client = openai.OpenAI(api_key=os.environ.get('OPENAI_API_KEY'))
        
        # Test a simple completion
        response = client.chat.completions.create(
            model="gpt-4o",
            messages=[{"role": "user", "content": "Say 'OpenAI connection successful'"}],
            max_tokens=10
        )
        
        print("✓ OpenAI GPT-4o connection successful")
        print(f"  Response: {response.choices[0].message.content}")
        return True
    except Exception as e:
        print(f"✗ OpenAI connection failed: {e}")
        return False

def test_mlx_server():
    """Test MLX server connection and model loading"""
    try:
        # Test health endpoint
        health_response = requests.get("http://localhost:8000/health", timeout=5)
        if health_response.status_code == 200:
            print("✓ MLX server health check passed")
        else:
            print(f"✗ MLX server health check failed: {health_response.status_code}")
            return False
        
        # Test model generation
        payload = {
            "model": "portalAI/UI-TARS-1.5-7B-mlx-bf16",
            "prompt": "Describe what you see in this UI screenshot.",
            "max_tokens": 20
        }
        
        gen_response = requests.post("http://localhost:8000/generate", json=payload, timeout=30)
        if gen_response.status_code == 200:
            result = gen_response.json()
            print("✓ MLX UI-TARS model generation successful")
            print(f"  Response: {result.get('response', 'No response field')}")
            return True
        else:
            print(f"✗ MLX model generation failed: {gen_response.status_code}")
            print(f"  Error: {gen_response.text}")
            return False
            
    except Exception as e:
        print(f"✗ MLX server test failed: {e}")
        return False

def test_agent_s_import():
    """Test if Agent S can be imported"""
    try:
        import gui_agents
        print("✓ gui-agents package imported successfully")
        return True
    except Exception as e:
        print(f"✗ gui-agents import failed: {e}")
        return False

def main():
    print("🧪 Testing UI-TARS MLX + OpenAI GPT-4o Setup")
    print("=" * 50)
    
    # Set environment variables
    os.environ['OPENAI_API_KEY'] = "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"
    
    tests = [
        ("OpenAI GPT-4o Connection", test_openai_connection),
        ("MLX Server & UI-TARS Model", test_mlx_server),
        ("Agent S Import", test_agent_s_import)
    ]
    
    results = []
    for test_name, test_func in tests:
        print(f"\n🔍 Testing {test_name}...")
        result = test_func()
        results.append((test_name, result))
    
    print("\n" + "=" * 50)
    print("📊 Test Results Summary:")
    
    all_passed = True
    for test_name, passed in results:
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"  {status}: {test_name}")
        if not passed:
            all_passed = False
    
    if all_passed:
        print("\n🎉 All tests passed! Your setup is ready to use.")
        print("\nTo run Agent S:")
        print("agent_s --provider openai --model gpt-4o --ground_provider openai --ground_url http://localhost:8000 --ground_model portalAI/UI-TARS-1.5-7B-mlx-bf16 --grounding_width 1920 --grounding_height 1080")
    else:
        print("\n⚠️  Some tests failed. Please check the errors above.")

if __name__ == "__main__":
    main()