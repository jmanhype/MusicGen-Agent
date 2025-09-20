#!/usr/bin/env python3
"""
Fixed TinyMusician inference with proper tensor shapes
"""

import numpy as np
import onnxruntime as ort
from tokenizers import Tokenizer
import soundfile as sf
import time

class TinyMusicianFixed:
    def __init__(self, assets_path="assets"):
        self.assets_path = assets_path
        self.num_codebooks = 4  # MusicGen uses 4 codebooks
        self.setup_tokenizer()
        self.setup_models()

    def setup_tokenizer(self):
        """Load tokenizer"""
        from pathlib import Path
        tokenizer_path = Path(self.assets_path) / "tokenizer.json"
        self.tokenizer = Tokenizer.from_file(str(tokenizer_path))

    def setup_models(self):
        """Load ONNX models"""
        providers = ['CPUExecutionProvider']  # Use CPU for now

        # Load encoder
        encoder_path = f"{self.assets_path}/text_encoder.onnx"
        self.encoder = ort.InferenceSession(encoder_path, providers=providers)

        # Load decoder
        decoder_path = f"{self.assets_path}/decoder_model_distilled.onnx"
        self.decoder = ort.InferenceSession(decoder_path, providers=providers)

        # Load codec
        codec_path = f"{self.assets_path}/encodec_decode.onnx"
        self.codec = ort.InferenceSession(codec_path, providers=providers)

    def generate_music(self, prompt, max_tokens=256):
        """Generate music with proper tensor shapes"""
        print(f"\n🎵 Generating music for: '{prompt}'")

        # 1. Tokenize prompt
        encoding = self.tokenizer.encode(prompt)
        input_ids = np.array([encoding.ids], dtype=np.int64)
        attention_mask = np.array([encoding.attention_mask], dtype=np.int64)
        print(f"  Tokenized: {input_ids.shape}")

        # 2. Encode text
        encoder_output = self.encoder.run(None, {
            "input_ids": input_ids,
            "attention_mask": attention_mask
        })
        encoder_hidden = encoder_output[0]
        print(f"  Encoded: {encoder_hidden.shape}")

        # 3. Prepare decoder inputs for multi-codebook generation
        # Start tokens for all 4 codebooks
        decoder_input_ids = np.ones((self.num_codebooks, 1), dtype=np.int64)

        # DON'T replicate encoder hidden states - decoder handles it internally

        generated_codes = [[] for _ in range(self.num_codebooks)]

        print(f"  Generating {max_tokens} tokens...")
        start_time = time.time()

        # 4. Generate tokens
        for step in range(max_tokens):
            if step % 50 == 0:
                print(f"    Step {step}/{max_tokens}...")

            # Run decoder
            decoder_outputs = self.decoder.run(None, {
                "input_ids": decoder_input_ids,
                "encoder_hidden_states": encoder_hidden,
                "encoder_attention_mask": attention_mask
            })

            logits = decoder_outputs[0]  # Shape: [4, 1, 2048]

            # Sample next token for each codebook
            next_tokens = []
            for cb in range(self.num_codebooks):
                cb_logits = logits[cb, -1, :]
                # Apply temperature and sample
                probs = softmax(cb_logits / 0.8)
                next_token = np.random.choice(len(probs), p=probs)
                next_tokens.append(next_token)
                generated_codes[cb].append(next_token)

            # Update decoder input
            decoder_input_ids = np.array(next_tokens).reshape(self.num_codebooks, 1)

        elapsed = time.time() - start_time
        print(f"  ✅ Generated in {elapsed:.2f}s")

        # 5. Convert codes to audio
        # Stack codes: [num_codebooks, sequence_length] -> [1, 1, num_codebooks, sequence_length]
        audio_codes = np.array(generated_codes).reshape(1, 1, self.num_codebooks, -1)
        print(f"  Audio codes shape: {audio_codes.shape}")

        # 6. Decode to audio
        print("  Decoding to audio...")
        audio_output = self.codec.run(None, {"audio_codes": audio_codes})
        audio_values = audio_output[0]

        # Reshape if needed
        if len(audio_values.shape) == 3:
            audio_values = audio_values.squeeze(0)  # Remove batch dim
        if len(audio_values.shape) == 2:
            audio_values = audio_values.squeeze(0)  # Remove channel dim if mono

        print(f"  Audio shape: {audio_values.shape}")
        return audio_values

def softmax(x):
    """Compute softmax"""
    exp_x = np.exp(x - np.max(x))
    return exp_x / exp_x.sum()

def test():
    """Test the fixed inference"""
    print("="*60)
    print("TinyMusician Fixed Inference Test")
    print("="*60)

    model = TinyMusicianFixed()

    prompt = "A cheerful electronic dance music track with upbeat tempo"
    audio = model.generate_music(prompt, max_tokens=100)  # Short test

    # Save audio
    output_file = "test_fixed.wav"
    sample_rate = 32000
    sf.write(output_file, audio, sample_rate)
    print(f"\n✅ Audio saved to {output_file}")
    print(f"   Duration: {len(audio)/sample_rate:.2f} seconds")

if __name__ == "__main__":
    test()