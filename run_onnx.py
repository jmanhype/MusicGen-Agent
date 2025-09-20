#!/usr/bin/env python3
"""
TinyMusician ONNX Inference Pipeline
Optimized for Apple Silicon M2
"""

import json
import numpy as np
import onnxruntime as ort
import soundfile as sf
import os
import time
from tokenizers import Tokenizer

# Configuration
ASSETS = "onnx_mixed_distilled"
SAMPLE_RATE = 32000
MAX_NEW_TOKENS = 1024

class TinyMusicianONNX:
    def __init__(self, assets_path=ASSETS):
        self.assets_path = assets_path
        self.setup_tokenizer()
        self.setup_models()

    def setup_tokenizer(self):
        """Initialize the tokenizer"""
        tokenizer_path = os.path.join(self.assets_path, "tokenizer.json")
        self.tokenizer = Tokenizer.from_file(tokenizer_path)

    def setup_models(self):
        """Setup ONNX runtime sessions with Apple Silicon optimization"""
        # Configure for Apple Silicon
        providers = ['CoreMLExecutionProvider', 'CPUExecutionProvider']

        # Load encoder
        encoder_path = os.path.join(self.assets_path, "text_encoder.onnx")
        self.encoder_session = ort.InferenceSession(encoder_path, providers=providers)

        # Load decoder
        decoder_path = os.path.join(self.assets_path, "decoder_model_distilled.onnx")
        self.decoder_session = ort.InferenceSession(decoder_path, providers=providers)

        # Load audio codec
        codec_path = os.path.join(self.assets_path, "encodec_decode.onnx")
        self.codec_session = ort.InferenceSession(codec_path, providers=providers)

        # Load delay pattern mask
        mask_path = os.path.join(self.assets_path, "build_delay_pattern_mask.onnx")
        self.mask_session = ort.InferenceSession(mask_path, providers=providers)

    def generate_music(self, prompt, max_tokens=MAX_NEW_TOKENS):
        """Generate music from text prompt"""
        print(f"Generating music for prompt: {prompt}")
        start_time = time.time()

        # Tokenize input
        encoded = self.tokenizer.encode(prompt)
        input_ids = np.array([encoded.ids], dtype=np.int64)
        attention_mask = np.array([encoded.attention_mask], dtype=np.int64)

        # Get text embeddings
        encoder_outputs = self.encoder_session.run(
            None,
            {
                "input_ids": input_ids,
                "attention_mask": attention_mask
            }
        )
        encoder_hidden_states = encoder_outputs[0]

        # Initialize decoder inputs
        decoder_input_ids = np.array([[1]], dtype=np.int64)  # Start token
        past_key_values = None
        generated_tokens = []

        # Generate tokens
        for step in range(max_tokens):
            decoder_inputs = {
                "input_ids": decoder_input_ids,
                "encoder_hidden_states": encoder_hidden_states,
                "encoder_attention_mask": attention_mask
            }

            if past_key_values is not None:
                for i, kv in enumerate(past_key_values):
                    decoder_inputs[f"past_key_values.{i}"] = kv

            outputs = self.decoder_session.run(None, decoder_inputs)

            logits = outputs[0]
            past_key_values = outputs[1:] if len(outputs) > 1 else None

            # Sample next token
            next_token_logits = logits[0, -1, :]
            probs = self.softmax(next_token_logits / 0.8)  # Temperature
            next_token = np.random.choice(len(probs), p=probs)

            generated_tokens.append(next_token)
            decoder_input_ids = np.array([[next_token]], dtype=np.int64)

            # Stop if end token
            if next_token == 2:  # EOS token
                break

        # Convert tokens to audio codes
        audio_codes = np.array(generated_tokens).reshape(1, -1)

        # Decode audio
        audio_values = self.codec_session.run(
            None,
            {"audio_codes": audio_codes}
        )[0]

        # Flatten and normalize
        audio_array = audio_values.squeeze()
        audio_array = np.clip(audio_array, -1, 1)

        elapsed = time.time() - start_time
        print(f"Generation completed in {elapsed:.2f} seconds")

        return audio_array

    @staticmethod
    def softmax(x):
        """Compute softmax values"""
        exp_x = np.exp(x - np.max(x))
        return exp_x / exp_x.sum()

    def save_audio(self, audio_array, filename="output.wav"):
        """Save audio to file"""
        sf.write(filename, audio_array, SAMPLE_RATE)
        print(f"Audio saved to {filename}")
        return filename


def main():
    """Main execution"""
    # Example prompts
    prompts = [
        "A cheerful piano melody in C major",
        "Dark ambient electronic music",
        "Jazz fusion with saxophone lead"
    ]

    # Initialize model
    print("Initializing TinyMusician...")
    model = TinyMusicianONNX()

    # Generate music for each prompt
    for i, prompt in enumerate(prompts):
        print(f"\n--- Example {i+1} ---")
        audio = model.generate_music(prompt)
        output_file = f"output_{i+1}.wav"
        model.save_audio(audio, output_file)
        print(f"Generated: {output_file}")


if __name__ == "__main__":
    main()