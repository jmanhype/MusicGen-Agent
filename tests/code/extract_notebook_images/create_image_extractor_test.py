#!/usr/bin/env python3
"""
Test file for create_image_extractor tool from extract_notebook_images.py

Tests the create_image_extractor tool which creates a NotebookImageExtractor instance
and returns extractor information and supported formats.
"""

import sys
import os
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
    # The @tool decorator creates a tool but the original function should still be accessible
    if hasattr(extract_notebook_images, 'create_image_extractor'):
        # Try to get the original function from the tool
        mcp_tool = getattr(extract_notebook_images, 'create_image_extractor')
        if hasattr(mcp_tool, 'fn'):
            create_image_extractor_func = mcp_tool.fn
        elif hasattr(mcp_tool, 'func'):
            create_image_extractor_func = mcp_tool.func
        else:
            # If it's already the function, use it directly
            create_image_extractor_func = mcp_tool
    else:
        raise ImportError("create_image_extractor not found in module")

except ImportError as e:
    print(f"Failed to import extract_notebook_images: {e}")
    sys.exit(1)


class TestCreateImageExtractor(unittest.TestCase):
    """Test cases for create_image_extractor tool"""

    def test_create_image_extractor_basic(self):
        """Test basic functionality of create_image_extractor"""
        result = create_image_extractor_func()

        # Verify return type
        self.assertIsInstance(result, dict)

        # Verify required keys exist
        required_keys = ["extractor_created", "supported_formats", "description", "timestamp"]
        for key in required_keys:
            self.assertIn(key, result, f"Missing required key: {key}")

        # Verify values
        self.assertTrue(result["extractor_created"])
        self.assertEqual(result["supported_formats"], ['PNG', 'JPEG', 'SVG'])
        self.assertEqual(result["description"], "Utility for extracting embedded images from Jupyter notebooks")
        self.assertIsInstance(result["timestamp"], str)

    def test_supported_formats_match_tutorial(self):
        """Test that supported formats match tutorial expectations"""
        result = create_image_extractor_func()

        # From tutorial: extractor.supported_formats = ['PNG', 'JPEG', 'SVG']
        expected_formats = ['PNG', 'JPEG', 'SVG']
        self.assertEqual(result["supported_formats"], expected_formats)

    def test_extractor_created_flag(self):
        """Test that extractor_created flag is always True"""
        result = create_image_extractor_func()
        self.assertTrue(result["extractor_created"])

    def test_timestamp_format(self):
        """Test that timestamp is properly formatted"""
        result = create_image_extractor_func()
        timestamp = result["timestamp"]

        # Should be a string with timestamp format YYYYMMDD_HHMMSS
        self.assertIsInstance(timestamp, str)
        self.assertRegex(timestamp, r'^\d{8}_\d{6}$')

    def test_description_content(self):
        """Test that description matches expected content"""
        result = create_image_extractor_func()
        expected_description = "Utility for extracting embedded images from Jupyter notebooks"
        self.assertEqual(result["description"], expected_description)

    def test_multiple_calls_consistency(self):
        """Test that multiple calls return consistent data"""
        result1 = create_image_extractor_func()
        result2 = create_image_extractor_func()

        # These should be consistent across calls
        self.assertEqual(result1["extractor_created"], result2["extractor_created"])
        self.assertEqual(result1["supported_formats"], result2["supported_formats"])
        self.assertEqual(result1["description"], result2["description"])

        # Timestamp should be the same (from module-level timestamp)
        self.assertEqual(result1["timestamp"], result2["timestamp"])

    def test_no_parameters_required(self):
        """Test that create_image_extractor takes no parameters"""
        # This should work without any parameters
        result = create_image_extractor_func()
        self.assertIsInstance(result, dict)

    def test_return_structure_complete(self):
        """Test that return structure is complete and properly typed"""
        result = create_image_extractor_func()

        # Check all expected keys and types
        expected_structure = {
            "extractor_created": bool,
            "supported_formats": list,
            "description": str,
            "timestamp": str
        }

        for key, expected_type in expected_structure.items():
            self.assertIn(key, result)
            self.assertIsInstance(result[key], expected_type,
                                f"Key '{key}' should be of type {expected_type}")

    def test_supported_formats_are_strings(self):
        """Test that all supported formats are strings"""
        result = create_image_extractor_func()
        formats = result["supported_formats"]

        for format_name in formats:
            self.assertIsInstance(format_name, str)

    def test_tutorial_fidelity(self):
        """Test fidelity to tutorial example usage"""
        # From tutorial: extractor = NotebookImageExtractor()
        # The tool should create an extractor and return its information
        result = create_image_extractor_func()

        # Should match tutorial expectations
        self.assertTrue(result["extractor_created"])
        self.assertIn("PNG", result["supported_formats"])
        self.assertIn("JPEG", result["supported_formats"])
        self.assertIn("SVG", result["supported_formats"])


if __name__ == "__main__":
    print("Running tests for create_image_extractor tool...")
    print("=" * 60)

    # Run tests
    unittest.main(verbosity=2)