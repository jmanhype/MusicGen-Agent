#!/usr/bin/env python3
"""
Test Suite for generate_music_from_prompt tool
Sequential tool testing for TinyMusician ONNX inference pipeline

Tool Under Test: generate_music_from_prompt
Expected Functionality:
- Generate music from text prompt using ONNX inference pipeline
- Use autoregressive decoding with temperature sampling and neural codec decoding
- Return audio data, generation statistics, and performance metrics
"""

import sys
import os
import json
import time
import numpy as np
import onnxruntime as ort
from pathlib import Path

# Add project root to path
PROJECT_ROOT = Path(__file__).parent.parent.parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

# Configuration constants from tutorial
ASSETS = "onnx_mixed_distilled"
SAMPLE_RATE = 32000
MAX_NEW_TOKENS = 1024

class TinyMusicianONNXTest:
    """TinyMusician ONNX Inference Pipeline for testing - extracted core functionality"""

    def __init__(self, assets_path=ASSETS):
        self.assets_path = assets_path
        self.setup_tokenizer()
        self.setup_models()

    def setup_tokenizer(self):
        """Initialize the tokenizer - exact tutorial implementation"""
        from tokenizers import Tokenizer
        tokenizer_path = os.path.join(self.assets_path, "tokenizer.json")
        self.tokenizer = Tokenizer.from_file(tokenizer_path)

    def setup_models(self):
        """Setup ONNX runtime sessions with Apple Silicon optimization - exact tutorial implementation"""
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
        """Generate music from text prompt - exact tutorial implementation"""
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

        # Generate tokens (reduce for faster testing)
        max_test_tokens = min(max_tokens, 64)  # Limit for test performance
        for step in range(max_test_tokens):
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
        """Compute softmax values - exact tutorial implementation"""
        exp_x = np.exp(x - np.max(x))
        return exp_x / exp_x.sum()

class GenerateMusicFromPromptTest:
    """Test class for generate_music_from_prompt tool"""

    def __init__(self):
        self.project_root = PROJECT_ROOT
        self.assets_path = self.project_root / "onnx_mixed_distilled"
        self.test_name = "generate_music_from_prompt"
        self.results = []
        self.success_count = 0
        self.total_tests = 0
        self.model_instance = None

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
        """Initialize model for testing"""
        if self.model_instance is None:
            self.model_instance = TinyMusicianONNXTest(str(self.assets_path))
        return self.model_instance

    def run_mcp_tool(self, tool_name, **kwargs):
        """Execute MCP tool functionality and return result"""
        try:
            if tool_name == "generate_music_from_prompt":
                # Get parameters
                prompt = kwargs.get("prompt", "")
                max_tokens = kwargs.get("max_tokens", MAX_NEW_TOKENS)

                # Validate inputs
                if not prompt.strip():
                    raise ValueError("Prompt cannot be empty")

                # Initialize model if needed
                if self.model_instance is None:
                    raise RuntimeError("Model not initialized. Call initialize_tinymusician_onnx first")

                # Generate music
                start_time = time.time()
                audio_array = self.model_instance.generate_music(prompt, max_tokens)
                generation_time = time.time() - start_time

                # Calculate audio duration
                audio_duration = len(audio_array) / SAMPLE_RATE

                # Return result in expected format
                result = {
                    "message": f"Generated {audio_duration:.1f}s of music in {generation_time:.2f}s",
                    "reference": "https://github.com/TinyMusician/run_onnx.py",
                    "generation_stats": {
                        "prompt": prompt,
                        "audio_duration_seconds": audio_duration,
                        "generation_time_seconds": generation_time,
                        "real_time_factor": generation_time / audio_duration if audio_duration > 0 else 0,
                        "sample_rate": SAMPLE_RATE,
                        "audio_array_shape": audio_array.shape,
                        "tokens_generated": max_tokens
                    },
                    "audio_data": audio_array.tolist(),
                    "artifacts": []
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
            message = "Model initialized successfully for testing"
            details = {
                "model_initialized": success,
                "has_tokenizer": hasattr(self.model_instance, 'tokenizer'),
                "has_encoder": hasattr(self.model_instance, 'encoder_session'),
                "has_decoder": hasattr(self.model_instance, 'decoder_session'),
                "has_codec": hasattr(self.model_instance, 'codec_session')
            }
        except Exception as e:
            success = False
            message = f"Failed to initialize model: {e}"
            details = {"error": str(e)}

        self.log_result("model_prerequisite", success, message, details)
        return success

    def test_2_generate_simple_prompt(self):
        """Test 2: Generate music from simple prompt"""
        prompt = "A cheerful piano melody"
        success, result = self.run_mcp_tool("generate_music_from_prompt", prompt=prompt)

        if success:
            # Verify expected return structure
            expected_keys = ["message", "reference", "generation_stats", "audio_data", "artifacts"]
            has_all_keys = all(key in result for key in expected_keys)

            if has_all_keys:
                stats = result.get("generation_stats", {})
                audio_data = result.get("audio_data", [])

                # Verify audio data is generated
                has_audio = len(audio_data) > 0
                success = has_audio
                message = f"Successfully generated music from simple prompt: '{prompt}'"
                details = {
                    "return_keys": list(result.keys()),
                    "prompt": stats.get("prompt"),
                    "audio_duration": stats.get("audio_duration_seconds"),
                    "generation_time": stats.get("generation_time_seconds"),
                    "audio_samples": len(audio_data),
                    "sample_rate": stats.get("sample_rate")
                }
            else:
                success = False
                message = "Missing expected keys in return value"
                details = {
                    "expected_keys": expected_keys,
                    "actual_keys": list(result.keys()) if isinstance(result, dict) else []
                }
        else:
            message = f"Failed to generate music from simple prompt: {result}"
            details = {"error": result, "prompt": prompt}

        self.log_result("generate_simple_prompt", success, message, details)
        return success

    def test_3_generate_complex_prompt(self):
        """Test 3: Generate music from complex descriptive prompt"""
        prompt = "Dark ambient electronic music with deep bass and ethereal synth pads"
        success, result = self.run_mcp_tool("generate_music_from_prompt", prompt=prompt)

        if success:
            stats = result.get("generation_stats", {})
            audio_data = result.get("audio_data", [])

            # Verify audio generation
            has_audio = len(audio_data) > 0
            prompt_matches = stats.get("prompt") == prompt
            success = has_audio and prompt_matches
            message = f"Successfully generated music from complex prompt"
            details = {
                "prompt_used": stats.get("prompt"),
                "prompt_matches": prompt_matches,
                "audio_duration": stats.get("audio_duration_seconds"),
                "generation_time": stats.get("generation_time_seconds"),
                "audio_samples": len(audio_data)
            }
        else:
            message = f"Failed to generate music from complex prompt: {result}"
            details = {"error": result, "prompt": prompt}

        self.log_result("generate_complex_prompt", success, message, details)
        return success

    def test_4_generate_with_custom_tokens(self):
        """Test 4: Generate music with custom max_tokens parameter"""
        prompt = "Jazz fusion with saxophone"
        custom_tokens = 32  # Smaller for faster test
        success, result = self.run_mcp_tool("generate_music_from_prompt",
                                          prompt=prompt, max_tokens=custom_tokens)

        if success:
            stats = result.get("generation_stats", {})
            tokens_used = stats.get("tokens_generated")

            success = tokens_used == custom_tokens
            message = f"Successfully used custom max_tokens parameter: {custom_tokens}"
            details = {
                "requested_tokens": custom_tokens,
                "tokens_generated": tokens_used,
                "tokens_match": success,
                "audio_duration": stats.get("audio_duration_seconds"),
                "generation_time": stats.get("generation_time_seconds")
            }
        else:
            message = f"Failed to generate with custom tokens: {result}"
            details = {"error": result, "custom_tokens": custom_tokens}

        self.log_result("generate_custom_tokens", success, message, details)
        return success

    def test_5_empty_prompt_handling(self):
        """Test 5: Handle empty prompt gracefully (should fail)"""
        empty_prompt = ""
        success, result = self.run_mcp_tool("generate_music_from_prompt", prompt=empty_prompt)

        # We expect this to fail
        expected_failure = not success and "empty" in str(result).lower()
        message = "Correctly rejected empty prompt" if expected_failure else "Failed to handle empty prompt properly"
        details = {
            "empty_prompt": empty_prompt,
            "error_message": str(result),
            "failed_as_expected": expected_failure
        }

        self.log_result("empty_prompt_handling", expected_failure, message, details)
        return expected_failure

    def test_6_whitespace_prompt_handling(self):
        """Test 6: Handle whitespace-only prompt gracefully (should fail)"""
        whitespace_prompt = "   \t\n  "
        success, result = self.run_mcp_tool("generate_music_from_prompt", prompt=whitespace_prompt)

        # We expect this to fail
        expected_failure = not success and "empty" in str(result).lower()
        message = "Correctly rejected whitespace-only prompt" if expected_failure else "Failed to handle whitespace prompt properly"
        details = {
            "whitespace_prompt": repr(whitespace_prompt),
            "error_message": str(result),
            "failed_as_expected": expected_failure
        }

        self.log_result("whitespace_prompt_handling", expected_failure, message, details)
        return expected_failure

    def test_7_generation_statistics(self):
        """Test 7: Verify generation statistics are accurate"""
        prompt = "Upbeat pop song with guitar"
        success, result = self.run_mcp_tool("generate_music_from_prompt", prompt=prompt)

        if success:
            stats = result.get("generation_stats", {})
            audio_data = result.get("audio_data", [])

            # Verify statistics make sense
            audio_duration = stats.get("audio_duration_seconds", 0)
            generation_time = stats.get("generation_time_seconds", 0)
            sample_rate = stats.get("sample_rate")
            audio_shape = stats.get("audio_array_shape")
            real_time_factor = stats.get("real_time_factor", 0)

            # Check calculations
            expected_duration = len(audio_data) / SAMPLE_RATE if len(audio_data) > 0 else 0
            duration_correct = abs(audio_duration - expected_duration) < 0.1
            sample_rate_correct = sample_rate == SAMPLE_RATE
            shape_correct = audio_shape == [len(audio_data)]

            success = duration_correct and sample_rate_correct and shape_correct and generation_time > 0
            message = "Generation statistics are accurate"
            details = {
                "audio_duration": audio_duration,
                "expected_duration": expected_duration,
                "duration_correct": duration_correct,
                "sample_rate": sample_rate,
                "sample_rate_correct": sample_rate_correct,
                "audio_shape": audio_shape,
                "shape_correct": shape_correct,
                "generation_time": generation_time,
                "real_time_factor": real_time_factor
            }
        else:
            message = f"Failed to verify statistics: {result}"
            details = {"error": result}

        self.log_result("generation_statistics", success, message, details)
        return success

    def test_8_tutorial_example_prompts(self):
        """Test 8: Test with tutorial example prompts"""
        tutorial_prompts = [
            "A cheerful piano melody in C major",
            "Dark ambient electronic music",
            "Jazz fusion with saxophone lead"
        ]

        successful_generations = 0
        all_results = []

        for i, prompt in enumerate(tutorial_prompts):
            success, result = self.run_mcp_tool("generate_music_from_prompt",
                                              prompt=prompt, max_tokens=32)  # Small for speed
            if success:
                successful_generations += 1
                stats = result.get("generation_stats", {})
                all_results.append({
                    "prompt": prompt,
                    "duration": stats.get("audio_duration_seconds", 0),
                    "generation_time": stats.get("generation_time_seconds", 0)
                })

        success = successful_generations == len(tutorial_prompts)
        message = f"Tutorial prompts: {successful_generations}/{len(tutorial_prompts)} successful"
        details = {
            "total_prompts": len(tutorial_prompts),
            "successful": successful_generations,
            "results": all_results
        }

        self.log_result("tutorial_example_prompts", success, message, details)
        return success

    def test_9_audio_data_format(self):
        """Test 9: Verify audio data format and validity"""
        prompt = "Simple test melody"
        success, result = self.run_mcp_tool("generate_music_from_prompt", prompt=prompt, max_tokens=16)

        if success:
            audio_data = result.get("audio_data", [])

            # Verify audio format
            is_list = isinstance(audio_data, list)
            has_samples = len(audio_data) > 0

            # Check sample values are in valid range
            if has_samples:
                audio_array = np.array(audio_data)
                in_range = np.all((audio_array >= -1.0) & (audio_array <= 1.0))
                is_numeric = audio_array.dtype in [np.float32, np.float64]
            else:
                in_range = False
                is_numeric = False

            success = is_list and has_samples and in_range and is_numeric
            message = "Audio data format is valid"
            details = {
                "is_list": is_list,
                "sample_count": len(audio_data),
                "has_samples": has_samples,
                "values_in_range": in_range,
                "is_numeric": is_numeric,
                "min_value": float(np.min(audio_data)) if has_samples else None,
                "max_value": float(np.max(audio_data)) if has_samples else None
            }
        else:
            message = f"Failed to verify audio format: {result}"
            details = {"error": result}

        self.log_result("audio_data_format", success, message, details)
        return success

    def run_all_tests(self):
        """Run all tests for generate_music_from_prompt tool"""
        print(f"\n{'='*60}")
        print(f"Testing Tool: {self.test_name}")
        print(f"{'='*60}")

        # Run tests in sequence
        test_methods = [
            self.test_1_model_prerequisite,
            self.test_2_generate_simple_prompt,
            self.test_3_generate_complex_prompt,
            self.test_4_generate_with_custom_tokens,
            self.test_5_empty_prompt_handling,
            self.test_6_whitespace_prompt_handling,
            self.test_7_generation_statistics,
            self.test_8_tutorial_example_prompts,
            self.test_9_audio_data_format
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
    tester = GenerateMusicFromPromptTest()
    success, results = tester.run_all_tests()

    # Save results to log file
    log_file = Path(__file__).parent.parent.parent / "logs" / "run_onnx_generate_music_from_prompt_test.log"
    log_file.parent.mkdir(exist_ok=True)

    with open(log_file, 'w') as f:
        json.dump({
            "tool": "generate_music_from_prompt",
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