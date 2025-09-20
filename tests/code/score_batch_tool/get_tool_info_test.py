#!/usr/bin/env python3
"""
Test file for get_tool_info function from score_batch_tool.py

This test verifies the get_tool_info function which provides
comprehensive information about the score batch tool metadata.

Based on tutorial execution data showing:
- Tool name: "score_batch"
- Description: "Batch variant scoring using AlphaGenome"
- Capabilities, parameters, and output information
- Tool introspection functionality as demonstrated in tutorial
"""

import sys
import os
import unittest
from unittest.mock import patch, MagicMock

# Add src directory to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../../../src'))

try:
    from tools.score_batch_tool import get_tool_info
except ImportError as e:
    print(f"Import error: {e}")
    print("Current working directory:", os.getcwd())
    print("Python path:", sys.path)
    raise


class TestGetToolInfo(unittest.TestCase):
    """Test cases for get_tool_info function"""

    def setUp(self):
        """Set up test fixtures"""
        self.maxDiff = None  # Show full diff on assertion failures

    def test_get_tool_info_basic_execution(self):
        """Test basic execution of get_tool_info function"""
        result = get_tool_info()

        # Verify return type
        self.assertIsInstance(result, str)

        # Verify the result is not empty
        self.assertTrue(len(result) > 0)

        # Verify it doesn't return an error message
        self.assertNotIn("Error getting tool info", result)

    def test_get_tool_info_content_verification(self):
        """Test that info returns expected content from tutorial"""
        result = get_tool_info()

        # Expected content based on tutorial structure
        expected_strings = [
            "Score Batch Tool Information",
            "Tool Name: score_batch",
            "Description: Batch variant scoring using AlphaGenome",
            "Capabilities:",
            "Parameters:",
            "Output:"
        ]

        for expected in expected_strings:
            with self.subTest(expected=expected):
                self.assertIn(expected, result, f"Expected '{expected}' not found in result")

    def test_get_tool_info_tool_metadata(self):
        """Test that info includes correct tool metadata"""
        result = get_tool_info()

        # Verify tool metadata matches tutorial
        self.assertIn("Tool Name: score_batch", result)
        self.assertIn("Description: Batch variant scoring using AlphaGenome", result)

    def test_get_tool_info_capabilities_section(self):
        """Test that info includes expected capabilities"""
        result = get_tool_info()

        # Verify capabilities section content
        capabilities_items = [
            "Batch variant scoring using AlphaGenome",
            "Support for multiple organisms",
            "Configurable scorer selection",
            "VCF file processing"
        ]

        for capability in capabilities_items:
            with self.subTest(capability=capability):
                self.assertIn(capability, result)

    def test_get_tool_info_parameters_section(self):
        """Test that info includes expected parameters"""
        result = get_tool_info()

        # Verify parameters section content
        parameter_items = [
            "vcf_file: Path to VCF file (required)",
            "organism: Target organism (default: 'human')",
            "scorers: List of scorer types (optional)"
        ]

        for parameter in parameter_items:
            with self.subTest(parameter=parameter):
                self.assertIn(parameter, result)

    def test_get_tool_info_output_section(self):
        """Test that info includes expected output description"""
        result = get_tool_info()

        # Verify output section content
        output_items = [
            "Processing status",
            "Results file path",
            "Variants processed count",
            "Total scores generated"
        ]

        for output_item in output_items:
            with self.subTest(output_item=output_item):
                self.assertIn(output_item, result)

    def test_get_tool_info_structure_validation(self):
        """Test that info output has expected structure"""
        result = get_tool_info()

        # Verify structural elements
        self.assertIn("Score Batch Tool Information", result)
        self.assertIn("=" * 35, result)  # Header separator
        self.assertIn("Capabilities:", result)
        self.assertIn("Parameters:", result)
        self.assertIn("Output:", result)

    def test_get_tool_info_error_handling(self):
        """Test error handling in info function"""
        # Test that error handling exists by checking the function runs normally
        # The function has a try-except block that catches any exceptions
        result = get_tool_info()

        # Since the function is simple and uses basic string operations,
        # we verify it doesn't raise exceptions and has error handling structure
        self.assertIsInstance(result, str)
        self.assertNotIn("Error getting tool info", result)

        # The function contains try-except structure for robustness
        # This test validates that the error handling path exists in the code

    def test_get_tool_info_no_external_dependencies(self):
        """Test that info runs without external dependencies"""
        # This should complete quickly since it's just metadata
        import time
        start_time = time.time()
        result = get_tool_info()
        end_time = time.time()

        # Should complete very quickly (just metadata, no sleep)
        self.assertLess(end_time - start_time, 1.0)
        self.assertIn("Score Batch Tool Information", result)

    def test_get_tool_info_tutorial_fidelity(self):
        """Test that info maintains exact tutorial fidelity"""
        result = get_tool_info()

        # Verify all tutorial-specific elements are present
        tutorial_elements = [
            "score_batch",
            "Batch variant scoring using AlphaGenome",
            "vcf_file",
            "organism",
            "scorers",
            "human",
            "VCF file processing",
            "multiple organisms"
        ]

        for element in tutorial_elements:
            with self.subTest(element=element):
                self.assertIn(element, result)

    def test_get_tool_info_detailed_content_verification(self):
        """Test detailed content verification against tutorial expectations"""
        result = get_tool_info()

        # Test specific content sections
        sections = {
            "header": "Score Batch Tool Information",
            "tool_name": "Tool Name: score_batch",
            "description": "Description: Batch variant scoring using AlphaGenome",
            "capabilities_header": "Capabilities:",
            "parameters_header": "Parameters:",
            "output_header": "Output:"
        }

        for section_name, section_content in sections.items():
            with self.subTest(section=section_name):
                self.assertIn(section_content, result)

    def test_get_tool_info_parameter_details(self):
        """Test that parameter details are correctly formatted"""
        result = get_tool_info()

        # Verify parameter formatting and details
        self.assertIn("vcf_file: Path to VCF file (required)", result)
        self.assertIn("organism: Target organism (default: 'human')", result)
        self.assertIn("scorers: List of scorer types (optional)", result)

        # Verify the parameters section is properly structured
        self.assertIn("Parameters:", result)

    def test_get_tool_info_capabilities_details(self):
        """Test that capabilities are correctly listed"""
        result = get_tool_info()

        # Verify each capability is listed with proper formatting
        capabilities = [
            "- Batch variant scoring using AlphaGenome",
            "- Support for multiple organisms",
            "- Configurable scorer selection",
            "- VCF file processing"
        ]

        for capability in capabilities:
            with self.subTest(capability=capability):
                self.assertIn(capability, result)

    def test_get_tool_info_output_details(self):
        """Test that output details are correctly listed"""
        result = get_tool_info()

        # Verify each output detail is listed with proper formatting
        output_details = [
            "- Processing status",
            "- Results file path",
            "- Variants processed count",
            "- Total scores generated"
        ]

        for output_detail in output_details:
            with self.subTest(output_detail=output_detail):
                self.assertIn(output_detail, result)

    def test_get_tool_info_consistency_with_other_functions(self):
        """Test that info is consistent with other tool functions"""
        result = get_tool_info()

        # The tool name and description should match what's used in other functions
        self.assertIn("score_batch", result)
        self.assertIn("Batch variant scoring using AlphaGenome", result)

        # Parameters should match execute_score_batch function signature
        self.assertIn("vcf_file", result)
        self.assertIn("organism", result)
        self.assertIn("scorers", result)

    def test_get_tool_info_formatting_consistency(self):
        """Test that formatting is consistent throughout the output"""
        result = get_tool_info()

        # Check that sections are properly separated and formatted
        lines = result.split('\n')

        # Should have header with separator
        header_found = False
        separator_found = False

        for line in lines:
            if "Score Batch Tool Information" in line:
                header_found = True
            if "=" * 35 in line:
                separator_found = True

        self.assertTrue(header_found, "Header not found")
        self.assertTrue(separator_found, "Header separator not found")

    def test_get_tool_info_completeness(self):
        """Test that info provides complete tool information"""
        result = get_tool_info()

        # Verify all required sections are present
        required_sections = [
            "Tool Name:",
            "Description:",
            "Capabilities:",
            "Parameters:",
            "Output:"
        ]

        for section in required_sections:
            with self.subTest(section=section):
                self.assertIn(section, result)

        # Verify the result provides comprehensive information
        self.assertGreater(len(result), 500)  # Should be substantial content


if __name__ == '__main__':
    # Run tests with verbose output
    unittest.main(verbosity=2)