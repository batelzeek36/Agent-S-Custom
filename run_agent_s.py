#!/usr/bin/env python3
"""
Launch script for Agent S with UI-TARS HF Endpoint + OpenAI GPT-4o configuration
"""

import os
import subprocess
import sys
import time
import requests
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv('.env', override=True)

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
    
    # Verify environment variables are loaded
    openai_key = os.getenv('OPENAI_API_KEY')
    hf_token = os.getenv('HF_TOKEN')
    hf_endpoint = os.getenv('HF_ENDPOINT_URL')
    
    if not openai_key:
        print("❌ OPENAI_API_KEY not found in .env file")
        sys.exit(1)
    if not hf_token:
        print("❌ HF_TOKEN not found in .env file")
        sys.exit(1)
    if not hf_endpoint:
        print("❌ HF_ENDPOINT_URL not found in .env file")
        sys.exit(1)
    
    print("✅ API keys loaded from .env file")
    print(f"🔍 Debug: OpenAI key ends with: ...{openai_key[-10:]}")
    
    # Set environment variables for Agent S
    os.environ['OPENAI_API_KEY'] = openai_key
    os.environ['HF_TOKEN'] = hf_token
    os.environ['HF_ENDPOINT_URL'] = hf_endpoint
    
    print("✅ Environment variables set for Agent S")
    
    # Agent S command
    cmd = [
        "agent_s",
        "--provider", "openai",
        "--model", "gpt-4o",

        "--ground_provider", "huggingface",
        "--ground_url", hf_endpoint,

        "--ground_api_key", hf_token,
        "--ground_model", "ui-tars-1.5-7b",
        "--grounding_width", "1728",
        "--grounding_height", "1117"
    ]
    
    print("\n🤖 Configuration:")
    print(f"  • Main model: GPT-4o (OpenAI)")
    print(f"  • Grounding model: UI-TARS-1.5-7B (Hugging Face Endpoint)")
    print(f"  • HF Endpoint: {hf_endpoint}")
    print(f"  • Resolution: 1728x1117 (matched to screen size)")
    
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