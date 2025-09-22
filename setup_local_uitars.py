#!/usr/bin/env python3
"""
Script to set up and run UI-TARS locally with vLLM for Agent S
"""

import subprocess
import sys
import os
import time

def run_command(cmd, description):
    """Run a command and handle errors"""
    print(f"\n🔄 {description}...")
    try:
        result = subprocess.run(cmd, shell=True, check=True, capture_output=True, text=True)
        print(f"✅ {description} completed successfully")
        return result.stdout
    except subprocess.CalledProcessError as e:
        print(f"❌ {description} failed: {e}")
        print(f"Error output: {e.stderr}")
        return None

def check_model_exists():
    """Check if UI-TARS model is already downloaded"""
    model_path = os.path.expanduser("~/.cache/huggingface/hub/models--ByteDance-Seed--UI-TARS-1.5-7B")
    return os.path.exists(model_path)

def download_model():
    """Download UI-TARS model using huggingface-hub"""
    print("\n📥 Downloading UI-TARS-1.5-7B model...")
    print("This may take a while (several GB download)...")
    
    download_script = """
import os
from huggingface_hub import snapshot_download

# Download the model
model_path = snapshot_download(
    repo_id="ByteDance-Seed/UI-TARS-1.5-7B",
    cache_dir=os.path.expanduser("~/.cache/huggingface"),
    local_files_only=False
)
print(f"Model downloaded to: {model_path}")
"""
    
    with open("download_model.py", "w") as f:
        f.write(download_script)
    
    result = run_command("python3 download_model.py", "Model download")
    os.remove("download_model.py")
    return result is not None

def start_vllm_server():
    """Start vLLM server with UI-TARS model"""
    print("\n🚀 Starting vLLM server with UI-TARS...")
    
    # vLLM command to serve the model
    cmd = """
vllm serve ByteDance-Seed/UI-TARS-1.5-7B \
    --host 0.0.0.0 \
    --port 8080 \
    --served-model-name ui-tars-1.5-7b \
    --max-model-len 4096 \
    --trust-remote-code
"""
    
    print("Starting vLLM server...")
    print("This will run in the foreground. Open a new terminal to run Agent S.")
    print("Server will be available at: http://localhost:8080")
    print("\nTo stop the server, press Ctrl+C")
    print("\nStarting server now...")
    
    # Run the server (this will block)
    os.system(cmd)

def setup_environment():
    """Set up environment variables"""
    print("\n🔧 Setting up environment variables...")
    
    env_vars = """
# Add these to your ~/.zshrc file:
export vLLM_ENDPOINT_URL="http://localhost:8080"
export vLLM_API_KEY="dummy"  # vLLM doesn't require a real API key for local serving
"""
    
    print(env_vars)
    
    # Add to .zshrc
    zshrc_path = os.path.expanduser("~/.zshrc")
    with open(zshrc_path, "a") as f:
        f.write("\n# vLLM for Agent S\n")
        f.write('export vLLM_ENDPOINT_URL="http://localhost:8080"\n')
        f.write('export vLLM_API_KEY="dummy"\n')
    
    print("✅ Environment variables added to ~/.zshrc")

def show_agent_s_command():
    """Show the command to run Agent S with local vLLM"""
    print("\n🎯 Once the vLLM server is running, use this command to run Agent S:")
    print("""
agent_s \\
    --provider openai \\
    --model gpt-4o \\
    --ground_provider vllm \\
    --ground_url http://localhost:8080 \\
    --ground_model ui-tars-1.5-7b \\
    --grounding_width 1920 \\
    --grounding_height 1080
""")

def main():
    print("🤖 Agent S Local UI-TARS Setup")
    print("=" * 40)
    
    # Check if model exists
    if check_model_exists():
        print("✅ UI-TARS model already downloaded")
    else:
        print("📥 UI-TARS model not found, downloading...")
        if not download_model():
            print("❌ Failed to download model. Exiting.")
            sys.exit(1)
    
    # Set up environment
    setup_environment()
    
    # Show Agent S command
    show_agent_s_command()
    
    # Ask if user wants to start server now
    response = input("\n🚀 Start vLLM server now? (y/n): ").lower().strip()
    if response == 'y':
        start_vllm_server()
    else:
        print("\n📝 To start the server later, run:")
        print("python3 setup_local_uitars.py")
        print("\nOr manually run:")
        print("vllm serve ByteDance-Seed/UI-TARS-1.5-7B --host 0.0.0.0 --port 8080 --served-model-name ui-tars-1.5-7b --trust-remote-code")

if __name__ == "__main__":
    main()