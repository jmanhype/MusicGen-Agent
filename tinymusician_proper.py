#!/usr/bin/env python3
"""
TinyMusician proper implementation based on the paper's insights
"""

import numpy as np
import onnxruntime as ort
from tokenizers import Tokenizer
import soundfile as sf
import time

class TinyMusicianProper:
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
        """Load ONNX models with proper providers"""
        # According to paper, should use mixed precision
        providers = ['CPUExecutionProvider']  # CoreML doesn't work properly

        # Load encoder (should be Int8 according to paper)
        encoder_path = f"{self.assets_path}/text_encoder.onnx"
        self.encoder = ort.InferenceSession(encoder_path, providers=providers)

        # Load decoder (should be Float16)
        decoder_path = f"{self.assets_path}/decoder_model_distilled.onnx"
        self.decoder = ort.InferenceSession(decoder_path, providers=providers)

        # Load codec (should stay Float32 for quality)
        codec_path = f"{self.assets_path}/encodec_decode.onnx"
        self.codec = ort.InferenceSession(codec_path, providers=providers)

    def adaptive_temperature(self, step, max_steps, T_begin=1.0, T_final=0.6):
        """
        Adaptive temperature annealing from the paper:
        τ = Tb - (Tb - Tf) × (s/Lmax)
        """
        return T_begin - (T_begin - T_final) * (step / max_steps)

    def generate_music(self, prompt, max_tokens=256):
        """Generate music with proper temperature annealing and codebook handling"""
        print(f"\n🎵 TinyMusician Generation: '{prompt}'")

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

        # 2. Initialize decoder with proper start tokens
        # According to MusicGen, different codebooks can start with different tokens
        # This helps break symmetry - use valid token IDs within vocab range
        decoder_input_ids = np.array([
            [1],     # Codebook 0 - lower frequencies
            [2],     # Codebook 1 - mid-low frequencies
            [3],     # Codebook 2 - mid-high frequencies
            [4],     # Codebook 3 - high frequencies
        ], dtype=np.int64)

        generated_codes = [[] for _ in range(self.num_codebooks)]

        print(f"  Generating {max_tokens} tokens with adaptive temperature...")
        start_time = time.time()

        # 3. Generate with adaptive temperature
        for step in range(max_tokens):
            if step % 50 == 0:
                temp = self.adaptive_temperature(step, max_tokens)
                print(f"    Step {step}/{max_tokens}, temperature={temp:.3f}")

            # Run decoder
            decoder_outputs = self.decoder.run(None, {
                "input_ids": decoder_input_ids,
                "encoder_hidden_states": encoder_hidden,
                "encoder_attention_mask": attention_mask
            })

            logits = decoder_outputs[0]  # Shape: [4, 1, vocab_size]

            # Sample with adaptive temperature
            temperature = self.adaptive_temperature(step, max_tokens)
            next_tokens = []

            for cb in range(self.num_codebooks):
                cb_logits = logits[cb, -1, :]

                # Apply temperature with top-k sampling
                cb_logits = cb_logits / temperature

                # Top-k sampling (k=50 as typical for music generation)
                k = min(50, len(cb_logits))
                top_k_indices = np.argpartition(cb_logits, -k)[-k:]
                top_k_logits = cb_logits[top_k_indices]

                # Softmax over top-k
                exp_logits = np.exp(top_k_logits - np.max(top_k_logits))
                probs = exp_logits / exp_logits.sum()

                # Sample from top-k
                sampled_idx = np.random.choice(k, p=probs)
                next_token = top_k_indices[sampled_idx]

                next_tokens.append(next_token)
                generated_codes[cb].append(next_token)

            # Update decoder input
            decoder_input_ids = np.array(next_tokens).reshape(self.num_codebooks, 1).astype(np.int64)

        elapsed = time.time() - start_time
        print(f"  ✅ Generated in {elapsed:.2f}s")

        # 4. Apply delay pattern (from MusicGen)
        # Each codebook is offset by a small delay to create coherent audio
        delayed_codes = self.apply_delay_pattern(generated_codes, delay=1)

        # 5. Convert to audio codes format
        audio_codes = np.array(delayed_codes).reshape(1, 1, self.num_codebooks, -1)
        print(f"  Audio codes shape: {audio_codes.shape}")

        # 6. Decode to audio (codec should be Float32 for quality)
        print("  Decoding to audio (Float32 precision)...")
        audio_output = self.codec.run(None, {"audio_codes": audio_codes})
        audio_values = audio_output[0]

        # Process audio
        if len(audio_values.shape) == 3:
            audio_values = audio_values.squeeze(0)
        if len(audio_values.shape) == 2:
            audio_values = audio_values.squeeze(0)

        # Apply gentle compression to reduce harshness
        # Using tanh for soft clipping as suggested in audio processing
        audio_values = np.tanh(audio_values * 0.5) * 0.95

        print(f"  Audio shape: {audio_values.shape}")
        print(f"  Audio range: [{audio_values.min():.3f}, {audio_values.max():.3f}]")

        return audio_values

    def apply_delay_pattern(self, codes, delay=1):
        """
        Apply MusicGen-style delay pattern
        Each codebook is delayed by 'delay' timesteps
        """
        max_len = max(len(cb) for cb in codes)
        delayed = []

        for cb_idx, cb_codes in enumerate(codes):
            # Calculate delay for this codebook
            cb_delay = cb_idx * delay

            # Pad beginning with special delay token (e.g., 0)
            delayed_codes = [0] * cb_delay + cb_codes

            # Ensure all have same length
            if len(delayed_codes) > max_len:
                delayed_codes = delayed_codes[:max_len]
            else:
                delayed_codes += [0] * (max_len - len(delayed_codes))

            delayed.append(delayed_codes)

        return delayed

def test():
    """Test TinyMusician with paper's approach"""
    print("="*60)
    print("TinyMusician Proper Implementation Test")
    print("Based on paper: 93% quality, 55% smaller")
    print("="*60)

    model = TinyMusicianProper()

    prompts = [
        "A calm piano melody with soft strings in classical style",
        "Upbeat electronic dance music with deep bass and clear drums",
        "Jazz fusion with saxophone and electric guitar"
    ]

    for i, prompt in enumerate(prompts, 1):
        print(f"\nTest {i}/{len(prompts)}")

        # Generate with different token lengths for variety
        tokens = [100, 150, 200][i-1]
        audio = model.generate_music(prompt, max_tokens=tokens)

        # Save audio
        filename = f"tinymusician_test_{i}.wav"
        sf.write(filename, audio, 32000)

        duration = len(audio) / 32000
        print(f"  Saved: {filename} ({duration:.1f} seconds)")

if __name__ == "__main__":
    test()