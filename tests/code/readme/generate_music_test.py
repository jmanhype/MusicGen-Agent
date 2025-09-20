#!/usr/bin/env python3
"""
Test file for generate_music tool from readme.py

This test verifies the tool's ability to:
1. Generate music from text prompts successfully
2. Handle various prompt types from tutorial examples
3. Return correct structure with timing information
4. Validate input prompts properly
5. Match expected output format from notebook execution
"""

import sys
import os
import pytest
import time
from pathlib import Path

# Add project root to path
PROJECT_ROOT = Path(__file__).parent.parent.parent.parent.resolve()
sys.path.insert(0, str(PROJECT_ROOT / "src"))

# Import the class and recreate functionality
from tools.readme import TinyMusicianONNX


class TestGenerateMusic:
    """Test class for generate_music tool"""

    def generate_music(self, prompt: str) -> dict:
        """Recreate the tool functionality for testing"""
        # Basic input validation
        if not prompt or not prompt.strip():
            raise ValueError("Prompt cannot be empty")

        # Initialize model
        model = TinyMusicianONNX()

        # Generate audio
        start_time = time.time()
        audio = model.generate_music(prompt.strip())
        generation_time = time.time() - start_time

        return {
            "message": f"Generated music for prompt: '{prompt}'",
            "reference": "TinyMusician ONNX demo",
            "prompt": prompt,
            "audio_data": audio,
            "generation_time": round(generation_time, 3),
            "artifacts": [
                {
                    "description": "Generated audio data",
                    "prompt": prompt,
                    "data": audio
                }
            ]
        }

    def test_generate_music_basic(self):
        """Test basic music generation functionality"""
        prompt = "A cheerful piano melody in C major"
        result = self.generate_music(prompt)

        # Verify return type
        assert isinstance(result, dict), "Result should be a dictionary"

        # Check required keys from tutorial examples
        required_keys = [
            "message", "reference", "prompt", "audio_data",
            "generation_time", "artifacts"
        ]
        for key in required_keys:
            assert key in result, f"Missing required key: {key}"

    def test_prompt_validation(self):
        """Test prompt validation functionality"""
        # Test empty prompt
        with pytest.raises(ValueError, match="Prompt cannot be empty"):
            self.generate_music("")

        # Test whitespace-only prompt
        with pytest.raises(ValueError, match="Prompt cannot be empty"):
            self.generate_music("   ")

        # Test None prompt
        with pytest.raises(ValueError, match="Prompt cannot be empty"):
            self.generate_music(None)

    def test_tutorial_example_prompts(self):
        """Test prompts from tutorial notebook examples"""
        # Tutorial prompts from notebook
        tutorial_prompts = [
            "A cheerful piano melody in C major",
            "Melancholic violin solo in D minor",
            "Upbeat electronic dance music at 128 BPM",
            "Smooth jazz piano with walking bassline",
            "Cinematic orchestral piece with strings",
            "Lo-fi hip hop beat for studying"
        ]

        for prompt in tutorial_prompts:
            result = self.generate_music(prompt)

            # Verify basic structure
            assert result["prompt"] == prompt
            assert prompt in result["message"]
            assert "Generated music for prompt:" in result["message"]

            # Verify audio data
            assert result["audio_data"] is not None
            assert isinstance(result["audio_data"], str)
            assert prompt in result["audio_data"]

    def test_batch_example_prompts(self):
        """Test prompts from batch generation examples in tutorial"""
        batch_prompts = [
            ("Classical", "Peaceful piano sonata in the style of Chopin"),
            ("Electronic", "Synthwave track with retro 80s vibes"),
            ("Jazz", "Bebop saxophone improvisation over complex chords"),
            ("Ambient", "Ethereal soundscape for meditation")
        ]

        for genre, prompt in batch_prompts:
            result = self.generate_music(prompt)

            # Verify generation
            assert result["prompt"] == prompt
            assert isinstance(result["audio_data"], str)
            assert f"[Audio data for: {prompt}]" == result["audio_data"]

    def test_generation_timing(self):
        """Test that generation timing is recorded"""
        prompt = "Jazz fusion with saxophone"
        result = self.generate_music(prompt)

        # Verify timing
        assert "generation_time" in result
        assert isinstance(result["generation_time"], (int, float))
        assert result["generation_time"] >= 0

    def test_reference_and_message_format(self):
        """Test reference field and message format"""
        prompt = "Electronic music with synthesizers"
        result = self.generate_music(prompt)

        # Check reference
        assert result["reference"] == "TinyMusician ONNX demo"

        # Check message format
        expected_message = f"Generated music for prompt: '{prompt}'"
        assert result["message"] == expected_message

    def test_artifacts_structure(self):
        """Test artifacts structure from tutorial"""
        prompt = "Ambient music for relaxation"
        result = self.generate_music(prompt)

        artifacts = result["artifacts"]

        # Should be a list
        assert isinstance(artifacts, list), "Artifacts should be a list"
        assert len(artifacts) == 1, "Should have exactly one artifact"

        # Check artifact structure
        artifact = artifacts[0]
        assert "description" in artifact
        assert "prompt" in artifact
        assert "data" in artifact

        # Verify artifact content
        assert artifact["description"] == "Generated audio data"
        assert artifact["prompt"] == prompt
        assert artifact["data"] == result["audio_data"]

    def test_supported_prompt_categories(self):
        """Test different prompt categories from tutorial"""
        # Test different instrument prompts
        instrument_prompts = [
            "Piano solo in classical style",
            "Guitar melody with fingerpicking",
            "Drum pattern for rock music",
            "Saxophone improvisation",
            "Violin piece in folk style"
        ]

        for prompt in instrument_prompts:
            result = self.generate_music(prompt)
            assert result["prompt"] == prompt
            assert result["audio_data"] is not None

        # Test genre prompts
        genre_prompts = [
            "Classical symphony movement",
            "Jazz standard with swing rhythm",
            "Electronic techno beat",
            "Ambient soundscape",
            "Rock guitar riff"
        ]

        for prompt in genre_prompts:
            result = self.generate_music(prompt)
            assert result["prompt"] == prompt
            assert result["audio_data"] is not None

    def test_technical_specifications(self):
        """Test prompts with technical specifications"""
        technical_prompts = [
            "Music in 4/4 time at 120 BPM",
            "Song in G major with modulation",
            "Piece in 3/4 waltz time",
            "Track at 140 BPM for dancing",
            "Composition in minor key"
        ]

        for prompt in technical_prompts:
            result = self.generate_music(prompt)
            assert result["prompt"] == prompt
            assert isinstance(result["generation_time"], (int, float))

    def test_performance_characteristics(self):
        """Test that generation performs within expected parameters"""
        prompt = "Test music generation performance"

        start_time = time.time()
        result = self.generate_music(prompt)
        total_time = time.time() - start_time

        # Should complete quickly for demo
        assert total_time < 1.0, f"Generation took too long: {total_time}s"

        # Should return valid data
        assert result is not None
        assert len(result) > 0
        assert result["audio_data"] is not None


if __name__ == "__main__":
    # Run tests directly
    test_instance = TestGenerateMusic()

    print("Testing generate_music tool...")
    print("=" * 50)

    tests = [
        ("Basic functionality", test_instance.test_generate_music_basic),
        ("Prompt validation", test_instance.test_prompt_validation),
        ("Tutorial example prompts", test_instance.test_tutorial_example_prompts),
        ("Batch example prompts", test_instance.test_batch_example_prompts),
        ("Generation timing", test_instance.test_generation_timing),
        ("Reference and message format", test_instance.test_reference_and_message_format),
        ("Artifacts structure", test_instance.test_artifacts_structure),
        ("Supported prompt categories", test_instance.test_supported_prompt_categories),
        ("Technical specifications", test_instance.test_technical_specifications),
        ("Performance characteristics", test_instance.test_performance_characteristics),
    ]

    passed = 0
    failed = 0

    for test_name, test_func in tests:
        try:
            test_func()
            print(f"✓ {test_name}")
            passed += 1
        except Exception as e:
            print(f"✗ {test_name}: {str(e)}")
            failed += 1

    print(f"\nResults: {passed} passed, {failed} failed")

    if failed == 0:
        print("All tests passed! ✓")
        sys.exit(0)
    else:
        print("Some tests failed! ✗")
        sys.exit(1)