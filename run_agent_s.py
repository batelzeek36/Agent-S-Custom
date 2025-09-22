#!/usr/bin/env python3
"""
Launch script for Agent S with UI-TARS HF Endpoint + OpenAI GPT-4o configuration
"""

import os
import subprocess
import sys
import time
import requests

def check_mlx_server():
    """Check if MLX server is running"""
    try:
        response = requests.get("http://localhost:8000/health", timeout=5)
        return response.status_code == 200
    except:
        return False

def start_mlx_server():
    """Start MLX server if not running"""
    if check_mlx_server():
        print("✓ MLX server is already running")
        return True
    
    print("Starting MLX server...")
    venv_path = os.path.expanduser("~/.venvs/mlx")
    activate_script = os.path.join(venv_path, "bin", "activate")
    
    # Start server in background
    cmd = f"source {activate_script} && mlx_vlm.server --host 0.0.0.0 --port 8000"
    subprocess.Popen(cmd, shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    
    # Wait for server to start
    for i in range(30):
        time.sleep(1)
        if check_mlx_server():
            print("✓ MLX server started successfully")
            return True
        print(f"  Waiting for server... ({i+1}/30)")
    
    print("✗ Failed to start MLX server")
    return False

def main():
    print("🚀 Launching Agent S with UI-TARS HF Endpoint + OpenAI GPT-4o")
    print("=" * 60)
    
    # Get OpenAI API key from environment variable
    openai_key = os.environ.get('OPENAI_API_KEY')
    if not openai_key:
        print("❌ OPENAI_API_KEY environment variable not set!")
        print("   Please run: export OPENAI_API_KEY='your-openai-key-here'")
        sys.exit(1)
    
    # Set environment variables
    os.environ['OPENAI_API_KEY'] = openai_key
    os.environ['OPENAI_BASE_URL'] = "https://api.openai.com/v1"
    
    # Get Hugging Face token from environment variable
    hf_token = os.environ.get('HF_TOKEN')
    if not hf_token:
        print("❌ HF_TOKEN environment variable not set!")
        print("   Please run: export HF_TOKEN='your-new-token-here'")
        sys.exit(1)
    
    os.environ['HF_TOKEN'] = hf_token
    
    print("✅ Hugging Face token configured")
    
    # Agent S command
    cmd = [
        "agent_s",
        "--provider", "openai",
        "--model", "gpt-4o",

        "--ground_provider", "huggingface",
        "--ground_url", "https://i7fxbh5u4s51587d.us-east-1.aws.endpoints.huggingface.cloud/v1",

        "--ground_api_key", hf_token,
        "--ground_model", "ui-tars-1.5-7b",
        "--grounding_width", "1920",
        "--grounding_height", "1080"
    ]
    
    print("\n🤖 Configuration:")
    print(f"  • Main model: GPT-4o (OpenAI)")
    print(f"  • Grounding model: UI-TARS-1.5-7B (Hugging Face Endpoint)")
    print(f"  • HF Endpoint: https://i7fxbh5u4s51587d.us-east-1.aws.endpoints.huggingface.cloud/v1")
    print(f"  • Resolution: 1920x1080")
    
    print(f"\n📝 Running command:")
    print(" ".join(cmd))
    
    print("\n⚠️  Important:")
    print("  • Make sure to grant macOS permissions for Accessibility and Screen Recording")
    print("  • Use a single monitor for best results")
    print("  • The first grounding request may take longer as the model loads")
    
    print("\n" + "=" * 60)
    print("🎯 Starting Agent S...")
    
    try:
        # Run Agent S
        subprocess.run(cmd, check=True)
    except subprocess.CalledProcessError as e:
        print(f"\n❌ Agent S failed with exit code {e.returncode}")
        sys.exit(e.returncode)
    except KeyboardInterrupt:
        print("\n\n🛑 Agent S interrupted by user")
        sys.exit(0)

if __name__ == "__main__":
    main()