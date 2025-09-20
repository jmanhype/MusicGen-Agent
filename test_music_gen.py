#!/usr/bin/env python3
"""
Test TinyMusician music generation
"""

import sys
import os
import time

# Add paths
sys.path.insert(0, 'src/tools')

def test_music_generation():
    """Test actual music generation"""
    print("=" * 60)
    print("Testing TinyMusician Music Generation")
    print("=" * 60)

    try:
        from run_onnx import TinyMusicianONNX

        print("\n1. Initializing TinyMusician model...")
        model = TinyMusicianONNX(assets_path="assets")
        print("✅ Model initialized successfully")

        print("\n2. Generating music from text prompt...")
        prompt = "A happy upbeat electronic dance music track"
        print(f"   Prompt: '{prompt}'")

        start_time = time.time()

        # Generate music (this will return audio array)
        print("   Generating audio...")
        audio_data = model.generate_music(prompt, max_tokens=256)  # ~5 seconds of audio

        elapsed = time.time() - start_time
        print(f"✅ Audio generated in {elapsed:.2f} seconds")

        # Check the output
        if audio_data is not None:
            if hasattr(audio_data, 'shape'):
                print(f"   Audio shape: {audio_data.shape}")
            elif hasattr(audio_data, '__len__'):
                print(f"   Audio length: {len(audio_data)} samples")

            # Save to file
            output_file = "test_output.wav"
            print(f"\n3. Saving audio to {output_file}...")

            import soundfile as sf
            sample_rate = 32000  # TinyMusician default
            sf.write(output_file, audio_data, sample_rate)

            if os.path.exists(output_file):
                size_kb = os.path.getsize(output_file) / 1024
                print(f"✅ Audio saved: {output_file} ({size_kb:.1f} KB)")
                print(f"   Duration: ~{len(audio_data)/sample_rate:.1f} seconds")
                return True
            else:
                print("❌ Failed to save audio file")
                return False
        else:
            print("❌ No audio data generated")
            return False

    except ImportError as e:
        print(f"❌ Import error: {e}")
        print("   Make sure all dependencies are installed:")
        print("   pip install onnxruntime-silicon numpy soundfile")
        return False
    except Exception as e:
        print(f"❌ Error during generation: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_music_generation()

    print("\n" + "=" * 60)
    if success:
        print("🎉 Music generation successful!")
        print("   Check 'test_output.wav' to hear the generated music")
    else:
        print("⚠️ Music generation failed. Check errors above.")
    print("=" * 60)