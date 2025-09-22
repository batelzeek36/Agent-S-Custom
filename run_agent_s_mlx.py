#!/usr/bin/env python3
"""
Launch script for Agent S with Local MLX UI-TARS + OpenAI GPT-4o configuration
Uses local MLX server for grounding and OpenAI GPT-4o for reasoning
Based on existing MLX setup with bf16 model and vLLM provider
"""

import os
import subprocess
import sys
import time
import requests
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Configuration (matching existing setup)
MLX_SERVER_URL = "http://localhost:8000"
UI_TARS_MODEL = "portalAI/UI-TARS-1.5-7B-mlx-bf16"  # bf16 version as configured
VENV_PATH = Path.home() / ".venvs" / "mlx"

def check_mlx_server():
    """Check if MLX server is running"""
    try:
        response = requests.get(f"{MLX_SERVER_URL}/health", timeout=5)
        return response.status_code == 200
    except:
        return False

def start_mlx_server():
    """Start MLX server if not running"""
    if check_mlx_server():
        print("✓ MLX server is already running")
        return True
    
    print("🚀 Starting MLX server...")
    print("   Loading UI-TARS-1.5-7B-mlx-bf16 model...")
    
    # Check if MLX venv exists
    if not VENV_PATH.exists():
        print("❌ MLX virtual environment not found at ~/.venvs/mlx")
        print("   Please run the setup first or check the installation")
        return False
    
    # Start server using the existing venv
    activate_script = VENV_PATH / "bin" / "activate"
    cmd = f"source {activate_script} && mlx_vlm.server --host 0.0.0.0 --port 8000"
    
    try:
        subprocess.Popen(cmd, shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        
        # Wait for server to start
        print("   Waiting for MLX server to start...")
        for i in range(60):  # Wait up to 60 seconds
            time.sleep(1)
            if check_mlx_server():
                print("✓ MLX server started successfully")
                return True
            if i % 10 == 0:
                print(f"   Still waiting... ({i+1}/60 seconds)")
        
        print("❌ MLX server failed to start within 60 seconds")
        return False
        
    except Exception as e:
        print(f"❌ Failed to start MLX server: {e}")
        return False

def test_model_loading():
    """Test loading the UI-TARS model"""
    try:
        print("🧪 Testing UI-TARS model...")
        payload = {
            "model": UI_TARS_MODEL,
            "prompt": "What do you see?",
            "max_tokens": 20
        }
        response = requests.post(f"{MLX_SERVER_URL}/generate", json=payload, timeout=30)
        if response.status_code == 200:
            print("✓ UI-TARS model loaded and responding")
            return True
        else:
            print(f"⚠️  Model test returned status {response.status_code}")
            return False
    except Exception as e:
        print(f"⚠️  Model test failed: {e}")
        return False

def main():
    print("🚀 Launching Agent S with Local MLX UI-TARS + OpenAI GPT-4o")
    print("=" * 65)
    
    # Verify environment variables are loaded
    openai_key = os.getenv('OPENAI_API_KEY')
    
    if not openai_key:
        print("❌ OPENAI_API_KEY not found in .env file")
        sys.exit(1)
    
    print("✅ OpenAI API key loaded from .env file")
    
    # Start MLX server if needed
    if not start_mlx_server():
        print("❌ Cannot proceed without MLX server")
        sys.exit(1)
    
    # Test model loading
    test_model_loading()
    
    # Set environment variables for Agent S
    os.environ['OPENAI_API_KEY'] = openai_key
    os.environ['OPENAI_BASE_URL'] = "https://api.openai.com/v1"  # Use real OpenAI for main model
    os.environ['vLLM_ENDPOINT_URL'] = MLX_SERVER_URL  # Set vLLM endpoint for grounding model
    
    print("✅ Environment variables configured")
    
    # Agent S command for MLX local setup (matching existing configuration)
    cmd = [
        "agent_s",
        "--provider", "openai",
        "--model", "gpt-4o",  # Use GPT-4o for main reasoning
        
        "--ground_provider", "vllm",  # Use vLLM provider for local MLX server
        "--ground_url", MLX_SERVER_URL,  # Local MLX server
        "--ground_model", UI_TARS_MODEL,  # Local UI-TARS bf16 model
        "--grounding_width", "1728",  # Match your screen resolution
        "--grounding_height", "1117"
    ]
    
    print("\\n🤖 Configuration:")
    print(f"  • Main model: GPT-4o (OpenAI Cloud)")
    print(f"  • Grounding model: {UI_TARS_MODEL} (Local MLX via vLLM)")
    print(f"  • MLX server: {MLX_SERVER_URL}")
    print(f"  • Resolution: 1728x1117 (matched to screen size)")
    
    print(f"\\n📝 Running command:")
    print(" ".join(cmd))
    
    print("\\n⚠️  Important:")
    print("  • Make sure to grant macOS permissions for Accessibility and Screen Recording")
    print("  • Use a single monitor for best results")
    print("  • The first grounding request may take 30-60 seconds as the model loads")
    print("  • MLX server runs locally - no cloud API calls for grounding")
    print("  • Using bf16 model for higher quality grounding")
    
    print("\\n" + "=" * 65)
    print("🎯 Starting Agent S...")
    
    try:
        # Run Agent S
        subprocess.run(cmd, check=True)
    except subprocess.CalledProcessError as e:
        print(f"\\n❌ Agent S failed with exit code {e.returncode}")
        sys.exit(e.returncode)
    except KeyboardInterrupt:
        print("\\n\\n🛑 Agent S interrupted by user")
        sys.exit(0)

if __name__ == "__main__":
    main()