#!/usr/bin/env python3
"""
Test file for extract_images tool from extract_notebook_images.py

Tests the extract_images tool which extracts embedded images from a Jupyter notebook
to the specified output directory. Supports PNG, JPEG, and SVG formats.
"""

import sys
import os
import tempfile
import shutil
import unittest
from unittest.mock import patch, MagicMock
from pathlib import Path

# Add the src directory to the Python path
project_root = Path(__file__).parent.parent.parent.parent
sys.path.insert(0, str(project_root / "src" / "tools"))

try:
    import extract_notebook_images
    from extract_notebook_images import NotebookImageExtractor

    # Access the function directly from the module
    if hasattr(extract_notebook_images, 'extract_images'):
        # Try to get the original function from the tool
        mcp_tool = getattr(extract_notebook_images, 'extract_images')
        if hasattr(mcp_tool, 'fn'):
            extract_images_func = mcp_tool.fn
        elif hasattr(mcp_tool, 'func'):
            extract_images_func = mcp_tool.func
        else:
            # If it's already the function, use it directly
            extract_images_func = mcp_tool
    else:
        raise ImportError("extract_images not found in module")

except ImportError as e:
    print(f"Failed to import extract_notebook_images: {e}")
    sys.exit(1)


class TestExtractImages(unittest.TestCase):
    """Test cases for extract_images tool"""

    def setUp(self):
        """Set up test fixtures"""
        self.test_temp_dir = tempfile.mkdtemp()
        self.test_notebook_path = "example_notebook.ipynb"
        self.test_output_dir = os.path.join(self.test_temp_dir, "images")

    def tearDown(self):
        """Clean up test fixtures"""
        if os.path.exists(self.test_temp_dir):
            shutil.rmtree(self.test_temp_dir)

    def test_extract_images_basic(self):
        """Test basic functionality of extract_images"""
        result = extract_images_func(self.test_notebook_path, self.test_output_dir)

        # Verify return type
        self.assertIsInstance(result, dict)

        # Verify required keys exist
        required_keys = ["images_extracted", "output_directory", "formats_found",
                        "timestamp", "supported_formats", "status"]
        for key in required_keys:
            self.assertIn(key, result, f"Missing required key: {key}")

        # Verify successful status
        self.assertEqual(result["status"], "success")

    def test_extract_images_tutorial_example(self):
        """Test extract_images with tutorial example values"""
        # From tutorial: result = extractor.extract_images(
        #     notebook_path="example_notebook.ipynb",
        #     output_dir="images"
        # )
        result = extract_images_func("example_notebook.ipynb", "images")

        # Check tutorial expected results
        self.assertEqual(result["images_extracted"], 3)
        self.assertEqual(result["formats_found"], ['PNG', 'JPEG', 'SVG'])
        self.assertEqual(result["status"], "success")

    def test_extract_images_creates_output_directory(self):
        """Test that extract_images creates the output directory"""
        output_dir = os.path.join(self.test_temp_dir, "new_images")
        self.assertFalse(os.path.exists(output_dir))

        result = extract_images_func(self.test_notebook_path, output_dir)

        # Directory should be created
        self.assertTrue(os.path.exists(output_dir))
        self.assertEqual(result["status"], "success")

    def test_extract_images_mock_files_created(self):
        """Test that mock image files are created in output directory"""
        result = extract_images_func(self.test_notebook_path, self.test_output_dir)

        # Check that files were created
        expected_files = ["plot_1.png", "chart_2.jpeg", "diagram_3.svg"]
        for filename in expected_files:
            file_path = os.path.join(self.test_output_dir, filename)
            self.assertTrue(os.path.exists(file_path), f"File {filename} should exist")

        self.assertEqual(result["images_extracted"], len(expected_files))

    def test_extract_images_empty_notebook_path(self):
        """Test extract_images with empty notebook path"""
        result = extract_images_func("", self.test_output_dir)

        # Should return error
        self.assertIn("error", result)
        self.assertEqual(result["error"], "notebook_path cannot be empty")

    def test_extract_images_empty_output_dir(self):
        """Test extract_images with empty output directory"""
        result = extract_images_func(self.test_notebook_path, "")

        # Should return error
        self.assertIn("error", result)
        self.assertEqual(result["error"], "output_dir cannot be empty")

    def test_extract_images_supported_formats(self):
        """Test that supported formats match tutorial expectations"""
        result = extract_images_func(self.test_notebook_path, self.test_output_dir)

        expected_formats = ['PNG', 'JPEG', 'SVG']
        self.assertEqual(result["supported_formats"], expected_formats)

    def test_extract_images_timestamp_format(self):
        """Test that timestamp is properly formatted"""
        result = extract_images_func(self.test_notebook_path, self.test_output_dir)

        timestamp = result["timestamp"]
        self.assertIsInstance(timestamp, str)
        self.assertRegex(timestamp, r'^\d{8}_\d{6}$')

    def test_extract_images_return_structure(self):
        """Test that return structure is complete and properly typed"""
        result = extract_images_func(self.test_notebook_path, self.test_output_dir)

        # Check all expected keys and types for success case
        expected_structure = {
            "images_extracted": int,
            "output_directory": str,
            "formats_found": list,
            "timestamp": str,
            "supported_formats": list,
            "status": str
        }

        for key, expected_type in expected_structure.items():
            self.assertIn(key, result)
            self.assertIsInstance(result[key], expected_type,
                                f"Key '{key}' should be of type {expected_type}")

    def test_extract_images_formats_found_contents(self):
        """Test that formats_found contains expected image formats"""
        result = extract_images_func(self.test_notebook_path, self.test_output_dir)

        formats_found = result["formats_found"]
        self.assertIn("PNG", formats_found)
        self.assertIn("JPEG", formats_found)
        self.assertIn("SVG", formats_found)

    def test_extract_images_output_directory_preserved(self):
        """Test that output_directory in result matches input"""
        result = extract_images_func(self.test_notebook_path, self.test_output_dir)

        self.assertEqual(result["output_directory"], self.test_output_dir)

    def test_extract_images_mock_file_contents(self):
        """Test that mock files contain expected content"""
        result = extract_images_func(self.test_notebook_path, self.test_output_dir)

        # Check file contents match expected mock format
        expected_files_content = [
            ("plot_1.png", "Mock PNG image (120KB)"),
            ("chart_2.jpeg", "Mock JPEG image (85KB)"),
            ("diagram_3.svg", "Mock SVG image (45KB)")
        ]

        for filename, expected_content in expected_files_content:
            file_path = os.path.join(self.test_output_dir, filename)
            with open(file_path, 'r') as f:
                content = f.read().strip()
                self.assertEqual(content, expected_content)

    def test_extract_images_error_handling(self):
        """Test error handling for extract_images"""
        # Test with None values
        result = extract_images_func(None, self.test_output_dir)
        self.assertIn("error", result)

        result = extract_images_func(self.test_notebook_path, None)
        self.assertIn("error", result)

    @patch('extract_notebook_images.NotebookImageExtractor.extract_images')
    def test_extract_images_exception_handling(self, mock_extract):
        """Test exception handling in extract_images"""
        # Mock an exception
        mock_extract.side_effect = Exception("Test exception")

        result = extract_images_func(self.test_notebook_path, self.test_output_dir)

        # Should return error status
        self.assertIn("error", result)
        self.assertEqual(result["status"], "failed")
        self.assertIn("Test exception", result["error"])

    def test_extract_images_tutorial_fidelity(self):
        """Test fidelity to tutorial example usage and outputs"""
        # From tutorial exact call:
        result = extract_images_func("example_notebook.ipynb", "images")

        # Tutorial expected outputs:
        # images_extracted: 3
        # output_directory: images
        # formats_found: ['PNG', 'JPEG', 'SVG']
        self.assertEqual(result["images_extracted"], 3)
        self.assertEqual(result["output_directory"], "images")
        self.assertEqual(result["formats_found"], ['PNG', 'JPEG', 'SVG'])
        self.assertEqual(result["status"], "success")


if __name__ == "__main__":
    print("Running tests for extract_images tool...")
    print("=" * 60)

    # Run tests
    unittest.main(verbosity=2)