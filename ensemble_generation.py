#!/usr/bin/env python3
"""
Ensemble generation - combine multiple generations for better quality
"""

import numpy as np
import onnxruntime as ort
from tokenizers import Tokenizer
import soundfile as sf
from scipy import signal
import time

class EnsembleTinyMusician:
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
        providers = ['CPUExecutionProvider']
        self.encoder = ort.InferenceSession(f"{self.assets_path}/text_encoder.onnx", providers=providers)
        self.decoder = ort.InferenceSession(f"{self.assets_path}/decoder_model_distilled.onnx", providers=providers)
        self.codec = ort.InferenceSession(f"{self.assets_path}/encodec_decode.onnx", providers=providers)

    def generate_single(self, prompt, max_tokens=256, temperature=0.8, seed=None):
        """Generate a single audio sample"""
        if seed is not None:
            np.random.seed(seed)

        # Encode prompt
        encoding = self.tokenizer.encode(prompt)
        input_ids = np.array([encoding.ids], dtype=np.int64)
        attention_mask = np.array([encoding.attention_mask], dtype=np.int64)

        encoder_output = self.encoder.run(None, {
            "input_ids": input_ids,
            "attention_mask": attention_mask
        })
        encoder_hidden = encoder_output[0]

        # Initialize with different start tokens based on seed
        start_offset = (seed % 100) if seed else 0
        decoder_input_ids = np.array([
            [1 + start_offset % 10],
            [2 + start_offset % 10],
            [3 + start_offset % 10],
            [4 + start_offset % 10],
        ], dtype=np.int64)

        generated_codes = [[] for _ in range(self.num_codebooks)]

        # Generate tokens
        for step in range(max_tokens):
            # Vary temperature slightly based on seed
            temp_variation = 1.0 + (seed % 10 - 5) * 0.02 if seed else 1.0
            current_temp = temperature * temp_variation

            decoder_outputs = self.decoder.run(None, {
                "input_ids": decoder_input_ids,
                "encoder_hidden_states": encoder_hidden,
                "encoder_attention_mask": attention_mask
            })

            logits = decoder_outputs[0]
            next_tokens = []

            for cb in range(self.num_codebooks):
                cb_logits = logits[cb, -1, :]
                cb_logits = cb_logits / current_temp

                # Softmax
                exp_logits = np.exp(cb_logits - np.max(cb_logits))
                probs = exp_logits / exp_logits.sum()

                # Sample with slight top-k variation based on seed
                k = 50 + (seed % 20 - 10) if seed else 50
                k = min(max(30, k), len(probs))
                top_k_idx = np.argpartition(probs, -k)[-k:]
                top_k_probs = probs[top_k_idx]
                top_k_probs = top_k_probs / top_k_probs.sum()

                next_token = np.random.choice(top_k_idx, p=top_k_probs)
                next_tokens.append(next_token)
                generated_codes[cb].append(next_token)

            decoder_input_ids = np.array(next_tokens).reshape(self.num_codebooks, 1).astype(np.int64)

        # Apply delay pattern
        for cb_idx in range(len(generated_codes)):
            delay = cb_idx * 1
            generated_codes[cb_idx] = [0] * delay + generated_codes[cb_idx]

        # Ensure same length
        max_len = max(len(cb) for cb in generated_codes)
        for cb in generated_codes:
            while len(cb) < max_len:
                cb.append(0)

        # Convert to audio
        audio_codes = np.array(generated_codes).reshape(1, 1, self.num_codebooks, -1)
        audio_output = self.codec.run(None, {"audio_codes": audio_codes})
        audio_values = audio_output[0].squeeze()

        return audio_values

    def ensemble_generate(self, prompt, n_samples=3, max_tokens=256, blend_mode="average"):
        """Generate multiple samples and blend them"""
        print(f"\n🎼 Ensemble Generation: '{prompt}'")
        print(f"   Generating {n_samples} variations...")

        samples = []
        sample_qualities = []

        # Generate multiple samples with different seeds
        for i in range(n_samples):
            seed = 42 + i * 137  # Prime number spacing for diversity
            print(f"   Sample {i+1}/{n_samples} (seed={seed})...", end="")

            # Vary parameters slightly for each sample
            temp = 0.8 + (i - n_samples//2) * 0.05
            sample = self.generate_single(prompt, max_tokens, temperature=temp, seed=seed)
            samples.append(sample)

            # Calculate quality metric (RMS energy as proxy)
            quality = np.sqrt(np.mean(sample**2))
            sample_qualities.append(quality)
            print(f" quality={quality:.3f}")

        # Align samples (they might have slightly different lengths)
        min_len = min(len(s) for s in samples)
        samples = [s[:min_len] for s in samples]

        print(f"\n   Blending with mode: {blend_mode}")

        if blend_mode == "average":
            # Simple averaging
            blended = np.mean(samples, axis=0)

        elif blend_mode == "weighted":
            # Weight by quality scores
            weights = np.array(sample_qualities)
            weights = weights / weights.sum()
            blended = np.average(samples, axis=0, weights=weights)

        elif blend_mode == "median":
            # Take median (robust to outliers)
            blended = np.median(samples, axis=0)

        elif blend_mode == "best_segments":
            # Pick best segments from each sample
            blended = self.select_best_segments(samples)

        elif blend_mode == "harmonic":
            # Blend in frequency domain for smoother result
            blended = self.harmonic_blend(samples)

        else:
            blended = samples[0]  # Fallback to first

        # Post-process the blended audio
        blended = self.post_process(blended)

        return blended, samples

    def select_best_segments(self, samples, segment_size=8000):
        """Select best segments from each sample"""
        n_samples = len(samples)
        sample_len = len(samples[0])
        n_segments = sample_len // segment_size

        blended = np.zeros(sample_len)

        for seg_idx in range(n_segments):
            start = seg_idx * segment_size
            end = min(start + segment_size, sample_len)

            # Find best segment (highest RMS)
            best_idx = 0
            best_energy = 0

            for i in range(n_samples):
                segment = samples[i][start:end]
                energy = np.sqrt(np.mean(segment**2))
                if energy > best_energy:
                    best_energy = energy
                    best_idx = i

            # Use best segment with crossfade
            if seg_idx > 0:
                # Crossfade with previous segment
                fade_len = min(1000, segment_size // 4)
                fade_in = np.linspace(0, 1, fade_len)
                fade_out = np.linspace(1, 0, fade_len)

                blended[start:start+fade_len] *= fade_out
                blended[start:start+fade_len] += samples[best_idx][start:start+fade_len] * fade_in
                blended[start+fade_len:end] = samples[best_idx][start+fade_len:end]
            else:
                blended[start:end] = samples[best_idx][start:end]

        return blended

    def harmonic_blend(self, samples):
        """Blend in frequency domain"""
        # FFT of all samples
        ffts = [np.fft.rfft(s) for s in samples]

        # Average magnitudes and phases separately
        magnitudes = [np.abs(f) for f in ffts]
        phases = [np.angle(f) for f in ffts]

        # Average magnitude
        avg_magnitude = np.mean(magnitudes, axis=0)

        # Circular mean for phases
        avg_phase = np.angle(np.mean([np.exp(1j * p) for p in phases], axis=0))

        # Reconstruct
        blended_fft = avg_magnitude * np.exp(1j * avg_phase)
        blended = np.fft.irfft(blended_fft, n=len(samples[0]))

        return blended

    def post_process(self, audio):
        """Post-processing pipeline"""
        # Remove DC offset
        audio = audio - np.mean(audio)

        # Gentle compression
        threshold = np.percentile(np.abs(audio), 85)
        mask = np.abs(audio) > threshold
        audio[mask] = np.sign(audio[mask]) * (threshold + (np.abs(audio[mask]) - threshold) * 0.3)

        # Smooth with moving average
        window_size = 5
        audio = np.convolve(audio, np.ones(window_size)/window_size, mode='same')

        # Low-pass filter to reduce harshness
        b, a = signal.butter(3, 10000, fs=32000, btype='low')
        audio = signal.filtfilt(b, a, audio)

        # Normalize
        max_val = np.abs(audio).max()
        if max_val > 0:
            audio = audio / max_val * 0.9

        return audio

def test_ensemble():
    """Test ensemble generation"""
    model = EnsembleTinyMusician()

    prompts = [
        "Upbeat electronic dance music with strong bass",
        "Classical piano sonata in minor key",
        "Smooth jazz with saxophone and drums"
    ]

    blend_modes = ["average", "weighted", "median", "best_segments", "harmonic"]

    for prompt_idx, prompt in enumerate(prompts):
        print(f"\n{'='*60}")
        print(f"Prompt {prompt_idx+1}: {prompt}")
        print('='*60)

        for mode in blend_modes:
            print(f"\nTrying blend mode: {mode}")
            blended, samples = model.ensemble_generate(
                prompt,
                n_samples=3,
                max_tokens=200,
                blend_mode=mode
            )

            # Save blended version
            filename = f"ensemble_{prompt_idx+1}_{mode}.wav"
            sf.write(filename, blended, 32000)
            print(f"✅ Saved: {filename} ({len(blended)/32000:.1f}s)")

            # Also save individual samples for comparison
            if mode == "average":  # Only save individuals once
                for i, sample in enumerate(samples):
                    sf.write(f"ensemble_{prompt_idx+1}_sample{i+1}.wav", sample, 32000)

if __name__ == "__main__":
    # Quick test with just one prompt and blend mode
    model = EnsembleTinyMusician()

    prompt = "Upbeat electronic dance music with clear rhythm and bass"
    print(f"Testing ensemble generation...")

    blended, samples = model.ensemble_generate(
        prompt,
        n_samples=3,
        max_tokens=200,
        blend_mode="harmonic"
    )

    sf.write("ensemble_test.wav", blended, 32000)
    print(f"\n✅ Generated ensemble_test.wav ({len(blended)/32000:.1f}s)")
    print("This should sound smoother than single generations!")