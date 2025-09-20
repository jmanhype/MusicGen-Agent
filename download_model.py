#!/usr/bin/env python3
"""
Download TinyMusician ONNX model files from HuggingFace
"""

import os
from huggingface_hub import hf_hub_download, snapshot_download

MODEL_ID = "itsmax/TinyMusician"
ASSETS_DIR = "onnx_mixed_distilled"

def download_model_files():
    """Download all required model files from HuggingFace"""

    print(f"Downloading TinyMusician model from {MODEL_ID}...")

    # Create assets directory
    os.makedirs(ASSETS_DIR, exist_ok=True)

    # List of required files
    required_files = [
        "text_encoder.onnx",
        "decoder_model_distilled.onnx",
        "encodec_decode.onnx",
        "build_delay_pattern_mask.onnx",
        "tokenizer.json",
        "config.json",
        "generation_config.json",
        "preprocessor_config.json",
        "special_tokens_map.json",
        "tokenizer_config.json"
    ]

    # Download each file
    for file_name in required_files:
        print(f"Downloading {file_name}...")
        try:
            file_path = hf_hub_download(
                repo_id=MODEL_ID,
                filename=f"onnx_mixed_distilled/{file_name}",
                local_dir=".",
                local_dir_use_symlinks=False
            )
            print(f"✓ Downloaded {file_name}")
        except Exception as e:
            print(f"Warning: Could not download {file_name}: {e}")
            # Try alternative path
            try:
                file_path = hf_hub_download(
                    repo_id=MODEL_ID,
                    filename=file_name,
                    local_dir=ASSETS_DIR,
                    local_dir_use_symlinks=False
                )
                print(f"✓ Downloaded {file_name} (alternative path)")
            except Exception as e2:
                print(f"✗ Failed to download {file_name}: {e2}")

    print("\nModel download complete!")
    print(f"Files saved to: {ASSETS_DIR}/")

    # Verify files
    verify_model_files()

def verify_model_files():
    """Verify all required model files are present"""

    required_files = [
        "text_encoder.onnx",
        "decoder_model_distilled.onnx",
        "encodec_decode.onnx",
        "build_delay_pattern_mask.onnx",
        "tokenizer.json",
        "config.json"
    ]

    print("\nVerifying model files...")
    all_present = True

    for file_name in required_files:
        file_path = os.path.join(ASSETS_DIR, file_name)
        if os.path.exists(file_path):
            size_mb = os.path.getsize(file_path) / (1024 * 1024)
            print(f"✓ {file_name} ({size_mb:.1f} MB)")
        else:
            print(f"✗ {file_name} - NOT FOUND")
            all_present = False

    if all_present:
        print("\n✓ All model files verified successfully!")
    else:
        print("\n⚠ Some model files are missing. Please check HuggingFace repository.")
        print(f"Repository: https://huggingface.co/{MODEL_ID}")

    return all_present

if __name__ == "__main__":
    download_model_files()