#!/usr/bin/env python3
"""
Start UI-TARS with CPU-only vLLM (for Mac without CUDA)
"""

import subprocess
import os
import sys

def start_vllm_cpu():
    """Start vLLM server with CPU-only mode"""
    print("🚀 Starting vLLM server with UI-TARS (CPU mode)...")
    print("Note: CPU inference will be slower than GPU")
    
    # Set environment variables for CPU mode
    env = os.environ.copy()
    env['CUDA_VISIBLE_DEVICES'] = ''  # Force CPU mode
    
    # vLLM command for CPU
    cmd = [
        "vllm", "serve", "ByteDance-Seed/UI-TARS-1.5-7B",
        "--host", "0.0.0.0",
        "--port", "8080", 
        "--served-model-name", "ui-tars-1.5-7b",
        "--max-model-len", "2048",  # Reduced for CPU
        "--trust-remote-code",
        "--device", "cpu",  # Explicitly set CPU
        "--dtype", "float32"  # Use float32 for CPU
    ]
    
    print("Starting server...")
    print("Server will be available at: http://localhost:8080")
    print("To stop the server, press Ctrl+C")
    
    try:
        subprocess.run(cmd, env=env, check=True)
    except KeyboardInterrupt:
        print("\n🛑 Server stopped by user")
    except subprocess.CalledProcessError as e:
        print(f"❌ Server failed to start: {e}")
        return False
    
    return True

if __name__ == "__main__":
    start_vllm_cpu()