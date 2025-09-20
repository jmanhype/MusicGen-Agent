#!/usr/bin/env python3
"""
Comprehensive test suite for verify_model_files tool.
Tests file verification, integrity checks, and status reporting based on tutorial examples.
"""

import sys
import os
import unittest
import tempfile
import shutil
import json
from pathlib import Path

# Add project root to path for imports
PROJECT_ROOT = Path(__file__).parent.parent.parent.parent.resolve()
sys.path.insert(0, str(PROJECT_ROOT))

# Import the tool module
from src.tools.download_model import verify_model_files as verify_model_files_tool, REQUIRED_FILES, CRITICAL_FILES
from src.tools.download_model import _mock_download_file

# Get the actual function from the FunctionTool
verify_model_files = verify_model_files_tool.fn

class TestVerifyModelFiles(unittest.TestCase):
    """Test suite for verify_model_files tool function"""

    def setUp(self):
        """Set up test environment before each test"""
        # Create temporary directory for test assets
        self.test_temp_dir = tempfile.mkdtemp(prefix="test_verify_model_")

        # Patch ASSETS_DIR to use our temp directory
        import src.tools.download_model as dm_module
        self.original_assets_dir = dm_module.ASSETS_DIR
        dm_module.ASSETS_DIR = Path(self.test_temp_dir)

    def tearDown(self):
        """Clean up after each test"""
        # Restore original ASSETS_DIR
        import src.tools.download_model as dm_module
        dm_module.ASSETS_DIR = self.original_assets_dir

        # Clean up temp directory
        if os.path.exists(self.test_temp_dir):
            shutil.rmtree(self.test_temp_dir)

    def test_verify_empty_directory(self):
        """Test verification with no files present"""
        print("\n🧪 Testing verification with empty directory...")

        result = verify_model_files()

        # Verify return structure
        self.assertIsInstance(result, dict)
        self.assertIn("message", result)
        self.assertIn("existing_files_count", result)
        self.assertIn("missing_files_count", result)
        self.assertIn("all_critical_present", result)
        self.assertIn("ready_for_use", result)
        self.assertIn("artifacts", result)
        self.assertIn("critical_files", result)
        self.assertIn("file_descriptions", result)

        # Verify counts with empty directory
        self.assertEqual(result["existing_files_count"], 0)
        self.assertEqual(result["missing_files_count"], len(REQUIRED_FILES))
        self.assertFalse(result["all_critical_present"])
        self.assertFalse(result["ready_for_use"])

        print(f"✅ Empty directory correctly shows {result['missing_files_count']} missing files")

    def test_verify_with_all_files_present(self):
        """Test verification when all required files are present"""
        print("\n🧪 Testing verification with all files present...")

        # Create all required mock files
        for filename in REQUIRED_FILES:
            _mock_download_file(filename, self.test_temp_dir)

        result = verify_model_files()

        # Verify all files are detected
        self.assertEqual(result["existing_files_count"], len(REQUIRED_FILES))
        self.assertEqual(result["missing_files_count"], 0)
        self.assertTrue(result["all_critical_present"])
        self.assertTrue(result["ready_for_use"])

        # Verify total size is reasonable
        total_size = result["total_size_mb"]
        self.assertGreater(total_size, 150)  # Should be around 200MB for mock files

        print(f"✅ All {result['existing_files_count']} files detected")
        print(f"✅ Total size: {total_size} MB")

    def test_verify_partial_files(self):
        """Test verification with only some files present"""
        print("\n🧪 Testing verification with partial files...")

        # Create only critical files
        for filename in CRITICAL_FILES:
            _mock_download_file(filename, self.test_temp_dir)

        result = verify_model_files()

        # Should detect critical files present
        self.assertEqual(result["existing_files_count"], len(CRITICAL_FILES))
        self.assertEqual(result["missing_files_count"], len(REQUIRED_FILES) - len(CRITICAL_FILES))
        self.assertTrue(result["all_critical_present"])
        self.assertTrue(result["ready_for_use"])  # Should be ready with just critical files

        print(f"✅ Critical files detected: {result['existing_files_count']}")
        print(f"✅ Ready for use: {result['ready_for_use']}")

    def test_critical_files_status(self):
        """Test critical files status tracking"""
        print("\n🧪 Testing critical files status...")

        # Create only half of the critical files
        half_critical = CRITICAL_FILES[:2]
        for filename in half_critical:
            _mock_download_file(filename, self.test_temp_dir)

        result = verify_model_files()

        # Check critical files status
        critical_files_status = result["critical_files"]
        self.assertIsInstance(critical_files_status, list)
        self.assertEqual(len(critical_files_status), len(CRITICAL_FILES))

        # Verify status for each critical file
        for cf_status in critical_files_status:
            self.assertIn("filename", cf_status)
            self.assertIn("present", cf_status)
            filename = cf_status["filename"]
            expected_present = filename in half_critical
            self.assertEqual(cf_status["present"], expected_present)

        self.assertFalse(result["all_critical_present"])

        print(f"✅ Critical files status correctly tracked")

    def test_file_size_and_type_detection(self):
        """Test file size calculation and type detection"""
        print("\n🧪 Testing file size and type detection...")

        # Create mix of ONNX and JSON files
        test_files = ["text_encoder.onnx", "tokenizer.json", "config.json"]
        for filename in test_files:
            _mock_download_file(filename, self.test_temp_dir)

        result = verify_model_files()

        # Check artifacts contain file details
        artifacts = result["artifacts"]
        self.assertIsInstance(artifacts, list)
        self.assertGreater(len(artifacts), 0)

        existing_files = artifacts[0]["existing_files"]
        self.assertEqual(len(existing_files), len(test_files))

        # Verify each file has proper attributes
        for file_info in existing_files:
            self.assertIn("filename", file_info)
            self.assertIn("size_mb", file_info)
            self.assertIn("type", file_info)
            self.assertIn("path", file_info)

            # Check type detection
            if file_info["filename"].endswith(".onnx"):
                self.assertEqual(file_info["type"], "ONNX Model")
                # ONNX files should be larger
                self.assertGreater(file_info["size_mb"], 40)
            else:
                self.assertEqual(file_info["type"], "Config/Data")

        print(f"✅ File sizes and types correctly detected")

    def test_file_descriptions(self):
        """Test file descriptions mapping"""
        print("\n🧪 Testing file descriptions...")

        result = verify_model_files()

        file_descriptions = result["file_descriptions"]
        self.assertIsInstance(file_descriptions, dict)

        # Check that key files have descriptions
        key_files = [
            "text_encoder.onnx",
            "decoder_model_distilled.onnx",
            "encodec_decode.onnx",
            "tokenizer.json"
        ]

        for filename in key_files:
            self.assertIn(filename, file_descriptions)
            description = file_descriptions[filename]
            self.assertIsInstance(description, str)
            self.assertGreater(len(description), 10)  # Should be descriptive

        print(f"✅ File descriptions provided for {len(file_descriptions)} files")

    def test_assets_directory_reporting(self):
        """Test assets directory path reporting"""
        print("\n🧪 Testing assets directory reporting...")

        result = verify_model_files()

        self.assertIn("assets_directory", result)
        assets_dir = result["assets_directory"]

        # Should be absolute path
        self.assertTrue(os.path.isabs(assets_dir))

        # Should point to our temp directory
        self.assertEqual(Path(assets_dir).resolve(), Path(self.test_temp_dir).resolve())

        print(f"✅ Assets directory correctly reported: {assets_dir}")

    def test_reference_url_format(self):
        """Test reference URL format"""
        print("\n🧪 Testing reference URL format...")

        result = verify_model_files()

        self.assertIn("reference", result)
        reference = result["reference"]
        self.assertIn("https://huggingface.co/", reference)
        self.assertIn("itsmax/TinyMusician", reference)

        print(f"✅ Reference URL correct: {reference}")

    def test_message_format(self):
        """Test message format with different scenarios"""
        print("\n🧪 Testing message format...")

        # Test with no files
        result_empty = verify_model_files()
        message_empty = result_empty["message"]
        self.assertIn("0/10", message_empty)  # Should show 0 out of total

        # Test with some files
        _mock_download_file("text_encoder.onnx", self.test_temp_dir)
        _mock_download_file("tokenizer.json", self.test_temp_dir)

        result_partial = verify_model_files()
        message_partial = result_partial["message"]
        self.assertIn("2/10", message_partial)  # Should show 2 out of total

        print(f"✅ Messages correctly formatted")
        print(f"  - Empty: {message_empty}")
        print(f"  - Partial: {message_partial}")

def run_tests():
    """Run all tests for verify_model_files"""
    print("=" * 60)
    print("🧪 TESTING VERIFY_MODEL_FILES TOOL")
    print("=" * 60)

    # Create test suite
    suite = unittest.TestLoader().loadTestsFromTestCase(TestVerifyModelFiles)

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