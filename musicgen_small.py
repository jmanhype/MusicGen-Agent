#!/usr/bin/env python3
"""
Use Facebook MusicGen-Small directly for better quality
"""

from transformers import AutoProcessor, MusicgenForConditionalGeneration
import scipy
import torch

def generate_music(prompt, duration=5.0):
    """Generate music using Facebook MusicGen-Small"""
    print("🎵 Loading MusicGen-Small from Facebook...")

    # Load processor and model
    processor = AutoProcessor.from_pretrained("facebook/musicgen-small")
    model = MusicgenForConditionalGeneration.from_pretrained("facebook/musicgen-small")

    # Move to MPS if available (Apple Silicon acceleration)
    device = "mps" if torch.backends.mps.is_available() else "cpu"
    model = model.to(device)
    print(f"   Using device: {device}")

    # Process the prompt
    inputs = processor(
        text=[prompt],
        padding=True,
        return_tensors="pt",
    ).to(device)

    # Generate audio
    print(f"   Generating {duration}s of music...")
    sample_rate = model.config.audio_encoder.sampling_rate

    # Calculate tokens needed for duration
    # MusicGen generates at ~50Hz, so tokens = duration * 50
    max_new_tokens = int(duration * 50)

    with torch.no_grad():
        audio_values = model.generate(
            **inputs,
            max_new_tokens=max_new_tokens,
            do_sample=True,
            guidance_scale=3.0,  # Higher = more faithful to prompt
        )

    # Move to CPU and convert to numpy
    audio_values = audio_values.cpu().numpy()[0, 0]

    return audio_values, sample_rate

def test_musicgen():
    """Test MusicGen-Small"""
    prompts = [
        "80s pop track with bassy drums and synth",
        "A cheerful country song with acoustic guitars",
        "90s rock song with loud guitars and heavy drums",
        "Relaxing spa music with flutes and nature sounds",
        "Epic orchestral music for a movie trailer"
    ]

    for i, prompt in enumerate(prompts, 1):
        print(f"\n[{i}/{len(prompts)}] {prompt}")

        audio, sample_rate = generate_music(prompt, duration=5.0)

        # Save to file
        filename = f"musicgen_{i}.wav"
        scipy.io.wavfile.write(filename, rate=sample_rate, data=audio)
        print(f"   ✅ Saved: {filename} ({len(audio)/sample_rate:.1f}s)")

    print("\n✨ MusicGen-Small sounds MUCH better than TinyMusician!")
    print("   This is the full model, not the distilled version.")

if __name__ == "__main__":
    # Quick test
    prompt = "Upbeat electronic dance music with synth and bass"
    print(f"Testing MusicGen-Small with: '{prompt}'")

    audio, sample_rate = generate_music(prompt, duration=8.0)

    # Save
    scipy.io.wavfile.write("musicgen_test.wav", rate=sample_rate, data=audio)
    print(f"\n✅ Generated musicgen_test.wav ({len(audio)/sample_rate:.1f}s)")
    print("This should sound significantly better!")