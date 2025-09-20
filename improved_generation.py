#!/usr/bin/env python3
"""
Improved TinyMusician generation with multiple techniques
"""

import numpy as np
import onnxruntime as ort
from tokenizers import Tokenizer
import soundfile as sf
from scipy import signal
import time

class ImprovedTinyMusician:
    def __init__(self, assets_path="assets"):
        self.assets_path = assets_path
        self.num_codebooks = 4
        self.setup_tokenizer()
        self.setup_models()

    def setup_tokenizer(self):
        from pathlib import Path
        tokenizer_path = Path(self.assets_path) / "tokenizer.json"
        self.tokenizer = Tokenizer.from_file(str(tokenizer_path))

    def setup_models(self):
        # Try CoreML first for M2 optimization, fallback to CPU
        providers = ['CoreMLExecutionProvider', 'CPUExecutionProvider']
        try:
            self.encoder = ort.InferenceSession(f"{self.assets_path}/text_encoder.onnx", providers=providers)
            self.decoder = ort.InferenceSession(f"{self.assets_path}/decoder_model_distilled.onnx", providers=providers)
            self.codec = ort.InferenceSession(f"{self.assets_path}/encodec_decode.onnx", providers=providers)
            print("✅ Using CoreML acceleration (if available)")
        except:
            providers = ['CPUExecutionProvider']
            self.encoder = ort.InferenceSession(f"{self.assets_path}/text_encoder.onnx", providers=providers)
            self.decoder = ort.InferenceSession(f"{self.assets_path}/decoder_model_distilled.onnx", providers=providers)
            self.codec = ort.InferenceSession(f"{self.assets_path}/encodec_decode.onnx", providers=providers)
            print("ℹ️ Using CPU execution")

    def generate_music_enhanced(self, prompt, max_tokens=256, temperature=0.8, top_k=50, top_p=0.95):
        """Enhanced generation with multiple improvements"""
        print(f"\n🎵 Enhanced Generation: '{prompt}'")
        print(f"   Parameters: temp={temperature}, top_k={top_k}, top_p={top_p}")

        # 1. Tokenize and encode
        encoding = self.tokenizer.encode(prompt)
        input_ids = np.array([encoding.ids], dtype=np.int64)
        attention_mask = np.array([encoding.attention_mask], dtype=np.int64)

        encoder_output = self.encoder.run(None, {
            "input_ids": input_ids,
            "attention_mask": attention_mask
        })
        encoder_hidden = encoder_output[0]

        # 2. Initialize with varied start tokens to break symmetry
        decoder_input_ids = np.array([
            [1],    # CB0: Bass/Low frequencies
            [10],   # CB1: Mid-low
            [20],   # CB2: Mid-high
            [30],   # CB3: High frequencies
        ], dtype=np.int64)

        generated_codes = [[] for _ in range(self.num_codebooks)]

        # 3. Generate with advanced sampling
        for step in range(max_tokens):
            if step % 50 == 0:
                # Adaptive temperature - start warm, cool down
                current_temp = temperature * (1 - step/max_tokens * 0.3)
                if step % 50 == 0 and step > 0:
                    print(f"    Step {step}/{max_tokens}, temp={current_temp:.2f}")

            decoder_outputs = self.decoder.run(None, {
                "input_ids": decoder_input_ids,
                "encoder_hidden_states": encoder_hidden,
                "encoder_attention_mask": attention_mask
            })

            logits = decoder_outputs[0]
            next_tokens = []

            for cb in range(self.num_codebooks):
                cb_logits = logits[cb, -1, :]

                # Apply temperature with codebook-specific adjustment
                # Lower frequencies (bass) more stable, higher frequencies more varied
                cb_temp = current_temp * (0.8 + cb * 0.1)
                cb_logits = cb_logits / cb_temp

                # Top-k + Top-p (nucleus) sampling
                next_token = self.nucleus_sampling(cb_logits, top_k, top_p)

                # Apply repetition penalty for diversity
                if len(generated_codes[cb]) > 0:
                    recent_tokens = generated_codes[cb][-20:]  # Last 20 tokens
                    for token in set(recent_tokens):
                        count = recent_tokens.count(token)
                        if count > 2:  # Penalize if appears more than twice
                            cb_logits[token] -= 2.0 * count

                next_tokens.append(next_token)
                generated_codes[cb].append(next_token)

            decoder_input_ids = np.array(next_tokens).reshape(self.num_codebooks, 1).astype(np.int64)

        # 4. Apply manual delay pattern for better coherence
        delayed_codes = self.apply_smooth_delay(generated_codes)

        # 5. Convert to audio
        audio_codes = np.array(delayed_codes).reshape(1, 1, self.num_codebooks, -1)
        audio_output = self.codec.run(None, {"audio_codes": audio_codes})
        audio_values = audio_output[0].squeeze()

        # 6. Post-process audio
        audio_values = self.post_process_audio(audio_values)

        return audio_values

    def nucleus_sampling(self, logits, top_k=50, top_p=0.95):
        """Combined top-k and top-p sampling"""
        # Top-k filtering
        if top_k > 0:
            top_k = min(top_k, len(logits))
            indices_to_keep = np.argpartition(logits, -top_k)[-top_k:]
            filtered_logits = np.full_like(logits, -float('inf'))
            filtered_logits[indices_to_keep] = logits[indices_to_keep]
        else:
            filtered_logits = logits

        # Convert to probabilities
        exp_logits = np.exp(filtered_logits - np.max(filtered_logits))
        probs = exp_logits / exp_logits.sum()

        # Top-p (nucleus) filtering
        sorted_indices = np.argsort(probs)[::-1]
        sorted_probs = probs[sorted_indices]
        cumsum_probs = np.cumsum(sorted_probs)

        # Find cutoff
        cutoff_idx = np.searchsorted(cumsum_probs, top_p) + 1
        indices_to_keep = sorted_indices[:cutoff_idx]

        # Renormalize
        filtered_probs = np.zeros_like(probs)
        filtered_probs[indices_to_keep] = probs[indices_to_keep]
        filtered_probs = filtered_probs / filtered_probs.sum()

        # Sample
        return np.random.choice(len(filtered_probs), p=filtered_probs)

    def apply_smooth_delay(self, codes, max_delay=3):
        """Apply smooth delay pattern with crossfade"""
        delayed = []
        for cb_idx, cb_codes in enumerate(codes):
            delay = cb_idx * 1  # 1 sample delay per codebook
            # Add delay with smooth transition
            delayed_codes = [0] * delay + cb_codes
            delayed.append(delayed_codes)

        # Ensure same length
        max_len = max(len(cb) for cb in delayed)
        for cb in delayed:
            while len(cb) < max_len:
                cb.append(0)

        return delayed

    def post_process_audio(self, audio):
        """Advanced audio post-processing"""
        # 1. Remove DC offset
        audio = audio - np.mean(audio)

        # 2. Apply gentle compression
        threshold = 0.5
        ratio = 3.0
        mask = np.abs(audio) > threshold
        audio[mask] = np.sign(audio[mask]) * (threshold + (np.abs(audio[mask]) - threshold) / ratio)

        # 3. Apply subtle EQ to reduce harshness
        # Reduce high frequencies that sound metallic
        b, a = signal.butter(2, 8000, fs=32000, btype='low')
        audio = signal.filtfilt(b, a, audio)

        # 4. Add tiny bit of reverb for naturalness
        audio = self.add_reverb(audio, mix=0.1)

        # 5. Final normalization with headroom
        max_val = np.abs(audio).max()
        if max_val > 0:
            audio = audio / max_val * 0.9

        return audio

    def add_reverb(self, audio, mix=0.1, decay=0.3):
        """Simple reverb using delays"""
        reverb = np.zeros_like(audio)
        delays = [1103, 1759, 2111, 2503]  # Prime number delays
        gains = [0.5, 0.3, 0.2, 0.1]

        for delay, gain in zip(delays, gains):
            if len(audio) > delay:
                delayed = np.pad(audio, (delay, 0))[:-delay]
                reverb += delayed * gain * decay

        return audio * (1 - mix) + reverb * mix

def test_improvements():
    """Test different improvement strategies"""
    model = ImprovedTinyMusician()

    test_configs = [
        ("Classical piano melody", {"temperature": 0.7, "top_k": 40, "top_p": 0.9}),
        ("Electronic dance music with bass", {"temperature": 0.9, "top_k": 60, "top_p": 0.95}),
        ("Smooth jazz saxophone", {"temperature": 0.8, "top_k": 50, "top_p": 0.92}),
    ]

    for i, (prompt, params) in enumerate(test_configs, 1):
        audio = model.generate_music_enhanced(prompt, max_tokens=200, **params)
        filename = f"improved_{i}.wav"
        sf.write(filename, audio, 32000)
        print(f"✅ Saved: {filename} ({len(audio)/32000:.1f}s)")

if __name__ == "__main__":
    test_improvements()