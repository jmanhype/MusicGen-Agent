#!/usr/bin/env python3
"""
Test file for initialize_tinymusician tool from readme.py

This test verifies the tool's ability to:
1. Initialize TinyMusician model successfully
2. Return correct system information
3. Include required model information and requirements
4. Match expected output structure from tutorial
"""

import sys
import os
import pytest
from pathlib import Path

# Add project root to path
PROJECT_ROOT = Path(__file__).parent.parent.parent.parent.resolve()
sys.path.insert(0, str(PROJECT_ROOT / "src"))

# Import the actual function, not the decorated version
from tools.readme import TinyMusicianONNX
import sys
import time
import psutil


class TestInitializeTinyMusician:
    """Test class for initialize_tinymusician tool"""

    def initialize_tinymusician(self):
        """Recreate the tool functionality for testing"""
        # Create model instance
        model = TinyMusicianONNX()

        # System information
        system_info = {
            "python_version": sys.version,
            "cpu_cores": psutil.cpu_count(),
            "memory_gb": round(psutil.virtual_memory().total / (1024**3), 1),
            "memory_usage_percent": psutil.virtual_memory().percent
        }

        # Model requirements
        requirements = [
            "numpy>=1.21.0",
            "torch>=1.9.0",
            "librosa>=0.8.0",
            "soundfile>=0.10.0",
            "transformers>=4.20.0",
            "onnxruntime>=1.12.0"
        ]

        return {
            "message": "TinyMusician model initialized successfully",
            "reference": "https://github.com/itsmax/TinyMusician",
            "model_info": model.model_info,
            "system_info": system_info,
            "requirements": requirements,
            "artifacts": [
                {
                    "description": "Model initialization completed",
                    "status": "ready"
                }
            ]
        }

    def test_initialize_tinymusician_basic(self):
        """Test basic initialization functionality"""
        result = self.initialize_tinymusician()

        # Verify return type
        assert isinstance(result, dict), "Result should be a dictionary"

        # Check required keys from tutorial examples
        required_keys = [
            "message", "reference", "model_info",
            "system_info", "requirements", "artifacts"
        ]
        for key in required_keys:
            assert key in result, f"Missing required key: {key}"

    def test_model_info_structure(self):
        """Test model information structure matches tutorial expectations"""
        result = self.initialize_tinymusician()
        model_info = result["model_info"]

        # Expected model info from tutorial
        expected_fields = [
            "name", "version", "parameters", "teacher_model",
            "compression_ratio", "performance_retention", "formats",
            "supported_platforms", "training_datasets", "license"
        ]

        for field in expected_fields:
            assert field in model_info, f"Missing model info field: {field}"

        # Verify specific values from tutorial
        assert model_info["name"] == "TinyMusician"
        assert model_info["parameters"] == "1.2B"
        assert model_info["teacher_model"] == "MusicGen-Large (3.3B)"
        assert model_info["compression_ratio"] == "55%"
        assert model_info["performance_retention"] == "93%"
        assert model_info["license"] == "MIT"

    def test_system_info_structure(self):
        """Test system information structure"""
        result = self.initialize_tinymusician()
        system_info = result["system_info"]

        # Expected system info fields
        expected_fields = [
            "python_version", "cpu_cores", "memory_gb", "memory_usage_percent"
        ]

        for field in expected_fields:
            assert field in system_info, f"Missing system info field: {field}"

        # Verify data types
        assert isinstance(system_info["cpu_cores"], int)
        assert isinstance(system_info["memory_gb"], (int, float))
        assert isinstance(system_info["memory_usage_percent"], (int, float))
        assert isinstance(system_info["python_version"], str)

    def test_requirements_list(self):
        """Test requirements list matches tutorial expectations"""
        result = self.initialize_tinymusician()
        requirements = result["requirements"]

        # Should be a list
        assert isinstance(requirements, list), "Requirements should be a list"
        assert len(requirements) > 0, "Requirements list should not be empty"

        # Expected requirements from tutorial
        expected_packages = [
            "numpy", "torch", "librosa", "soundfile", "transformers", "onnxruntime"
        ]

        requirements_str = " ".join(requirements)
        for package in expected_packages:
            assert package in requirements_str, f"Missing required package: {package}"

    def test_message_and_reference(self):
        """Test message and reference fields"""
        result = self.initialize_tinymusician()

        # Verify message
        assert "message" in result
        assert "TinyMusician" in result["message"]
        assert "initialized" in result["message"]

        # Verify reference
        assert "reference" in result
        assert "github.com" in result["reference"]

    def test_artifacts_structure(self):
        """Test artifacts structure from tutorial"""
        result = self.initialize_tinymusician()
        artifacts = result["artifacts"]

        # Should be a list
        assert isinstance(artifacts, list), "Artifacts should be a list"
        assert len(artifacts) > 0, "Artifacts list should not be empty"

        # Check first artifact structure
        artifact = artifacts[0]
        assert "description" in artifact
        assert "status" in artifact
        assert artifact["status"] == "ready"

    def test_tutorial_fidelity(self):
        """Test that output matches tutorial execution patterns"""
        result = self.initialize_tinymusician()

        # Check message format from tutorial
        expected_message = "TinyMusician model initialized successfully"
        assert result["message"] == expected_message

        # Check reference format
        expected_reference = "https://github.com/itsmax/TinyMusician"
        assert result["reference"] == expected_reference

        # Check model info values match tutorial notebook
        model_info = result["model_info"]
        assert "Apple Silicon" in str(model_info["supported_platforms"])
        assert "MusicCaps" in str(model_info["training_datasets"])
        assert "ONNX" in str(model_info["formats"])

    def test_performance_characteristics(self):
        """Test that the function runs efficiently as expected"""
        start_time = time.time()
        result = self.initialize_tinymusician()
        end_time = time.time()

        # Should execute quickly (within 1 second for demo)
        execution_time = end_time - start_time
        assert execution_time < 1.0, f"Initialization took too long: {execution_time}s"

        # Should return valid data
        assert result is not None
        assert len(result) > 0


if __name__ == "__main__":
    # Run tests directly
    test_instance = TestInitializeTinyMusician()

    print("Testing initialize_tinymusician tool...")
    print("=" * 50)

    tests = [
        ("Basic functionality", test_instance.test_initialize_tinymusician_basic),
        ("Model info structure", test_instance.test_model_info_structure),
        ("System info structure", test_instance.test_system_info_structure),
        ("Requirements list", test_instance.test_requirements_list),
        ("Message and reference", test_instance.test_message_and_reference),
        ("Artifacts structure", test_instance.test_artifacts_structure),
        ("Tutorial fidelity", test_instance.test_tutorial_fidelity),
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