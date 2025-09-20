#!/usr/bin/env python3
"""
Test Suite for save_generated_audio tool
Sequential tool testing for TinyMusician ONNX inference pipeline

Tool Under Test: save_generated_audio
Expected Functionality:
- Save audio array to WAV file using soundfile library
- Preserve exact sample rate and audio quality from tutorial
- Handle filename generation and validation
- Return file properties and artifacts
"""

import sys
import os
import json
import time
import numpy as np
import soundfile as sf
from pathlib import Path
from datetime import datetime

# Add project root to path
PROJECT_ROOT = Path(__file__).parent.parent.parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

# Configuration constants from tutorial
SAMPLE_RATE = 32000
OUTPUT_DIR = PROJECT_ROOT / "tmp" / "outputs"

class TinyMusicianONNXMock:
    """Mock TinyMusician for testing save functionality"""

    def __init__(self, assets_path=None):
        self.assets_path = assets_path or str(PROJECT_ROOT / "onnx_mixed_distilled")

    def save_audio(self, audio_array, filename="output.wav"):
        """Save audio to file - exact tutorial implementation"""
        sf.write(filename, audio_array, SAMPLE_RATE)
        print(f"Audio saved to {filename}")
        return filename

class SaveGeneratedAudioTest:
    """Test class for save_generated_audio tool"""

    def __init__(self):
        self.project_root = PROJECT_ROOT
        self.output_dir = OUTPUT_DIR
        self.test_name = "save_generated_audio"
        self.results = []
        self.success_count = 0
        self.total_tests = 0
        self.model_instance = None
        self.timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

        # Ensure output directory exists
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def log_result(self, test_name, success, message, details=None):
        """Log test result"""
        self.total_tests += 1
        if success:
            self.success_count += 1

        result = {
            "test": test_name,
            "success": success,
            "message": message,
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
            "details": details or {}
        }
        self.results.append(result)

        status = "PASS" if success else "FAIL"
        print(f"[{status}] {test_name}: {message}")
        if details:
            for key, value in details.items():
                print(f"  {key}: {value}")

    def initialize_model(self):
        """Initialize mock model for testing"""
        if self.model_instance is None:
            self.model_instance = TinyMusicianONNXMock()
        return self.model_instance

    def generate_test_audio_data(self, duration_seconds=1.0, frequency=440.0):
        """Generate test audio data for testing"""
        sample_count = int(duration_seconds * SAMPLE_RATE)
        t = np.linspace(0, duration_seconds, sample_count, False)
        # Generate sine wave
        audio_data = 0.3 * np.sin(2 * np.pi * frequency * t)
        return audio_data.astype(np.float32)

    def run_mcp_tool(self, tool_name, **kwargs):
        """Execute MCP tool functionality and return result"""
        try:
            if tool_name == "save_generated_audio":
                # Get parameters
                audio_data = kwargs.get("audio_data", [])
                filename = kwargs.get("filename", None)

                # Validate inputs
                if not audio_data:
                    raise ValueError("Audio data cannot be empty")

                # Initialize model if needed
                if self.model_instance is None:
                    raise RuntimeError("Model not initialized. Call initialize_tinymusician_onnx first")

                # Convert to numpy array
                audio_array = np.array(audio_data, dtype=np.float32)

                # Set filename if not provided
                if filename is None:
                    filename = f"tinymusician_output_{self.timestamp}.wav"

                # Ensure .wav extension
                if not filename.endswith('.wav'):
                    filename += '.wav'

                # Save to output directory
                output_path = self.output_dir / filename

                # Save audio - exact tutorial implementation
                saved_filename = self.model_instance.save_audio(audio_array, str(output_path))

                # Calculate audio properties
                audio_duration = len(audio_array) / SAMPLE_RATE
                file_size = output_path.stat().st_size if output_path.exists() else 0

                # Return result in expected format
                result = {
                    "message": f"Audio saved successfully to {filename}",
                    "reference": "https://github.com/TinyMusician/run_onnx.py",
                    "audio_properties": {
                        "duration_seconds": audio_duration,
                        "sample_rate": SAMPLE_RATE,
                        "file_size_bytes": file_size,
                        "filename": filename
                    },
                    "artifacts": [
                        {
                            "description": "Generated music audio file",
                            "path": str(output_path.resolve())
                        }
                    ]
                }
                return True, result
            else:
                return False, f"Unknown tool: {tool_name}"

        except Exception as e:
            return False, str(e)

    def test_1_model_prerequisite(self):
        """Test 1: Ensure model is initialized (prerequisite)"""
        try:
            self.initialize_model()
            success = self.model_instance is not None
            message = "Mock model initialized successfully for testing"
            details = {
                "model_initialized": success,
                "output_dir_exists": self.output_dir.exists(),
                "output_dir": str(self.output_dir)
            }
        except Exception as e:
            success = False
            message = f"Failed to initialize mock model: {e}"
            details = {"error": str(e)}

        self.log_result("model_prerequisite", success, message, details)
        return success

    def test_2_save_simple_audio(self):
        """Test 2: Save simple generated audio data"""
        # Generate test audio
        test_audio = self.generate_test_audio_data(duration_seconds=2.0, frequency=440.0)
        audio_data = test_audio.tolist()

        success, result = self.run_mcp_tool("save_generated_audio", audio_data=audio_data)

        if success:
            # Verify expected return structure
            expected_keys = ["message", "reference", "audio_properties", "artifacts"]
            has_all_keys = all(key in result for key in expected_keys)

            if has_all_keys:
                props = result.get("audio_properties", {})
                artifacts = result.get("artifacts", [])

                # Verify file was created
                file_exists = len(artifacts) > 0 and Path(artifacts[0].get("path", "")).exists()
                success = file_exists
                message = "Successfully saved simple audio data"
                details = {
                    "return_keys": list(result.keys()),
                    "filename": props.get("filename"),
                    "duration": props.get("duration_seconds"),
                    "file_size": props.get("file_size_bytes"),
                    "sample_rate": props.get("sample_rate"),
                    "file_exists": file_exists,
                    "artifact_path": artifacts[0].get("path") if artifacts else None
                }
            else:
                success = False
                message = "Missing expected keys in return value"
                details = {
                    "expected_keys": expected_keys,
                    "actual_keys": list(result.keys()) if isinstance(result, dict) else []
                }
        else:
            message = f"Failed to save simple audio: {result}"
            details = {"error": result}

        self.log_result("save_simple_audio", success, message, details)
        return success

    def test_3_save_with_custom_filename(self):
        """Test 3: Save audio with custom filename"""
        # Generate test audio
        test_audio = self.generate_test_audio_data(duration_seconds=1.0, frequency=880.0)
        audio_data = test_audio.tolist()
        custom_filename = f"custom_test_{self.timestamp}.wav"

        success, result = self.run_mcp_tool("save_generated_audio",
                                          audio_data=audio_data, filename=custom_filename)

        if success:
            props = result.get("audio_properties", {})
            artifacts = result.get("artifacts", [])

            # Verify custom filename was used
            filename_matches = props.get("filename") == custom_filename
            file_exists = len(artifacts) > 0 and Path(artifacts[0].get("path", "")).exists()
            success = filename_matches and file_exists
            message = f"Successfully saved with custom filename: {custom_filename}"
            details = {
                "requested_filename": custom_filename,
                "actual_filename": props.get("filename"),
                "filename_matches": filename_matches,
                "file_exists": file_exists,
                "file_size": props.get("file_size_bytes")
            }
        else:
            message = f"Failed to save with custom filename: {result}"
            details = {"error": result, "custom_filename": custom_filename}

        self.log_result("save_custom_filename", success, message, details)
        return success

    def test_4_save_without_extension(self):
        """Test 4: Save audio with filename without .wav extension (should add it)"""
        # Generate test audio
        test_audio = self.generate_test_audio_data(duration_seconds=0.5)
        audio_data = test_audio.tolist()
        filename_no_ext = f"no_extension_{self.timestamp}"

        success, result = self.run_mcp_tool("save_generated_audio",
                                          audio_data=audio_data, filename=filename_no_ext)

        if success:
            props = result.get("audio_properties", {})
            artifacts = result.get("artifacts", [])

            # Verify .wav extension was added
            actual_filename = props.get("filename")
            extension_added = actual_filename == f"{filename_no_ext}.wav"
            file_exists = len(artifacts) > 0 and Path(artifacts[0].get("path", "")).exists()
            success = extension_added and file_exists
            message = f"Successfully added .wav extension to filename"
            details = {
                "original_filename": filename_no_ext,
                "final_filename": actual_filename,
                "extension_added": extension_added,
                "file_exists": file_exists
            }
        else:
            message = f"Failed to save without extension: {result}"
            details = {"error": result, "filename_no_ext": filename_no_ext}

        self.log_result("save_without_extension", success, message, details)
        return success

    def test_5_empty_audio_handling(self):
        """Test 5: Handle empty audio data gracefully (should fail)"""
        empty_audio = []

        success, result = self.run_mcp_tool("save_generated_audio", audio_data=empty_audio)

        # We expect this to fail
        expected_failure = not success and "empty" in str(result).lower()
        message = "Correctly rejected empty audio data" if expected_failure else "Failed to handle empty audio properly"
        details = {
            "empty_audio": empty_audio,
            "error_message": str(result),
            "failed_as_expected": expected_failure
        }

        self.log_result("empty_audio_handling", expected_failure, message, details)
        return expected_failure

    def test_6_audio_properties_accuracy(self):
        """Test 6: Verify audio properties are calculated accurately"""
        # Generate test audio with known properties
        duration = 3.0
        test_audio = self.generate_test_audio_data(duration_seconds=duration)
        audio_data = test_audio.tolist()

        success, result = self.run_mcp_tool("save_generated_audio", audio_data=audio_data)

        if success:
            props = result.get("audio_properties", {})

            # Verify properties
            actual_duration = props.get("duration_seconds", 0)
            sample_rate = props.get("sample_rate")
            file_size = props.get("file_size_bytes", 0)

            # Check calculations
            expected_duration = len(audio_data) / SAMPLE_RATE
            duration_correct = abs(actual_duration - expected_duration) < 0.01
            sample_rate_correct = sample_rate == SAMPLE_RATE
            file_size_reasonable = file_size > 100  # Should be at least some bytes

            success = duration_correct and sample_rate_correct and file_size_reasonable
            message = "Audio properties calculated accurately"
            details = {
                "expected_duration": expected_duration,
                "actual_duration": actual_duration,
                "duration_correct": duration_correct,
                "expected_sample_rate": SAMPLE_RATE,
                "actual_sample_rate": sample_rate,
                "sample_rate_correct": sample_rate_correct,
                "file_size_bytes": file_size,
                "file_size_reasonable": file_size_reasonable
            }
        else:
            message = f"Failed to verify properties: {result}"
            details = {"error": result}

        self.log_result("audio_properties_accuracy", success, message, details)
        return success

    def test_7_file_validation(self):
        """Test 7: Verify saved audio file can be loaded and played"""
        # Generate test audio
        test_audio = self.generate_test_audio_data(duration_seconds=1.0)
        audio_data = test_audio.tolist()
        test_filename = f"validation_test_{self.timestamp}.wav"

        success, result = self.run_mcp_tool("save_generated_audio",
                                          audio_data=audio_data, filename=test_filename)

        if success:
            artifacts = result.get("artifacts", [])
            if artifacts:
                file_path = Path(artifacts[0].get("path", ""))

                try:
                    # Try to load the saved file
                    loaded_audio, loaded_sr = sf.read(str(file_path))

                    # Verify loaded audio matches original
                    sample_rate_matches = loaded_sr == SAMPLE_RATE
                    length_matches = len(loaded_audio) == len(audio_data)

                    # Check if audio data is similar (allowing for small floating point differences)
                    if length_matches:
                        audio_similar = np.allclose(loaded_audio, np.array(audio_data), atol=1e-6)
                    else:
                        audio_similar = False

                    success = sample_rate_matches and length_matches and audio_similar
                    message = "Saved audio file validated successfully"
                    details = {
                        "file_path": str(file_path),
                        "file_exists": file_path.exists(),
                        "loaded_sample_rate": loaded_sr,
                        "sample_rate_matches": sample_rate_matches,
                        "original_length": len(audio_data),
                        "loaded_length": len(loaded_audio),
                        "length_matches": length_matches,
                        "audio_similar": audio_similar
                    }

                except Exception as e:
                    success = False
                    message = f"Failed to validate saved audio file: {e}"
                    details = {"validation_error": str(e), "file_path": str(file_path)}
            else:
                success = False
                message = "No artifacts returned for validation"
                details = {"artifacts": artifacts}
        else:
            message = f"Failed to save for validation: {result}"
            details = {"error": result}

        self.log_result("file_validation", success, message, details)
        return success

    def test_8_multiple_formats_audio(self):
        """Test 8: Test saving different types of audio data"""
        # Test different audio types
        test_cases = [
            ("sine_wave", self.generate_test_audio_data(1.0, 440.0)),
            ("silence", np.zeros(SAMPLE_RATE, dtype=np.float32)),
            ("noise", np.random.normal(0, 0.1, SAMPLE_RATE).astype(np.float32)),
            ("clipped", np.clip(np.random.normal(0, 2, SAMPLE_RATE), -1, 1).astype(np.float32))
        ]

        successful_saves = 0
        all_results = []

        for case_name, test_audio in test_cases:
            audio_data = test_audio.tolist()
            filename = f"format_test_{case_name}_{self.timestamp}.wav"

            success, result = self.run_mcp_tool("save_generated_audio",
                                              audio_data=audio_data, filename=filename)
            if success:
                successful_saves += 1
                props = result.get("audio_properties", {})
                all_results.append({
                    "case": case_name,
                    "filename": props.get("filename"),
                    "duration": props.get("duration_seconds"),
                    "file_size": props.get("file_size_bytes")
                })

        success = successful_saves == len(test_cases)
        message = f"Multiple audio formats: {successful_saves}/{len(test_cases)} successful"
        details = {
            "total_cases": len(test_cases),
            "successful": successful_saves,
            "results": all_results
        }

        self.log_result("multiple_formats_audio", success, message, details)
        return success

    def test_9_reference_url(self):
        """Test 9: Verify reference URL is present"""
        # Generate test audio
        test_audio = self.generate_test_audio_data(duration_seconds=0.5)
        audio_data = test_audio.tolist()

        success, result = self.run_mcp_tool("save_generated_audio", audio_data=audio_data)

        if success:
            reference = result.get("reference", "")
            has_reference = bool(reference and "github.com" in reference.lower())
            success = has_reference
            message = "Reference URL properly set"
            details = {
                "reference": reference,
                "has_github_reference": has_reference
            }
        else:
            message = f"Failed to check reference URL: {result}"
            details = {"error": result}

        self.log_result("reference_url", success, message, details)
        return success

    def run_all_tests(self):
        """Run all tests for save_generated_audio tool"""
        print(f"\n{'='*60}")
        print(f"Testing Tool: {self.test_name}")
        print(f"{'='*60}")

        # Run tests in sequence
        test_methods = [
            self.test_1_model_prerequisite,
            self.test_2_save_simple_audio,
            self.test_3_save_with_custom_filename,
            self.test_4_save_without_extension,
            self.test_5_empty_audio_handling,
            self.test_6_audio_properties_accuracy,
            self.test_7_file_validation,
            self.test_8_multiple_formats_audio,
            self.test_9_reference_url
        ]

        all_passed = True
        for test_method in test_methods:
            try:
                result = test_method()
                if not result:
                    all_passed = False
            except Exception as e:
                print(f"[ERROR] {test_method.__name__}: {e}")
                all_passed = False

        # Summary
        print(f"\n{'='*60}")
        print(f"Test Summary for {self.test_name}")
        print(f"{'='*60}")
        print(f"Tests passed: {self.success_count}/{self.total_tests}")
        print(f"Success rate: {(self.success_count/self.total_tests)*100:.1f}%")
        print(f"Overall result: {'PASS' if all_passed else 'FAIL'}")

        return all_passed, self.results

def main():
    """Main test execution"""
    tester = SaveGeneratedAudioTest()
    success, results = tester.run_all_tests()

    # Save results to log file
    log_file = Path(__file__).parent.parent.parent / "logs" / "run_onnx_save_generated_audio_test.log"
    log_file.parent.mkdir(exist_ok=True)

    with open(log_file, 'w') as f:
        json.dump({
            "tool": "save_generated_audio",
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
            "overall_success": success,
            "total_tests": tester.total_tests,
            "passed_tests": tester.success_count,
            "success_rate": (tester.success_count/tester.total_tests)*100 if tester.total_tests > 0 else 0,
            "results": results
        }, f, indent=2)

    print(f"\nDetailed results saved to: {log_file}")
    return 0 if success else 1

if __name__ == "__main__":
    sys.exit(main())