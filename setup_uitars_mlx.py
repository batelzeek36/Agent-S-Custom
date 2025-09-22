#!/usr/bin/env python3
"""
Setup script for UI-TARS MLX with OpenAI GPT-4o integration
This script configures Agent S to use GPT-4o for reasoning and local UI-TARS for grounding
"""

import os
import subprocess
import sys
import time
import requests
from pathlib import Path

# Configuration
OPENAI_API_KEY = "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"
MLX_SERVER_URL = "http://localhost:8000"
UI_TARS_MODEL = "portalAI/UI-TARS-1.5-7B-mlx-bf16"
VENV_PATH = Path.home() / ".venvs" / "mlx"

def check_mlx_server():
    """Check if MLX server is running"""
    try:
        response = requests.get(f"{MLX_SERVER_URL}/health", timeout=5)
        return response.status_code == 200
    except:
        return False

def start_mlx_server():
    """Start the MLX server if not running"""
    if check_mlx_server():
        print("✓ MLX server is already running")
        return True
    
    print("Starting MLX server...")
    activate_script = VENV_PATH / "bin" / "activate"
    
    # Start server in background
    cmd = f"source {activate_script} && mlx_vlm.server --host 0.0.0.0 --port 8000"
    subprocess.Popen(cmd, shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    
    # Wait for server to start
    for i in range(30):  # Wait up to 30 seconds
        time.sleep(1)
        if check_mlx_server():
            print("✓ MLX server started successfully")
            return True
        print(f"  Waiting for server... ({i+1}/30)")
    
    print("✗ Failed to start MLX server")
    return False

def test_model_loading():
    """Test loading the UI-TARS model"""
    try:
        payload = {
            "model": UI_TARS_MODEL,
            "prompt": "What do you see?",
            "max_tokens": 50
        }
        response = requests.post(f"{MLX_SERVER_URL}/generate", json=payload, timeout=30)
        if response.status_code == 200:
            print("✓ UI-TARS model loaded and responding")
            return True
        else:
            print(f"✗ Model test failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"✗ Model test failed: {e}")
        return False

def setup_environment():
    """Set up environment variables"""
    env_vars = {
        "OPENAI_API_KEY": OPENAI_API_KEY,
        "OPENAI_BASE_URL": "https://api.openai.com/v1",  # Use real OpenAI for main model
        "vLLM_ENDPOINT_URL": MLX_SERVER_URL,  # Set vLLM endpoint for grounding model
        "MLX_SERVER_URL": MLX_SERVER_URL,
        "UI_TARS_MODEL": UI_TARS_MODEL
    }
    
    for key, value in env_vars.items():
        os.environ[key] = value
        print(f"✓ Set {key}")
    
    return env_vars

def create_agent_s_command():
    """Create the Agent S command with proper configuration"""
    cmd = [
        "agent_s",
        "--provider", "openai",
        "--model", "gpt-4o",  # Use GPT-4o for main reasoning
        "--ground_provider", "vllm",  # Use vLLM provider for local MLX server
        "--ground_url", MLX_SERVER_URL,  # Local MLX server
        "--ground_model", UI_TARS_MODEL,  # Local UI-TARS model
        "--grounding_width", "1920",
        "--grounding_height", "1080"
    ]
    return cmd

def main():
    print("🚀 Setting up UI-TARS MLX with OpenAI GPT-4o integration")
    print("=" * 60)
    
    # Check if MLX venv exists
    if not VENV_PATH.exists():
        print("✗ MLX virtual environment not found. Please run the installation first.")
        sys.exit(1)
    
    # Setup environment
    print("\n📝 Setting up environment variables...")
    env_vars = setup_environment()
    
    # Start MLX server
    print("\n🔧 Starting MLX server...")
    if not start_mlx_server():
        sys.exit(1)
    
    # Test model loading
    print("\n🧪 Testing model loading...")
    if not test_model_loading():
        print("⚠️  Model test failed, but server is running. You can try manually.")
    
    # Create Agent S command
    print("\n🤖 Agent S configuration:")
    cmd = create_agent_s_command()
    print("Command to run Agent S:")
    print(" ".join(cmd))
    
    print("\n" + "=" * 60)
    print("✅ Setup complete!")
    print("\nConfiguration summary:")
    print(f"  • Main model: GPT-4o (OpenAI)")
    print(f"  • Grounding model: {UI_TARS_MODEL} (Local MLX via vLLM provider)")
    print(f"  • MLX server: {MLX_SERVER_URL}")
    print(f"  • Resolution: 1920x1080")
    
    print("\nTo run Agent S:")
    print("1. Make sure gui-agents is installed: pip install gui-agents")
    print("2. Run the command above")
    print("\nNote: Make sure to grant macOS permissions for Accessibility and Screen Recording when prompted.")

if __name__ == "__main__":
    main()