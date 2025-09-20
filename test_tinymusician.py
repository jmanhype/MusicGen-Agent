#!/usr/bin/env python3
"""
Test script for TinyMusician MCP Server
"""

import sys
import os

# Add src to path
sys.path.insert(0, 'src')
sys.path.insert(0, 'src/tools')

def test_model_download():
    """Test if we can download the models"""
    print("Testing model download capability...")
    try:
        import download_model

        # Check if download function exists
        if hasattr(download_model, 'download_tinymusician_models'):
            print("✅ Model download function found")
            return True
        else:
            print("⚠️ Model download function not found in expected format")
            # Try to find the actual function
            for attr in dir(download_model):
                if 'download' in attr.lower() and not attr.startswith('_'):
                    print(f"  Found function: {attr}")
            return False
    except ImportError as e:
        print(f"❌ Could not import download_model: {e}")
        return False

def test_onnx_inference():
    """Test if ONNX inference is available"""
    print("\nTesting ONNX inference capability...")
    try:
        import run_onnx

        # Check for inference functions
        funcs = [attr for attr in dir(run_onnx) if not attr.startswith('_')]
        print(f"✅ ONNX module loaded with {len(funcs)} functions/classes")

        # Look for music generation functions
        music_funcs = [f for f in funcs if any(keyword in f.lower() for keyword in ['music', 'generate', 'infer'])]
        if music_funcs:
            print(f"  Found music-related functions: {', '.join(music_funcs)}")

        return True
    except ImportError as e:
        print(f"❌ Could not import run_onnx: {e}")
        return False

def test_mcp_server():
    """Test the MCP server structure"""
    print("\nTesting MCP server structure...")
    try:
        import TinyMusician_Agent_mcp as mcp_module

        # Check for MCP server
        if hasattr(mcp_module, 'mcp'):
            print("✅ Main MCP server found")

            # Check for tool registration
            mcp_server = mcp_module.mcp
            if hasattr(mcp_server, 'tool'):
                print("  ✅ Tool decorator available")

            # List all MCP instances
            mcp_instances = [attr for attr in dir(mcp_module)
                           if attr.endswith('_mcp') and not attr.startswith('_')]
            print(f"  Found {len(mcp_instances)} MCP instances:")
            for instance in mcp_instances:
                print(f"    - {instance}")

            return True
        else:
            print("❌ No MCP server found")
            return False
    except ImportError as e:
        print(f"❌ Could not import MCP module: {e}")
        return False

def check_models():
    """Check if models are already downloaded"""
    print("\nChecking for downloaded models...")
    assets_path = "assets"

    if not os.path.exists(assets_path):
        print(f"❌ Assets directory not found at {assets_path}")
        print("  Models need to be downloaded first")
        return False

    required_files = [
        "text_encoder.onnx",
        "decoder_model_distilled.onnx",
        "encodec_decode.onnx",
        "tokenizer.json"
    ]

    missing = []
    for file in required_files:
        filepath = os.path.join(assets_path, file)
        if os.path.exists(filepath):
            size_mb = os.path.getsize(filepath) / (1024 * 1024)
            print(f"  ✅ {file} ({size_mb:.1f} MB)")
        else:
            missing.append(file)
            print(f"  ❌ {file} - NOT FOUND")

    if missing:
        print(f"\n⚠️ Missing {len(missing)} model files")
        return False
    else:
        print("\n✅ All model files present")
        return True

if __name__ == "__main__":
    print("=" * 60)
    print("TinyMusician MCP Server Test Suite")
    print("=" * 60)

    # Run tests
    results = {
        "Model Download": test_model_download(),
        "ONNX Inference": test_onnx_inference(),
        "MCP Server": test_mcp_server(),
        "Model Files": check_models()
    }

    # Summary
    print("\n" + "=" * 60)
    print("Test Summary:")
    print("=" * 60)

    for test_name, passed in results.items():
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"{test_name:20s} : {status}")

    # Overall result
    all_passed = all(results.values())
    print("\n" + "=" * 60)
    if all_passed:
        print("🎉 All tests passed! TinyMusician is ready to use.")
    else:
        print("⚠️ Some tests failed. Please check the output above.")
    print("=" * 60)