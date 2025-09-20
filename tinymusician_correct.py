#!/usr/bin/env python3
"""
TinyMusician with PROPER delay pattern mask usage
"""

import numpy as np
import onnxruntime as ort
from tokenizers import Tokenizer
import soundfile as sf
import time

class TinyMusicianCorrect:
    def __init__(self, assets_path="assets"):
        self.assets_path = assets_path
        self.num_codebooks = 4
        self.setup_tokenizer()
        self.setup_models()

    def setup_tokenizer(self):
        """Load tokenizer"""
        from pathlib import Path
        tokenizer_path = Path(self.assets_path) / "tokenizer.json"
        self.tokenizer = Tokenizer.from_file(str(tokenizer_path))

    def setup_models(self):
        """Load ONNX models"""
        providers = ['CPUExecutionProvider']

        # Load all models including delay pattern mask
        self.encoder = ort.InferenceSession(f"{self.assets_path}/text_encoder.onnx", providers=providers)
        self.decoder = ort.InferenceSession(f"{self.assets_path}/decoder_model_distilled.onnx", providers=providers)
        self.codec = ort.InferenceSession(f"{self.assets_path}/encodec_decode.onnx", providers=providers)
        self.mask_builder = ort.InferenceSession(f"{self.assets_path}/build_delay_pattern_mask.onnx", providers=providers)

    def generate_music(self, prompt, max_tokens=256):
        """Generate music with proper delay pattern mask"""
        print(f"\n🎵 TinyMusician with Delay Pattern Mask: '{prompt}'")

        # 1. Tokenize and encode
        encoding = self.tokenizer.encode(prompt)
        input_ids = np.array([encoding.ids], dtype=np.int64)
        attention_mask = np.array([encoding.attention_mask], dtype=np.int64)

        encoder_output = self.encoder.run(None, {
            "input_ids": input_ids,
            "attention_mask": attention_mask
        })
        encoder_hidden = encoder_output[0]
        print(f"  Encoded: {encoder_hidden.shape}")

        # 2. Initialize with delay pattern mask
        # Start with special tokens for each codebook
        initial_tokens = np.ones((self.num_codebooks, 16), dtype=np.int64)

        # Build delay pattern mask
        mask_output = self.mask_builder.run(None, {
            "input_ids": initial_tokens,
            "pad_token_id": np.array([0], dtype=np.int64),
            "max_length": np.array([max_tokens], dtype=np.int64)
        })

        input_ids_edited = mask_output[0]  # Shape: (4, 16)
        delay_mask = mask_output[1]  # Shape: (4, max_tokens)

        print(f"  Delay mask shape: {delay_mask.shape}")
        print(f"  Mask pattern (first 10 positions per codebook):")
        for cb in range(4):
            print(f"    CB{cb}: {delay_mask[cb, :10]}")

        # 3. Generate with delay pattern
        generated_codes = [[] for _ in range(self.num_codebooks)]
        decoder_input = input_ids_edited[:, :1]  # Start with first column

        print(f"  Generating {max_tokens} tokens with delay pattern...")
        start_time = time.time()

        for step in range(max_tokens):
            if step % 50 == 0:
                print(f"    Step {step}/{max_tokens}...")

            # Check mask to see which codebooks are active
            active_mask = delay_mask[:, step]

            # Run decoder
            decoder_outputs = self.decoder.run(None, {
                "input_ids": decoder_input,
                "encoder_hidden_states": encoder_hidden,
                "encoder_attention_mask": attention_mask
            })

            logits = decoder_outputs[0]  # Shape: [4, 1, vocab_size]

            # Sample based on mask
            next_tokens = []
            for cb in range(self.num_codebooks):
                if active_mask[cb] == 1:  # Codebook is active
                    cb_logits = logits[cb, -1, :]
                    # Apply temperature
                    cb_logits = cb_logits / 0.8
                    # Softmax
                    exp_logits = np.exp(cb_logits - np.max(cb_logits))
                    probs = exp_logits / exp_logits.sum()
                    # Sample
                    next_token = np.random.choice(len(probs), p=probs)
                elif active_mask[cb] == 0:  # Codebook delayed
                    next_token = 0  # Pad token
                else:  # active_mask[cb] == -1, past sequence length
                    next_token = 0

                next_tokens.append(next_token)
                if active_mask[cb] == 1:
                    generated_codes[cb].append(next_token)

            decoder_input = np.array(next_tokens).reshape(self.num_codebooks, 1).astype(np.int64)

        elapsed = time.time() - start_time
        print(f"  ✅ Generated in {elapsed:.2f}s")

        # 4. Prepare codes for codec (already have delay pattern applied)
        # Pad to same length
        max_len = max(len(cb) for cb in generated_codes)
        for cb in generated_codes:
            while len(cb) < max_len:
                cb.append(0)

        audio_codes = np.array(generated_codes).reshape(1, 1, self.num_codebooks, -1)
        print(f"  Audio codes shape: {audio_codes.shape}")

        # 5. Decode to audio
        print("  Decoding to audio...")
        audio_output = self.codec.run(None, {"audio_codes": audio_codes})
        audio_values = audio_output[0]

        # Process audio
        if len(audio_values.shape) == 3:
            audio_values = audio_values.squeeze(0)
        if len(audio_values.shape) == 2:
            audio_values = audio_values.squeeze(0)

        # Normalize
        max_val = np.abs(audio_values).max()
        if max_val > 0:
            audio_values = audio_values / max_val * 0.95

        print(f"  Audio shape: {audio_values.shape}")
        print(f"  Audio range: [{audio_values.min():.3f}, {audio_values.max():.3f}]")

        return audio_values

def test():
    """Test with proper delay pattern mask"""
    print("="*60)
    print("TinyMusician with Delay Pattern Mask")
    print("This should sound MUCH better!")
    print("="*60)

    model = TinyMusicianCorrect()

    prompts = [
        "A cheerful piano melody in C major",
        "Electronic dance music with strong bass",
        "Smooth jazz with saxophone"
    ]

    for i, prompt in enumerate(prompts, 1):
        audio = model.generate_music(prompt, max_tokens=200)
        filename = f"tinymusician_correct_{i}.wav"
        sf.write(filename, audio, 32000)
        print(f"  Saved: {filename} ({len(audio)/32000:.1f}s)")
        print()

if __name__ == "__main__":
    test()