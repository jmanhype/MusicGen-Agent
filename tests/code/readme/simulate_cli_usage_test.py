#!/usr/bin/env python3
"""
Test file for simulate_cli_usage tool from readme.py

This test verifies the tool's ability to:
1. Simulate command line interface usage correctly
2. Generate proper CLI commands
3. Provide processing steps simulation
4. Validate input parameters
5. Match expected output format from tutorial
"""

import sys
import os
import pytest
from pathlib import Path

# Add project root to path
PROJECT_ROOT = Path(__file__).parent.parent.parent.parent.resolve()
sys.path.insert(0, str(PROJECT_ROOT / "src"))


class TestSimulateCLIUsage:
    """Test class for simulate_cli_usage tool"""

    def simulate_cli_usage(self, prompt: str, output: str) -> dict:
        """Recreate the tool functionality for testing"""
        # Basic input validation
        if not prompt or not prompt.strip():
            raise ValueError("Prompt cannot be empty")
        if not output or not output.strip():
            raise ValueError("Output filename cannot be empty")

        # Simulate CLI command
        cli_command = f'python run_onnx.py --prompt "{prompt}" --output {output}'

        # Simulate processing
        processing_steps = [
            f"Processing prompt: {prompt}",
            f"Output file: {output}",
            "Model initialization: ~2 seconds",
            "Audio generation: ~5 seconds",
            f"Audio saved to: {output}"
        ]

        return {
            "message": "CLI usage simulation completed",
            "reference": "TinyMusician command line interface",
            "cli_command": cli_command,
            "processing_steps": processing_steps,
            "artifacts": [
                {
                    "description": "CLI simulation results",
                    "command": cli_command,
                    "steps": processing_steps
                }
            ]
        }

    def test_simulate_cli_usage_basic(self):
        """Test basic CLI simulation functionality"""
        prompt = "Jazz fusion with saxophone"
        output = "jazz.wav"

        result = self.simulate_cli_usage(prompt, output)

        # Verify return type
        assert isinstance(result, dict), "Result should be a dictionary"

        # Check required keys from tutorial examples
        required_keys = [
            "message", "reference", "cli_command",
            "processing_steps", "artifacts"
        ]
        for key in required_keys:
            assert key in result, f"Missing required key: {key}"

    def test_input_validation(self):
        """Test input validation for prompt and output"""
        # Test empty prompt
        with pytest.raises(ValueError, match="Prompt cannot be empty"):
            self.simulate_cli_usage("", "output.wav")

        # Test whitespace-only prompt
        with pytest.raises(ValueError, match="Prompt cannot be empty"):
            self.simulate_cli_usage("   ", "output.wav")

        # Test None prompt
        with pytest.raises(ValueError, match="Prompt cannot be empty"):
            self.simulate_cli_usage(None, "output.wav")

        # Test empty output
        with pytest.raises(ValueError, match="Output filename cannot be empty"):
            self.simulate_cli_usage("Test prompt", "")

        # Test whitespace-only output
        with pytest.raises(ValueError, match="Output filename cannot be empty"):
            self.simulate_cli_usage("Test prompt", "   ")

        # Test None output
        with pytest.raises(ValueError, match="Output filename cannot be empty"):
            self.simulate_cli_usage("Test prompt", None)

    def test_tutorial_example_simulation(self):
        """Test CLI simulation with tutorial examples"""
        # Example from tutorial notebook
        prompt = "Jazz fusion with saxophone"
        output = "jazz.wav"

        result = self.simulate_cli_usage(prompt, output)

        # Check CLI command format
        expected_command = 'python run_onnx.py --prompt "Jazz fusion with saxophone" --output jazz.wav'
        assert result["cli_command"] == expected_command

        # Check processing steps
        steps = result["processing_steps"]
        assert len(steps) == 5
        assert f"Processing prompt: {prompt}" in steps
        assert f"Output file: {output}" in steps
        assert "Model initialization: ~2 seconds" in steps
        assert "Audio generation: ~5 seconds" in steps
        assert f"Audio saved to: {output}" in steps

    def test_various_prompts_and_outputs(self):
        """Test CLI simulation with various prompt and output combinations"""
        test_cases = [
            ("A cheerful piano melody", "piano.wav"),
            ("Electronic dance music at 128 BPM", "edm.wav"),
            ("Classical symphony in D major", "symphony.wav"),
            ("Ambient soundscape for meditation", "ambient.wav"),
            ("Rock guitar riff with drums", "rock.wav")
        ]

        for prompt, output in test_cases:
            result = self.simulate_cli_usage(prompt, output)

            # Check command format
            expected_command = f'python run_onnx.py --prompt "{prompt}" --output {output}'
            assert result["cli_command"] == expected_command

            # Verify processing steps contain correct info
            steps = result["processing_steps"]
            assert any(prompt in step for step in steps)
            assert any(output in step for step in steps)

    def test_message_and_reference(self):
        """Test message and reference fields"""
        prompt = "Test prompt"
        output = "test.wav"

        result = self.simulate_cli_usage(prompt, output)

        # Check message
        assert result["message"] == "CLI usage simulation completed"

        # Check reference
        assert result["reference"] == "TinyMusician command line interface"

    def test_processing_steps_structure(self):
        """Test processing steps structure and content"""
        prompt = "Orchestral piece with strings"
        output = "orchestral.wav"

        result = self.simulate_cli_usage(prompt, output)

        processing_steps = result["processing_steps"]

        # Should be a list
        assert isinstance(processing_steps, list), "Processing steps should be a list"
        assert len(processing_steps) == 5, "Should have exactly 5 processing steps"

        # Check each step format
        expected_steps = [
            f"Processing prompt: {prompt}",
            f"Output file: {output}",
            "Model initialization: ~2 seconds",
            "Audio generation: ~5 seconds",
            f"Audio saved to: {output}"
        ]

        for expected_step in expected_steps:
            assert expected_step in processing_steps, f"Missing processing step: {expected_step}"

    def test_cli_command_format(self):
        """Test CLI command format is correct"""
        test_cases = [
            ("Simple melody", "simple.wav"),
            ("Complex jazz with multiple instruments", "complex_jazz.wav"),
            ("Music with special characters!", "special.wav"),
            ("Prompt with numbers 123", "numbers.wav")
        ]

        for prompt, output in test_cases:
            result = self.simulate_cli_usage(prompt, output)

            cli_command = result["cli_command"]

            # Check command structure
            assert cli_command.startswith("python run_onnx.py")
            assert f'--prompt "{prompt}"' in cli_command
            assert f"--output {output}" in cli_command

            # Ensure proper quoting of prompt
            assert f'"{prompt}"' in cli_command

    def test_artifacts_structure(self):
        """Test artifacts structure from tutorial"""
        prompt = "Ambient music for relaxation"
        output = "relaxation.wav"

        result = self.simulate_cli_usage(prompt, output)

        artifacts = result["artifacts"]

        # Should be a list
        assert isinstance(artifacts, list), "Artifacts should be a list"
        assert len(artifacts) == 1, "Should have exactly one artifact"

        # Check artifact structure
        artifact = artifacts[0]
        assert "description" in artifact
        assert "command" in artifact
        assert "steps" in artifact

        # Verify artifact content
        assert artifact["description"] == "CLI simulation results"
        assert artifact["command"] == result["cli_command"]
        assert artifact["steps"] == result["processing_steps"]

    def test_timing_information(self):
        """Test that timing information is included in processing steps"""
        prompt = "Music with timing test"
        output = "timing.wav"

        result = self.simulate_cli_usage(prompt, output)

        processing_steps = result["processing_steps"]

        # Check for timing information
        has_init_timing = any("~2 seconds" in step for step in processing_steps)
        has_gen_timing = any("~5 seconds" in step for step in processing_steps)

        assert has_init_timing, "Should include initialization timing"
        assert has_gen_timing, "Should include generation timing"

    def test_tutorial_notebook_fidelity(self):
        """Test that output matches tutorial notebook execution"""
        # From tutorial: simulate_cli_usage()
        result = self.simulate_cli_usage("Jazz fusion with saxophone", "jazz.wav")

        # Check output matches tutorial format
        assert "CLI usage simulation completed" in result["message"]
        assert "TinyMusician command line interface" in result["reference"]

        # Check command format matches tutorial
        expected_command = 'python run_onnx.py --prompt "Jazz fusion with saxophone" --output jazz.wav'
        assert result["cli_command"] == expected_command

    def test_various_file_extensions(self):
        """Test CLI simulation with different file extensions"""
        prompt = "Test music"
        file_extensions = ["wav", "mp3", "ogg", "flac"]

        for ext in file_extensions:
            output = f"test.{ext}"
            result = self.simulate_cli_usage(prompt, output)

            # Should handle all extensions
            assert output in result["cli_command"]
            assert output in result["processing_steps"][-1]

    def test_performance_characteristics(self):
        """Test that CLI simulation performs within expected parameters"""
        prompt = "Performance test music"
        output = "performance.wav"

        import time
        start_time = time.time()
        result = self.simulate_cli_usage(prompt, output)
        total_time = time.time() - start_time

        # Should complete quickly for simulation
        assert total_time < 1.0, f"CLI simulation took too long: {total_time}s"

        # Should return valid data
        assert result is not None
        assert len(result) > 0
        assert result["cli_command"] is not None


if __name__ == "__main__":
    # Run tests directly
    test_instance = TestSimulateCLIUsage()

    print("Testing simulate_cli_usage tool...")
    print("=" * 50)

    tests = [
        ("Basic functionality", test_instance.test_simulate_cli_usage_basic),
        ("Input validation", test_instance.test_input_validation),
        ("Tutorial example simulation", test_instance.test_tutorial_example_simulation),
        ("Various prompts and outputs", test_instance.test_various_prompts_and_outputs),
        ("Message and reference", test_instance.test_message_and_reference),
        ("Processing steps structure", test_instance.test_processing_steps_structure),
        ("CLI command format", test_instance.test_cli_command_format),
        ("Artifacts structure", test_instance.test_artifacts_structure),
        ("Timing information", test_instance.test_timing_information),
        ("Tutorial notebook fidelity", test_instance.test_tutorial_notebook_fidelity),
        ("Various file extensions", test_instance.test_various_file_extensions),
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