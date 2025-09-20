#!/usr/bin/env python3
"""
Comprehensive test suite for check_existing_files tool.
Tests file existence checking and status overview based on tutorial examples.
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
from src.tools.download_model import check_existing_files as check_existing_files_tool, REQUIRED_FILES
from src.tools.download_model import _mock_download_file

# Get the actual function from the FunctionTool
check_existing_files = check_existing_files_tool.fn

class TestCheckExistingFiles(unittest.TestCase):
    """Test suite for check_existing_files tool function"""

    def setUp(self):
        """Set up test environment before each test"""
        # Create temporary directory for test assets
        self.test_temp_dir = tempfile.mkdtemp(prefix="test_check_existing_")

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

    def test_check_empty_directory(self):
        """Test checking with no files present"""
        print("\n🧪 Testing check with empty directory...")

        result = check_existing_files()

        # Verify return structure
        self.assertIsInstance(result, dict)
        self.assertIn("message", result)
        self.assertIn("existing_count", result)
        self.assertIn("missing_count", result)
        self.assertIn("existing_files", result)
        self.assertIn("missing_files", result)
        self.assertIn("required_files_total", result)
        self.assertIn("artifacts", result)
        self.assertIn("assets_directory", result)
        self.assertIn("reference", result)

        # Verify counts with empty directory
        self.assertEqual(result["existing_count"], 0)
        self.assertEqual(result["missing_count"], len(REQUIRED_FILES))
        self.assertEqual(result["required_files_total"], len(REQUIRED_FILES))

        # Verify file lists
        self.assertEqual(len(result["existing_files"]), 0)
        self.assertEqual(len(result["missing_files"]), len(REQUIRED_FILES))
        self.assertEqual(set(result["missing_files"]), set(REQUIRED_FILES))

        print(f"✅ Empty directory correctly shows {result['missing_count']} missing files")

    def test_check_with_all_files_present(self):
        """Test checking when all required files are present"""
        print("\n🧪 Testing check with all files present...")

        # Create all required mock files
        for filename in REQUIRED_FILES:
            _mock_download_file(filename, self.test_temp_dir)

        result = check_existing_files()

        # Verify all files are detected
        self.assertEqual(result["existing_count"], len(REQUIRED_FILES))
        self.assertEqual(result["missing_count"], 0)
        self.assertEqual(len(result["existing_files"]), len(REQUIRED_FILES))
        self.assertEqual(len(result["missing_files"]), 0)

        # Verify existing files format (list of tuples: filename, size_mb)
        for file_entry in result["existing_files"]:
            self.assertIsInstance(file_entry, tuple)
            self.assertEqual(len(file_entry), 2)
            filename, size_mb = file_entry
            self.assertIn(filename, REQUIRED_FILES)
            self.assertIsInstance(size_mb, (int, float))
            self.assertGreater(size_mb, 0)

        print(f"✅ All {result['existing_count']} files detected")

    def test_check_partial_files(self):
        """Test checking with only some files present"""
        print("\n🧪 Testing check with partial files...")

        # Create only first 3 files
        test_files = REQUIRED_FILES[:3]
        for filename in test_files:
            _mock_download_file(filename, self.test_temp_dir)

        result = check_existing_files()

        # Should detect partial files
        self.assertEqual(result["existing_count"], len(test_files))
        self.assertEqual(result["missing_count"], len(REQUIRED_FILES) - len(test_files))
        self.assertEqual(len(result["existing_files"]), len(test_files))
        self.assertEqual(len(result["missing_files"]), len(REQUIRED_FILES) - len(test_files))

        # Verify file categorization
        existing_filenames = [f[0] for f in result["existing_files"]]
        self.assertEqual(set(existing_filenames), set(test_files))

        expected_missing = set(REQUIRED_FILES) - set(test_files)
        self.assertEqual(set(result["missing_files"]), expected_missing)

        print(f"✅ Partial files correctly detected: {result['existing_count']} existing, {result['missing_count']} missing")

    def test_file_size_tracking(self):
        """Test file size tracking in existing files"""
        print("\n🧪 Testing file size tracking...")

        # Create mix of ONNX and JSON files
        test_files = ["text_encoder.onnx", "tokenizer.json", "config.json"]
        for filename in test_files:
            _mock_download_file(filename, self.test_temp_dir)

        result = check_existing_files()

        existing_files = result["existing_files"]
        self.assertEqual(len(existing_files), len(test_files))

        # Check file sizes
        for filename, size_mb in existing_files:
            if filename.endswith(".onnx"):
                # ONNX files should be around 50MB (mock size)
                self.assertGreater(size_mb, 40)
                self.assertLess(size_mb, 60)
            elif filename.endswith(".json"):
                # JSON files should be much smaller
                self.assertGreater(size_mb, 0)
                self.assertLess(size_mb, 1)

        print(f"✅ File sizes correctly tracked")

    def test_artifacts_structure(self):
        """Test artifacts section structure"""
        print("\n🧪 Testing artifacts structure...")

        # Create some test files
        test_files = ["text_encoder.onnx", "tokenizer.json"]
        for filename in test_files:
            _mock_download_file(filename, self.test_temp_dir)

        result = check_existing_files()

        # Check artifacts structure
        artifacts = result["artifacts"]
        self.assertIsInstance(artifacts, list)
        self.assertEqual(len(artifacts), 1)

        artifact = artifacts[0]
        self.assertIn("description", artifact)
        self.assertIn("path", artifact)
        self.assertIn("existing_files", artifact)
        self.assertIn("missing_files", artifact)

        # Verify artifact content matches top-level results
        artifact_existing = artifact["existing_files"]
        artifact_missing = artifact["missing_files"]

        # Artifact existing files should have filename and size_mb structure
        for file_info in artifact_existing:
            self.assertIn("filename", file_info)
            self.assertIn("size_mb", file_info)

        # Verify counts match
        self.assertEqual(len(artifact_existing), result["existing_count"])
        self.assertEqual(len(artifact_missing), result["missing_count"])

        print(f"✅ Artifacts structure is correct")

    def test_assets_directory_reporting(self):
        """Test assets directory path reporting"""
        print("\n🧪 Testing assets directory reporting...")

        result = check_existing_files()

        self.assertIn("assets_directory", result)
        assets_dir = result["assets_directory"]

        # Should be absolute path
        self.assertTrue(os.path.isabs(assets_dir))

        # Should point to our temp directory
        self.assertEqual(Path(assets_dir).resolve(), Path(self.test_temp_dir).resolve())

        print(f"✅ Assets directory correctly reported: {assets_dir}")

    def test_message_format(self):
        """Test message format with different scenarios"""
        print("\n🧪 Testing message format...")

        # Test with no files
        result_empty = check_existing_files()
        message_empty = result_empty["message"]
        self.assertIn("0/10", message_empty)  # Should show 0 out of total

        # Test with some files
        _mock_download_file("text_encoder.onnx", self.test_temp_dir)
        _mock_download_file("tokenizer.json", self.test_temp_dir)

        result_partial = check_existing_files()
        message_partial = result_partial["message"]
        self.assertIn("2/10", message_partial)  # Should show 2 out of total

        # Test with all files
        for filename in REQUIRED_FILES:
            if not os.path.exists(os.path.join(self.test_temp_dir, filename)):
                _mock_download_file(filename, self.test_temp_dir)

        result_full = check_existing_files()
        message_full = result_full["message"]
        self.assertIn("10/10", message_full)  # Should show all files

        print(f"✅ Messages correctly formatted")
        print(f"  - Empty: {message_empty}")
        print(f"  - Partial: {message_partial}")
        print(f"  - Full: {message_full}")

    def test_reference_url_format(self):
        """Test reference URL format"""
        print("\n🧪 Testing reference URL format...")

        result = check_existing_files()

        self.assertIn("reference", result)
        reference = result["reference"]
        self.assertIn("https://huggingface.co/", reference)
        self.assertIn("itsmax/TinyMusician", reference)

        print(f"✅ Reference URL correct: {reference}")

    def test_required_files_total_consistency(self):
        """Test that required_files_total is consistent"""
        print("\n🧪 Testing required_files_total consistency...")

        result = check_existing_files()

        # Should always equal length of REQUIRED_FILES
        self.assertEqual(result["required_files_total"], len(REQUIRED_FILES))

        # Sum of existing and missing should equal total
        total_accounted = result["existing_count"] + result["missing_count"]
        self.assertEqual(total_accounted, result["required_files_total"])

        print(f"✅ Required files total consistent: {result['required_files_total']}")

    def test_comprehensive_file_status(self):
        """Test comprehensive file status with mixed scenario"""
        print("\n🧪 Testing comprehensive file status...")

        # Create only ONNX files (4 out of 10 total)
        onnx_files = [f for f in REQUIRED_FILES if f.endswith(".onnx")]
        for filename in onnx_files:
            _mock_download_file(filename, self.test_temp_dir)

        result = check_existing_files()

        # Verify counts
        self.assertEqual(result["existing_count"], len(onnx_files))
        self.assertEqual(result["missing_count"], len(REQUIRED_FILES) - len(onnx_files))

        # Verify file types in existing files
        existing_filenames = [f[0] for f in result["existing_files"]]
        for filename in existing_filenames:
            self.assertTrue(filename.endswith(".onnx"))

        # Verify missing files are all JSON files
        for filename in result["missing_files"]:
            self.assertTrue(filename.endswith(".json"))

        print(f"✅ Comprehensive status correctly tracked")
        print(f"  - ONNX files present: {len(onnx_files)}")
        print(f"  - JSON files missing: {len(result['missing_files'])}")

def run_tests():
    """Run all tests for check_existing_files"""
    print("=" * 60)
    print("🧪 TESTING CHECK_EXISTING_FILES TOOL")
    print("=" * 60)

    # Create test suite
    suite = unittest.TestLoader().loadTestsFromTestCase(TestCheckExistingFiles)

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