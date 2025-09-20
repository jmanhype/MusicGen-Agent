#!/usr/bin/env python3
"""
Simplest possible test to understand TinyMusician architecture
"""

import numpy as np
import onnxruntime as ort

print("Testing minimal inference...")

# Load models
encoder = ort.InferenceSession('assets/text_encoder.onnx', providers=['CPUExecutionProvider'])
decoder = ort.InferenceSession('assets/decoder_model_distilled.onnx', providers=['CPUExecutionProvider'])

# Simple inputs
batch_size = 1
seq_len = 5
num_codebooks = 4

# Encode dummy text
input_ids = np.ones((batch_size, seq_len), dtype=np.int64)
attention_mask = np.ones((batch_size, seq_len), dtype=np.int64)

encoder_out = encoder.run(None, {
    "input_ids": input_ids,
    "attention_mask": attention_mask
})

encoder_hidden = encoder_out[0]
print(f"Encoder output shape: {encoder_hidden.shape}")

# Try different decoder input shapes
print("\nTrying decoder with different shapes:")

# Option 1: Simple batch=1
try:
    decoder_input = np.ones((1, 1), dtype=np.int64)
    result = decoder.run(None, {
        "input_ids": decoder_input,
        "encoder_hidden_states": encoder_hidden,
        "encoder_attention_mask": attention_mask
    })
    print(f"✅ Shape (1,1) works! Output: {result[0].shape}")
except Exception as e:
    print(f"❌ Shape (1,1) failed: {str(e)[:100]}")

# Option 2: With codebooks
try:
    decoder_input = np.ones((num_codebooks, 1), dtype=np.int64)
    result = decoder.run(None, {
        "input_ids": decoder_input,
        "encoder_hidden_states": encoder_hidden,
        "encoder_attention_mask": attention_mask
    })
    print(f"✅ Shape (4,1) works! Output: {result[0].shape}")
except Exception as e:
    print(f"❌ Shape (4,1) failed: {str(e)[:100]}")

# Option 3: Try understanding what "total_batch_size" means
# Maybe it's for parallel decoding?
try:
    decoder_input = np.ones((1, 1), dtype=np.int64)
    # Don't replicate encoder hidden
    result = decoder.run(None, {
        "input_ids": decoder_input,
        "encoder_hidden_states": encoder_hidden,
        "encoder_attention_mask": attention_mask
    })
    logits = result[0]
    print(f"\n✅ Single codebook works!")
    print(f"  Input shape: (1,1)")
    print(f"  Logits shape: {logits.shape}")
    print(f"  This suggests sequential codebook generation, not parallel")
except Exception as e:
    print(f"❌ Single codebook failed: {str(e)[:100]}")