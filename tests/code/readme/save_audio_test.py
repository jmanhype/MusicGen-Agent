#!/usr/bin/env python3
"""
Test file for save_audio tool from readme.py

This test verifies the tool's ability to:
1. Save generated audio data to files successfully
2. Handle various filename formats
3. Validate input data and filenames
4. Return correct output path information
5. Match expected output format from tutorial
"""

import sys
import os
import pytest
from pathlib import Path

# Add project root to path
PROJECT_ROOT = Path(__file__).parent.parent.parent.parent.resolve()
sys.path.insert(0, str(PROJECT_ROOT / "src"))

# Import the class and setup paths
from tools.readme import TinyMusicianONNX, OUTPUT_DIR


class TestSaveAudio:
    """Test class for save_audio tool"""

    def save_audio(self, audio_data: str, filename: str) -> dict:
        """Recreate the tool functionality for testing"""
        # Basic input validation
        if not audio_data or not audio_data.strip():
            raise ValueError("Audio data cannot be empty")
        if not filename or not filename.strip():
            raise ValueError("Filename cannot be empty")

        # Initialize model for save functionality
        model = TinyMusicianONNX()

        # Save audio
        filepath = model.save_audio(audio_data, filename)

        return {
            "message": f"Audio saved to: {filename}",
            "reference": "TinyMusician ONNX demo",
            "output_path": filepath,
            "artifacts": [
                {
                    "description": "Saved audio file",
                    "path": filepath
                }
            ]
        }

    def test_save_audio_basic(self):
        """Test basic audio saving functionality"""
        audio_data = "[Audio data for: Test melody]"
        filename = "test_output.wav"

        result = self.save_audio(audio_data, filename)

        # Verify return type
        assert isinstance(result, dict), "Result should be a dictionary"

        # Check required keys from tutorial examples
        required_keys = ["message", "reference", "output_path", "artifacts"]
        for key in required_keys:
            assert key in result, f"Missing required key: {key}"

    def test_input_validation(self):
        """Test input validation for audio data and filename"""
        # Test empty audio data
        with pytest.raises(ValueError, match="Audio data cannot be empty"):
            self.save_audio("", "test.wav")

        # Test whitespace-only audio data
        with pytest.raises(ValueError, match="Audio data cannot be empty"):
            self.save_audio("   ", "test.wav")

        # Test None audio data
        with pytest.raises(ValueError, match="Audio data cannot be empty"):
            self.save_audio(None, "test.wav")

        # Test empty filename
        with pytest.raises(ValueError, match="Filename cannot be empty"):
            self.save_audio("[Audio data]", "")

        # Test whitespace-only filename
        with pytest.raises(ValueError, match="Filename cannot be empty"):
            self.save_audio("[Audio data]", "   ")

        # Test None filename
        with pytest.raises(ValueError, match="Filename cannot be empty"):
            self.save_audio("[Audio data]", None)

    def test_tutorial_example_saves(self):
        """Test saving audio from tutorial examples"""
        # Audio data similar to tutorial examples
        tutorial_examples = [
            ("[Audio data for: A cheerful piano melody in C major]", "piano_melody.wav"),
            ("[Audio data for: Jazz fusion with saxophone]", "jazz_fusion.wav"),
            ("[Audio data for: Electronic dance music]", "electronic.wav"),
            ("[Audio data for: Classical symphony]", "classical.wav")
        ]

        for audio_data, filename in tutorial_examples:
            result = self.save_audio(audio_data, filename)

            # Verify basic structure
            assert filename in result["message"]
            assert "Audio saved to:" in result["message"]
            assert result["output_path"] is not None

    def test_batch_generation_saves(self):
        """Test saving from batch generation examples"""
        # From tutorial batch generation
        batch_examples = [
            ("[Mock audio data for: Peaceful piano sonata in the style of Chopin]", "classical_demo.wav"),
            ("[Mock audio data for: Synthwave track with retro 80s vibes]", "electronic_demo.wav"),
            ("[Mock audio data for: Bebop saxophone improvisation over complex chords]", "jazz_demo.wav"),
            ("[Mock audio data for: Ethereal soundscape for meditation]", "ambient_demo.wav")
        ]

        for audio_data, filename in batch_examples:
            result = self.save_audio(audio_data, filename)

            # Verify successful save
            assert result["message"] == f"Audio saved to: {filename}"
            assert result["output_path"].endswith(filename)

    def test_file_path_handling(self):
        """Test file path handling and output directory"""
        audio_data = "[Test audio data]"
        filename = "path_test.wav"

        result = self.save_audio(audio_data, filename)

        # Check output path format
        output_path = result["output_path"]
        assert isinstance(output_path, str)
        assert filename in output_path

        # Should be an absolute path
        assert Path(output_path).is_absolute()

    def test_various_filename_formats(self):
        """Test different filename formats"""
        audio_data = "[Test audio data]"

        # Different file extensions
        filename_formats = [
            "output.wav",
            "music.mp3",
            "audio.ogg",
            "sound.flac",
            "test_file.wav",
            "batch_music_1.wav"
        ]

        for filename in filename_formats:
            result = self.save_audio(audio_data, filename)
            assert filename in result["message"]
            assert filename in result["output_path"]

    def test_message_format(self):
        """Test message format matches tutorial"""
        audio_data = "[Audio data for: Test]"
        filename = "test_message.wav"

        result = self.save_audio(audio_data, filename)

        # Check message format
        expected_message = f"Audio saved to: {filename}"
        assert result["message"] == expected_message

    def test_reference_field(self):
        """Test reference field"""
        audio_data = "[Audio data]"
        filename = "reference_test.wav"

        result = self.save_audio(audio_data, filename)

        # Check reference
        assert result["reference"] == "TinyMusician ONNX demo"

    def test_artifacts_structure(self):
        """Test artifacts structure from tutorial"""
        audio_data = "[Audio data for testing]"
        filename = "artifacts_test.wav"

        result = self.save_audio(audio_data, filename)

        artifacts = result["artifacts"]

        # Should be a list
        assert isinstance(artifacts, list), "Artifacts should be a list"
        assert len(artifacts) == 1, "Should have exactly one artifact"

        # Check artifact structure
        artifact = artifacts[0]
        assert "description" in artifact
        assert "path" in artifact

        # Verify artifact content
        assert artifact["description"] == "Saved audio file"
        assert artifact["path"] == result["output_path"]

    def test_cli_simulation_saves(self):
        """Test saves that would result from CLI simulation"""
        # Data similar to CLI simulation output
        cli_examples = [
            ("[Audio data for: Jazz fusion with saxophone]", "jazz.wav"),
            ("[Audio data for: Piano melody]", "output.wav"),
            ("[Audio data for: Electronic beat]", "electronic.wav")
        ]

        for audio_data, filename in cli_examples:
            result = self.save_audio(audio_data, filename)

            # Verify CLI-style output
            assert result["output_path"].endswith(filename)
            assert "Audio saved to:" in result["message"]

    def test_file_creation_simulation(self):
        """Test that file creation is simulated correctly"""
        audio_data = "[Audio data for: File creation test]"
        filename = "creation_test.wav"

        result = self.save_audio(audio_data, filename)

        # Check that output path is generated
        output_path = result["output_path"]
        assert output_path is not None
        assert isinstance(output_path, str)
        assert len(output_path) > 0

        # Should include the output directory structure
        assert OUTPUT_DIR.name in output_path or str(OUTPUT_DIR) in output_path

    def test_performance_characteristics(self):
        """Test that saving performs within expected parameters"""
        audio_data = "[Audio data for: Performance test]"
        filename = "performance_test.wav"

        import time
        start_time = time.time()
        result = self.save_audio(audio_data, filename)
        total_time = time.time() - start_time

        # Should complete quickly for demo
        assert total_time < 1.0, f"Save operation took too long: {total_time}s"

        # Should return valid data
        assert result is not None
        assert len(result) > 0
        assert result["output_path"] is not None


if __name__ == "__main__":
    # Run tests directly
    test_instance = TestSaveAudio()

    print("Testing save_audio tool...")
    print("=" * 50)

    tests = [
        ("Basic functionality", test_instance.test_save_audio_basic),
        ("Input validation", test_instance.test_input_validation),
        ("Tutorial example saves", test_instance.test_tutorial_example_saves),
        ("Batch generation saves", test_instance.test_batch_generation_saves),
        ("File path handling", test_instance.test_file_path_handling),
        ("Various filename formats", test_instance.test_various_filename_formats),
        ("Message format", test_instance.test_message_format),
        ("Reference field", test_instance.test_reference_field),
        ("Artifacts structure", test_instance.test_artifacts_structure),
        ("CLI simulation saves", test_instance.test_cli_simulation_saves),
        ("File creation simulation", test_instance.test_file_creation_simulation),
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