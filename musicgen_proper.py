#!/usr/bin/env python3
"""
Proper MusicGen-style generation with interleaved codebooks
"""

import numpy as np
import onnxruntime as ort
from tokenizers import Tokenizer
import soundfile as sf
import time

class MusicGenProper:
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

        # Load encoder
        encoder_path = f"{self.assets_path}/text_encoder.onnx"
        self.encoder = ort.InferenceSession(encoder_path, providers=providers)

        # Load decoder
        decoder_path = f"{self.assets_path}/decoder_model_distilled.onnx"
        self.decoder = ort.InferenceSession(decoder_path, providers=providers)

        # Load codec
        codec_path = f"{self.assets_path}/encodec_decode.onnx"
        self.codec = ort.InferenceSession(codec_path, providers=providers)

    def generate_music_interleaved(self, prompt, max_tokens=256):
        """Generate with proper interleaved codebook pattern"""
        print(f"\n🎵 Generating music (interleaved): '{prompt}'")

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

        # 2. Generate with SINGLE codebook at a time (sequential)
        # This is a simplified approach - generate each codebook separately
        all_codes = []

        for cb in range(self.num_codebooks):
            print(f"  Generating codebook {cb}...")
            decoder_input = np.ones((1, 1), dtype=np.int64)  # Single codebook
            cb_codes = []

            for step in range(max_tokens):
                # Generate for this single codebook
                decoder_out = self.decoder.run(None, {
                    "input_ids": decoder_input,
                    "encoder_hidden_states": encoder_hidden,
                    "encoder_attention_mask": attention_mask
                })

                logits = decoder_out[0]

                # Handle different output shapes
                if len(logits.shape) == 3 and logits.shape[0] == 4:
                    # If decoder outputs all 4 codebooks, take the one we want
                    cb_logits = logits[cb, -1, :]
                else:
                    # Otherwise use what we get
                    cb_logits = logits.squeeze()[-1] if len(logits.shape) > 1 else logits

                # Sample
                probs = softmax(cb_logits / 0.8)
                next_token = np.random.choice(len(probs), p=probs)
                cb_codes.append(next_token)

                # Update input
                decoder_input = np.array([[next_token]], dtype=np.int64)

            all_codes.append(cb_codes)

        # 3. Apply delay pattern interleaving
        print("  Applying delay pattern...")
        interleaved = self.apply_delay_pattern(all_codes, delay_steps=1)

        # 4. Prepare for codec
        audio_codes = np.array(interleaved).reshape(1, 1, self.num_codebooks, -1)
        print(f"  Audio codes: {audio_codes.shape}")

        # 5. Decode
        audio_output = self.codec.run(None, {"audio_codes": audio_codes})
        audio_values = audio_output[0]

        # Reshape and normalize
        if len(audio_values.shape) == 3:
            audio_values = audio_values.squeeze(0)
        if len(audio_values.shape) == 2:
            audio_values = audio_values.squeeze(0)

        # Better normalization
        audio_values = np.tanh(audio_values * 0.7)  # Soft clipping

        return audio_values

    def apply_delay_pattern(self, codes, delay_steps=1):
        """Apply MusicGen-style delay pattern to codebooks"""
        max_len = max(len(cb) for cb in codes)
        interleaved = []

        for cb_idx, cb_codes in enumerate(codes):
            delay = cb_idx * delay_steps
            # Pad with zeros at the beginning for delay
            delayed = [0] * delay + cb_codes
            # Trim or pad to max length
            if len(delayed) > max_len:
                delayed = delayed[:max_len]
            else:
                delayed += [0] * (max_len - len(delayed))
            interleaved.append(delayed)

        return interleaved

    def generate_music_flatten(self, prompt, max_tokens=256):
        """Alternative: Generate as single stream then reshape"""
        print(f"\n🎵 Generating music (flattened): '{prompt}'")

        # Encode text
        encoding = self.tokenizer.encode(prompt)
        input_ids = np.array([encoding.ids], dtype=np.int64)
        attention_mask = np.array([encoding.attention_mask], dtype=np.int64)

        encoder_output = self.encoder.run(None, {
            "input_ids": input_ids,
            "attention_mask": attention_mask
        })
        encoder_hidden = encoder_output[0]

        # Generate as single sequence
        decoder_input = np.ones((1, 1), dtype=np.int64)
        all_tokens = []

        for _ in range(max_tokens * self.num_codebooks):
            decoder_out = self.decoder.run(None, {
                "input_ids": decoder_input,
                "encoder_hidden_states": encoder_hidden,
                "encoder_attention_mask": attention_mask
            })

            logits = decoder_out[0]
            if len(logits.shape) == 3:
                logits = logits[0]  # Take first codebook

            # Sample
            next_logits = logits[-1] if len(logits.shape) > 1 else logits
            probs = softmax(next_logits / 0.8)
            next_token = np.random.choice(len(probs), p=probs)
            all_tokens.append(next_token)

            decoder_input = np.array([[next_token]], dtype=np.int64)

        # Reshape into codebooks
        codes = np.array(all_tokens).reshape(self.num_codebooks, -1)
        audio_codes = codes.reshape(1, 1, self.num_codebooks, -1)

        # Decode
        audio_output = self.codec.run(None, {"audio_codes": audio_codes})
        audio_values = audio_output[0].squeeze()

        # Normalize
        audio_values = np.tanh(audio_values * 0.7)

        return audio_values

def softmax(x):
    exp_x = np.exp(x - np.max(x))
    return exp_x / exp_x.sum()

def test():
    model = MusicGenProper()

    prompts = [
        "A calm piano melody with soft strings",
        "Upbeat electronic dance music with clear bass"
    ]

    for i, prompt in enumerate(prompts, 1):
        print(f"\n{'='*60}")
        print(f"Test {i}: {prompt}")

        # Try interleaved generation
        audio1 = model.generate_music_interleaved(prompt, max_tokens=128)
        sf.write(f"proper_{i}_interleaved.wav", audio1, 32000)
        print(f"  Saved: proper_{i}_interleaved.wav ({len(audio1)/32000:.1f}s)")

        # Try flattened generation
        audio2 = model.generate_music_flatten(prompt, max_tokens=32)  # Less tokens since it's multiplied
        sf.write(f"proper_{i}_flatten.wav", audio2, 32000)
        print(f"  Saved: proper_{i}_flatten.wav ({len(audio2)/32000:.1f}s)")

if __name__ == "__main__":
    test()