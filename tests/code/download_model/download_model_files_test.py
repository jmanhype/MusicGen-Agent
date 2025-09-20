#!/usr/bin/env python3
"""
Comprehensive test suite for download_model_files tool.
Tests both mock and real download scenarios based on tutorial examples.
"""

import sys
import os
import unittest
import tempfile
import shutil
import json
from pathlib import Path
from unittest.mock import patch, MagicMock

# Add project root to path for imports
PROJECT_ROOT = Path(__file__).parent.parent.parent.parent.resolve()
sys.path.insert(0, str(PROJECT_ROOT))

# Import the tool module
from src.tools.download_model import download_model_files as download_model_files_tool, REQUIRED_FILES, CRITICAL_FILES

# Get the actual function from the FunctionTool
download_model_files = download_model_files_tool.fn

class TestDownloadModelFiles(unittest.TestCase):
    """Test suite for download_model_files tool function"""

    def setUp(self):
        """Set up test environment before each test"""
        # Create temporary directory for test assets
        self.test_temp_dir = tempfile.mkdtemp(prefix="test_download_model_")
        self.original_assets_dir = None

        # Patch ASSETS_DIR to use our temp directory
        import src.tools.download_model as dm_module
        self.original_assets_dir = dm_module.ASSETS_DIR
        dm_module.ASSETS_DIR = Path(self.test_temp_dir)

        # Store original HF_HUB_AVAILABLE state
        self.original_hf_hub_available = dm_module.HF_HUB_AVAILABLE

    def tearDown(self):
        """Clean up after each test"""
        # Restore original ASSETS_DIR
        if self.original_assets_dir:
            import src.tools.download_model as dm_module
            dm_module.ASSETS_DIR = self.original_assets_dir
            dm_module.HF_HUB_AVAILABLE = self.original_hf_hub_available

        # Clean up temp directory
        if os.path.exists(self.test_temp_dir):
            shutil.rmtree(self.test_temp_dir)

    def test_mock_download_basic(self):
        """Test basic mock download functionality"""
        print("\n🧪 Testing basic mock download...")

        result = download_model_files(use_mock=True)

        # Verify return structure
        self.assertIsInstance(result, dict)
        self.assertIn("message", result)
        self.assertIn("download_mode", result)
        self.assertIn("successful_downloads", result)
        self.assertIn("failed_downloads", result)
        self.assertIn("critical_files_present", result)
        self.assertIn("results", result)
        self.assertIn("artifacts", result)

        # Verify download mode
        self.assertEqual(result["download_mode"], "mock")

        # Verify all files were processed
        self.assertEqual(len(result["results"]), len(REQUIRED_FILES))

        # Verify successful downloads
        self.assertEqual(result["successful_downloads"], len(REQUIRED_FILES))
        self.assertEqual(result["failed_downloads"], 0)

        # Verify critical files are present
        self.assertTrue(result["critical_files_present"])

        print(f"✅ Successfully downloaded {result['successful_downloads']}/{len(REQUIRED_FILES)} files")
        print(f"✅ Critical files present: {result['critical_files_present']}")

    def test_mock_download_file_creation(self):
        """Test that mock files are actually created with proper content"""
        print("\n🧪 Testing mock file creation...")

        result = download_model_files(use_mock=True)

        # Check that all required files were created
        for file_result in result["results"]:
            if file_result["status"] in ["success", "mock_success"]:
                file_path = file_result["path"]
                self.assertTrue(os.path.exists(file_path), f"File {file_path} should exist")

                # Check file sizes
                size_mb = file_result["size_mb"]
                if file_result["filename"].endswith(".onnx"):
                    # ONNX files should be around 50MB (mock size)
                    self.assertGreater(size_mb, 40, f"ONNX file {file_result['filename']} too small")
                elif file_result["filename"].endswith(".json"):
                    # JSON files should have some content
                    self.assertGreater(size_mb, 0, f"JSON file {file_result['filename']} empty")

                    # Verify JSON content
                    with open(file_path, 'r') as f:
                        json_content = json.load(f)
                        self.assertIn("model_type", json_content)
                        self.assertEqual(json_content["model_type"], "TinyMusician")
                        self.assertTrue(json_content.get("mock_file", False))

        print("✅ All mock files created with proper content")

    def test_download_without_hf_hub(self):
        """Test download behavior when huggingface_hub is not available"""
        print("\n🧪 Testing download without HuggingFace Hub...")

        # Mock HF_HUB_AVAILABLE as False
        import src.tools.download_model as dm_module
        dm_module.HF_HUB_AVAILABLE = False

        result = download_model_files(use_mock=False)

        # Should automatically use mock when HF hub not available
        self.assertEqual(result["download_mode"], "mock")
        self.assertFalse(result["hf_hub_available"])
        self.assertEqual(result["successful_downloads"], len(REQUIRED_FILES))

        print("✅ Correctly fallback to mock when HF Hub unavailable")

    def test_force_install_hf_parameter(self):
        """Test force_install_hf parameter behavior"""
        print("\n🧪 Testing force_install_hf parameter...")

        # Mock HF_HUB_AVAILABLE as False and test installation attempt
        import src.tools.download_model as dm_module
        dm_module.HF_HUB_AVAILABLE = False

        with patch('src.tools.download_model._install_huggingface_hub') as mock_install:
            mock_install.return_value = False  # Simulate failed installation

            result = download_model_files(use_mock=False, force_install_hf=True)

            # Should have attempted installation
            mock_install.assert_called_once()

            # Should fallback to mock after failed installation
            self.assertEqual(result["download_mode"], "mock")

        print("✅ Force install HF parameter works correctly")

    def test_critical_files_validation(self):
        """Test critical files validation logic"""
        print("\n🧪 Testing critical files validation...")

        result = download_model_files(use_mock=True)

        # Check that all critical files are marked as present
        critical_files_in_results = []
        for file_result in result["results"]:
            if (file_result["filename"] in CRITICAL_FILES and
                file_result["status"] in ["success", "mock_success"]):
                critical_files_in_results.append(file_result["filename"])

        self.assertEqual(len(critical_files_in_results), len(CRITICAL_FILES))
        self.assertTrue(result["critical_files_present"])

        print(f"✅ All {len(CRITICAL_FILES)} critical files validated")

    def test_artifacts_structure(self):
        """Test the artifacts section structure"""
        print("\n🧪 Testing artifacts structure...")

        result = download_model_files(use_mock=True)

        self.assertIn("artifacts", result)
        artifacts = result["artifacts"]
        self.assertIsInstance(artifacts, list)
        self.assertGreater(len(artifacts), 0)

        # Check first artifact structure
        artifact = artifacts[0]
        self.assertIn("description", artifact)
        self.assertIn("path", artifact)
        self.assertIn("files", artifact)

        # Verify path is absolute
        path = artifact["path"]
        self.assertTrue(os.path.isabs(path))

        # Verify files list matches successful downloads
        files_in_artifact = artifact["files"]
        successful_files = [r["filename"] for r in result["results"]
                           if r["status"] in ["success", "mock_success"]]
        self.assertEqual(set(files_in_artifact), set(successful_files))

        print("✅ Artifacts structure is correct")

    def test_total_size_calculation(self):
        """Test total size calculation accuracy"""
        print("\n🧪 Testing total size calculation...")

        result = download_model_files(use_mock=True)

        # Calculate expected total size
        expected_total = sum(
            r["size_mb"] for r in result["results"]
            if r["status"] in ["success", "mock_success"]
        )

        # Verify reported total matches calculation
        reported_total = result["total_size_mb"]
        self.assertAlmostEqual(reported_total, expected_total, places=1)

        # For mock files, should be around 200MB (4 ONNX * 50MB each)
        self.assertGreater(reported_total, 150)
        self.assertLess(reported_total, 250)

        print(f"✅ Total size calculation accurate: {reported_total} MB")

    def test_reference_url_format(self):
        """Test reference URL format and content"""
        print("\n🧪 Testing reference URL format...")

        result = download_model_files(use_mock=True)

        self.assertIn("reference", result)
        reference = result["reference"]
        self.assertIn("https://huggingface.co/", reference)
        self.assertIn("itsmax/TinyMusician", reference)

        print(f"✅ Reference URL correct: {reference}")

def run_tests():
    """Run all tests for download_model_files"""
    print("=" * 60)
    print("🧪 TESTING DOWNLOAD_MODEL_FILES TOOL")
    print("=" * 60)

    # Create test suite
    suite = unittest.TestLoader().loadTestsFromTestCase(TestDownloadModelFiles)

    # Run tests with detailed output
    runner = unittest.TextTestRunner(verbosity=2, stream=sys.stdout)
    result = runner.run(suite)

    # Print summary
    print("\n" + "=" * 60)
    print("📊 TEST SUMMARY")
    print("=" * 60)
    print(f"Tests run: {result.testsRun}")
    print(f"Failures: {len(result.failures)}")
    print(f"Errors: {len(result.errors)}")

    if result.failures:
        print("\n❌ FAILURES:")
        for test, traceback in result.failures:
            print(f"  - {test}: {traceback}")

    if result.errors:
        print("\n💥 ERRORS:")
        for test, traceback in result.errors:
            print(f"  - {test}: {traceback}")

    success = len(result.failures) == 0 and len(result.errors) == 0
    print(f"\n🎯 Overall Result: {'✅ PASS' if success else '❌ FAIL'}")

    return success

if __name__ == "__main__":
    success = run_tests()
    sys.exit(0 if success else 1)