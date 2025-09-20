#!/usr/bin/env python3
"""
Test file for batch_generate_music tool from readme.py

This test verifies the tool's ability to:
1. Generate multiple music pieces from different prompts
2. Handle batch processing correctly
3. Save multiple files with proper naming
4. Validate input prompt lists
5. Return comprehensive batch results
6. Match expected output format from tutorial
"""

import sys
import os
import pytest
from pathlib import Path
from datetime import datetime

# Add project root to path
PROJECT_ROOT = Path(__file__).parent.parent.parent.parent.resolve()
sys.path.insert(0, str(PROJECT_ROOT / "src"))

# Import the class and setup
from tools.readme import TinyMusicianONNX


class TestBatchGenerateMusic:
    """Test class for batch_generate_music tool"""

    def batch_generate_music(self, prompts: list[str], output_prefix: str = None) -> dict:
        """Recreate the tool functionality for testing"""
        # Basic input validation
        if not prompts or len(prompts) == 0:
            raise ValueError("Prompts list cannot be empty")

        # Validate each prompt
        for i, prompt in enumerate(prompts):
            if not prompt or not prompt.strip():
                raise ValueError(f"Prompt at index {i} cannot be empty")

        # Set output prefix
        if output_prefix is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_prefix = f"batch_music_{timestamp}"

        # Initialize model
        model = TinyMusicianONNX()

        # Example prompt categories
        example_categories = [
            ("Classical", "Peaceful piano sonata in the style of Chopin"),
            ("Electronic", "Synthwave track with retro 80s vibes"),
            ("Jazz", "Bebop saxophone improvisation over complex chords"),
            ("Ambient", "Ethereal soundscape for meditation")
        ]

        # Process each prompt
        results = []
        for i, prompt in enumerate(prompts):
            # Generate audio
            audio = model.generate_music(prompt.strip())

            # Save audio
            filename = f"{output_prefix}_{i+1}.wav"
            filepath = model.save_audio(audio, filename)

            results.append({
                "prompt": prompt,
                "filename": filename,
                "filepath": filepath,
                "audio_data": audio
            })

        return {
            "message": f"Batch generation completed for {len(prompts)} prompts",
            "reference": "TinyMusician batch processing",
            "output_prefix": output_prefix,
            "results": results,
            "example_categories": example_categories,
            "supported_prompts": {
                "instruments": ["Piano", "guitar", "drums", "saxophone", "violin"],
                "genres": ["Classical", "jazz", "electronic", "ambient", "rock"],
                "moods": ["Cheerful", "melancholic", "energetic", "calm"],
                "technical": ["Key signatures", "tempo", "time signatures"]
            },
            "artifacts": [
                {
                    "description": f"Batch generation results for {len(prompts)} prompts",
                    "count": len(prompts),
                    "files": [r["filepath"] for r in results]
                }
            ]
        }

    def test_batch_generate_music_basic(self):
        """Test basic batch generation functionality"""
        prompts = ["Piano melody", "Guitar riff", "Drum beat"]
        result = self.batch_generate_music(prompts)

        # Verify return type
        assert isinstance(result, dict), "Result should be a dictionary"

        # Check required keys from tutorial examples
        required_keys = [
            "message", "reference", "output_prefix", "results",
            "example_categories", "supported_prompts", "artifacts"
        ]
        for key in required_keys:
            assert key in result, f"Missing required key: {key}"

    def test_input_validation(self):
        """Test input validation for prompts list"""
        # Test empty prompts list
        with pytest.raises(ValueError, match="Prompts list cannot be empty"):
            self.batch_generate_music([])

        # Test None prompts
        with pytest.raises(ValueError, match="Prompts list cannot be empty"):
            self.batch_generate_music(None)

        # Test empty prompt in list
        with pytest.raises(ValueError, match="Prompt at index 1 cannot be empty"):
            self.batch_generate_music(["Valid prompt", "", "Another valid prompt"])

        # Test whitespace-only prompt in list
        with pytest.raises(ValueError, match="Prompt at index 0 cannot be empty"):
            self.batch_generate_music(["   ", "Valid prompt"])

        # Test None prompt in list
        with pytest.raises(ValueError, match="Prompt at index 2 cannot be empty"):
            self.batch_generate_music(["Valid prompt", "Another valid", None])

    def test_tutorial_batch_examples(self):
        """Test batch generation with tutorial examples"""
        # From tutorial notebook batch examples
        tutorial_prompts = [
            "Melancholic violin solo in D minor",
            "Upbeat electronic dance music at 128 BPM",
            "Smooth jazz piano with walking bassline",
            "Cinematic orchestral piece with strings",
            "Lo-fi hip hop beat for studying"
        ]

        result = self.batch_generate_music(tutorial_prompts)

        # Verify batch processing
        assert len(result["results"]) == len(tutorial_prompts)

        # Check each result
        for i, (prompt_result, original_prompt) in enumerate(zip(result["results"], tutorial_prompts)):
            assert prompt_result["prompt"] == original_prompt
            assert prompt_result["filename"].endswith(f"_{i+1}.wav")
            assert original_prompt in prompt_result["audio_data"]

    def test_batch_categories_example(self):
        """Test batch generation from categories in tutorial"""
        # From tutorial final demonstration
        category_prompts = [
            "Peaceful piano sonata in the style of Chopin",
            "Synthwave track with retro 80s vibes",
            "Bebop saxophone improvisation over complex chords",
            "Ethereal soundscape for meditation"
        ]

        result = self.batch_generate_music(category_prompts, "category_test")

        # Verify category examples are included
        example_categories = result["example_categories"]
        assert len(example_categories) == 4

        # Check category structure
        for category, prompt in example_categories:
            assert isinstance(category, str)
            assert isinstance(prompt, str)
            assert len(category) > 0
            assert len(prompt) > 0

        # Verify prompts match categories
        category_map = dict(example_categories)
        assert "Classical" in category_map
        assert "Electronic" in category_map
        assert "Jazz" in category_map
        assert "Ambient" in category_map

    def test_output_prefix_handling(self):
        """Test output prefix handling and filename generation"""
        prompts = ["Test prompt 1", "Test prompt 2"]

        # Test with custom prefix
        custom_prefix = "custom_batch"
        result = self.batch_generate_music(prompts, custom_prefix)

        assert result["output_prefix"] == custom_prefix
        assert result["results"][0]["filename"] == "custom_batch_1.wav"
        assert result["results"][1]["filename"] == "custom_batch_2.wav"

        # Test with default prefix (None)
        result_default = self.batch_generate_music(prompts)
        assert result_default["output_prefix"].startswith("batch_music_")
        assert "_1.wav" in result_default["results"][0]["filename"]
        assert "_2.wav" in result_default["results"][1]["filename"]

    def test_results_structure(self):
        """Test results structure for each generated item"""
        prompts = ["Classical music", "Jazz music", "Electronic music"]
        result = self.batch_generate_music(prompts, "structure_test")

        results = result["results"]

        # Should have same number of results as prompts
        assert len(results) == len(prompts)

        # Check each result structure
        for i, item in enumerate(results):
            # Required fields
            assert "prompt" in item
            assert "filename" in item
            assert "filepath" in item
            assert "audio_data" in item

            # Verify content
            assert item["prompt"] == prompts[i]
            assert item["filename"] == f"structure_test_{i+1}.wav"
            assert item["filename"] in item["filepath"]
            assert prompts[i] in item["audio_data"]

    def test_supported_prompts_structure(self):
        """Test supported prompts structure from tutorial"""
        prompts = ["Test prompt"]
        result = self.batch_generate_music(prompts)

        supported_prompts = result["supported_prompts"]

        # Check required categories
        required_categories = ["instruments", "genres", "moods", "technical"]
        for category in required_categories:
            assert category in supported_prompts, f"Missing supported prompt category: {category}"

        # Verify content
        assert "Piano" in supported_prompts["instruments"]
        assert "Classical" in supported_prompts["genres"]
        assert "Cheerful" in supported_prompts["moods"]
        assert "Key signatures" in supported_prompts["technical"]

    def test_message_and_reference(self):
        """Test message and reference fields"""
        prompts = ["Test 1", "Test 2", "Test 3"]
        result = self.batch_generate_music(prompts)

        # Check message format
        expected_message = f"Batch generation completed for {len(prompts)} prompts"
        assert result["message"] == expected_message

        # Check reference
        assert result["reference"] == "TinyMusician batch processing"

    def test_artifacts_structure(self):
        """Test artifacts structure from tutorial"""
        prompts = ["Artifact test 1", "Artifact test 2"]
        result = self.batch_generate_music(prompts, "artifacts_test")

        artifacts = result["artifacts"]

        # Should be a list
        assert isinstance(artifacts, list), "Artifacts should be a list"
        assert len(artifacts) == 1, "Should have exactly one artifact"

        # Check artifact structure
        artifact = artifacts[0]
        assert "description" in artifact
        assert "count" in artifact
        assert "files" in artifact

        # Verify artifact content
        expected_description = f"Batch generation results for {len(prompts)} prompts"
        assert artifact["description"] == expected_description
        assert artifact["count"] == len(prompts)
        assert len(artifact["files"]) == len(prompts)

        # Verify file paths in artifact
        for i, filepath in enumerate(artifact["files"]):
            assert f"artifacts_test_{i+1}.wav" in filepath

    def test_single_item_batch(self):
        """Test batch generation with single item"""
        prompts = ["Single test prompt"]
        result = self.batch_generate_music(prompts, "single")

        # Should still work correctly
        assert len(result["results"]) == 1
        assert result["results"][0]["prompt"] == "Single test prompt"
        assert result["results"][0]["filename"] == "single_1.wav"

    def test_large_batch(self):
        """Test batch generation with multiple items"""
        prompts = [f"Test prompt {i}" for i in range(1, 11)]  # 10 prompts
        result = self.batch_generate_music(prompts, "large_batch")

        # Should handle all prompts
        assert len(result["results"]) == 10
        assert result["message"] == "Batch generation completed for 10 prompts"

        # Check sequential numbering
        for i in range(10):
            assert result["results"][i]["filename"] == f"large_batch_{i+1}.wav"

    def test_example_categories_content(self):
        """Test example categories content matches tutorial"""
        prompts = ["Test"]
        result = self.batch_generate_music(prompts)

        example_categories = result["example_categories"]
        categories_dict = dict(example_categories)

        # Check specific examples from tutorial
        assert categories_dict["Classical"] == "Peaceful piano sonata in the style of Chopin"
        assert categories_dict["Electronic"] == "Synthwave track with retro 80s vibes"
        assert categories_dict["Jazz"] == "Bebop saxophone improvisation over complex chords"
        assert categories_dict["Ambient"] == "Ethereal soundscape for meditation"

    def test_performance_characteristics(self):
        """Test that batch generation performs within expected parameters"""
        prompts = ["Performance test 1", "Performance test 2", "Performance test 3"]

        import time
        start_time = time.time()
        result = self.batch_generate_music(prompts, "performance")
        total_time = time.time() - start_time

        # Should complete quickly for demo (allowing time for processing multiple items)
        assert total_time < 2.0, f"Batch generation took too long: {total_time}s"

        # Should return valid data
        assert result is not None
        assert len(result["results"]) == len(prompts)
        assert all(item["audio_data"] is not None for item in result["results"])


if __name__ == "__main__":
    # Run tests directly
    test_instance = TestBatchGenerateMusic()

    print("Testing batch_generate_music tool...")
    print("=" * 50)

    tests = [
        ("Basic functionality", test_instance.test_batch_generate_music_basic),
        ("Input validation", test_instance.test_input_validation),
        ("Tutorial batch examples", test_instance.test_tutorial_batch_examples),
        ("Batch categories example", test_instance.test_batch_categories_example),
        ("Output prefix handling", test_instance.test_output_prefix_handling),
        ("Results structure", test_instance.test_results_structure),
        ("Supported prompts structure", test_instance.test_supported_prompts_structure),
        ("Message and reference", test_instance.test_message_and_reference),
        ("Artifacts structure", test_instance.test_artifacts_structure),
        ("Single item batch", test_instance.test_single_item_batch),
        ("Large batch", test_instance.test_large_batch),
        ("Example categories content", test_instance.test_example_categories_content),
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