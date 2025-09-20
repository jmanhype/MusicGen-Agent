#!/usr/bin/env python3
"""
Debug ONNX model shapes for TinyMusician
"""

import onnxruntime as ort
import numpy as np

def inspect_model(model_path, name):
    """Inspect ONNX model inputs and outputs"""
    print(f"\n{'='*60}")
    print(f"Model: {name}")
    print(f"Path: {model_path}")
    print('='*60)

    try:
        session = ort.InferenceSession(model_path, providers=['CPUExecutionProvider'])

        print("\nInputs:")
        for input in session.get_inputs():
            print(f"  {input.name}:")
            print(f"    Shape: {input.shape}")
            print(f"    Type: {input.type}")

        print("\nOutputs:")
        for output in session.get_outputs():
            print(f"  {output.name}:")
            print(f"    Shape: {output.shape}")
            print(f"    Type: {output.type}")

    except Exception as e:
        print(f"Error loading model: {e}")

def test_decoder_input():
    """Test what decoder expects"""
    print("\n" + "="*60)
    print("Testing Decoder Input Requirements")
    print("="*60)

    session = ort.InferenceSession("assets/decoder_model_distilled.onnx",
                                   providers=['CPUExecutionProvider'])

    # Get input specs
    inputs = session.get_inputs()
    print("\nDecoder expects these inputs:")
    for inp in inputs:
        print(f"  - {inp.name}: shape={inp.shape}, type={inp.type}")

    # Check if it needs special formatting
    input_0 = inputs[0]
    if len(input_0.shape) == 3:
        print(f"\n⚠️ Decoder expects 3D input: {input_0.shape}")
        print("  This means: [batch_size, num_codebooks, sequence_length]")
        print("  MusicGen typically uses 4 codebooks for audio")
    elif len(input_0.shape) == 2:
        print(f"\n✓ Decoder expects 2D input: {input_0.shape}")

if __name__ == "__main__":
    # Inspect all models
    inspect_model("assets/text_encoder.onnx", "Text Encoder")
    inspect_model("assets/decoder_model_distilled.onnx", "Decoder (Distilled)")
    inspect_model("assets/encodec_decode.onnx", "Audio Codec")

    # Special decoder test
    test_decoder_input()