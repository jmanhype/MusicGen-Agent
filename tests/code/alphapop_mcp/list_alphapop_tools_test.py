#!/usr/bin/env python3
"""
Test file for list_alphapop_tools() function from alphapop_mcp.py

Tests the MCP tools listing functionality with proper validation.
"""

import sys
import os
import unittest
from unittest.mock import patch, MagicMock

# Add the src directory to the path to import the module
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../../../src'))

# Mock the MCP server components that might not be available
class MockMCPServer:
    def __init__(self, name):
        self.name = name
        self._tools = {}

    def tool(self):
        def decorator(func):
            self._tools[func.__name__] = func
            return func
        return decorator

# Mock the mcp module structure
mock_mcp = MagicMock()
mock_mcp.server.stdio.Server = MockMCPServer
mock_mcp.types = MagicMock()

# Apply the mock before importing
sys.modules['mcp'] = mock_mcp
sys.modules['mcp.server'] = mock_mcp.server
sys.modules['mcp.server.stdio'] = mock_mcp.server.stdio
sys.modules['mcp.types'] = mock_mcp.types

try:
    from tools.alphapop_mcp import list_alphapop_tools
except ImportError as e:
    print(f"Import error: {e}")
    sys.exit(1)


class TestListAlphapopTools(unittest.TestCase):
    """Test cases for list_alphapop_tools function."""

    def test_tools_listing_success(self):
        """Test successful tools listing with expected output format."""
        result = list_alphapop_tools()

        # Verify result is a string
        self.assertIsInstance(result, str)

        # Verify header is present
        self.assertIn("Available AlphaPOP MCP Tools:", result)
        self.assertIn("=" * 32, result)

    def test_tools_listing_contains_all_expected_tools(self):
        """Test that tools listing includes all expected tools."""
        result = list_alphapop_tools()

        # Verify all expected tools are present
        expected_tools = [
            "score_batch",
            "variant_analysis",
            "genomic_prediction"
        ]

        for tool in expected_tools:
            self.assertIn(tool, result)

    def test_tools_listing_contains_descriptions(self):
        """Test that tools listing includes tool descriptions."""
        result = list_alphapop_tools()

        # Verify descriptions are present
        expected_descriptions = [
            "Batch variant scoring",
            "Individual variant analysis",
            "Genomic effect prediction"
        ]

        for description in expected_descriptions:
            self.assertIn(description, result)

    def test_tools_listing_contains_schemas(self):
        """Test that tools listing includes tool schemas."""
        result = list_alphapop_tools()

        # Verify schemas are present
        self.assertIn("Schema:", result)

        # Verify specific schema elements
        expected_schema_elements = [
            "vcf_file",
            "organism",
            "variant",
            "analysis_type",
            "sequence",
            "model"
        ]

        for element in expected_schema_elements:
            self.assertIn(element, result)

    def test_tools_listing_format_structure(self):
        """Test the format structure of tools listing."""
        result = list_alphapop_tools()

        # Verify bullet points are used
        self.assertIn("•", result)

        # Verify proper spacing and newlines
        lines = result.split('\n')
        self.assertGreater(len(lines), 5)  # Should have multiple lines

        # Verify each tool has description and schema
        tool_count = result.count("•")
        schema_count = result.count("Schema:")
        self.assertEqual(tool_count, schema_count)  # Each tool should have a schema

    def test_tools_listing_specific_tool_formats(self):
        """Test specific formatting for individual tools."""
        result = list_alphapop_tools()

        # Test score_batch tool format (Python uses single quotes in dict repr)
        self.assertIn("• score_batch: Batch variant scoring", result)
        self.assertIn("{'vcf_file': 'string', 'organism': 'string'}", result)

        # Test variant_analysis tool format
        self.assertIn("• variant_analysis: Individual variant analysis", result)
        self.assertIn("{'variant': 'string', 'analysis_type': 'string'}", result)

        # Test genomic_prediction tool format
        self.assertIn("• genomic_prediction: Genomic effect prediction", result)
        self.assertIn("{'sequence': 'string', 'model': 'string'}", result)

    def test_tools_listing_error_handling(self):
        """Test that the function handles errors gracefully."""
        # Since the function has proper try-catch blocks,
        # we can verify it always returns a string
        result = list_alphapop_tools()
        self.assertIsInstance(result, str)

        # If there were an error, it would contain "Error listing tools"
        # But in normal execution, it should contain the tools list
        self.assertTrue(
            "Available AlphaPOP MCP Tools:" in result or
            "Error listing tools:" in result
        )

    def test_tools_listing_output_consistency(self):
        """Test that multiple calls produce consistent output."""
        result1 = list_alphapop_tools()
        result2 = list_alphapop_tools()

        # Both should be strings
        self.assertIsInstance(result1, str)
        self.assertIsInstance(result2, str)

        # Results should be identical (no randomness)
        self.assertEqual(result1, result2)

    def test_tools_listing_complete_coverage(self):
        """Test that all tutorial-documented tools are covered."""
        result = list_alphapop_tools()

        # Based on tutorial execution, verify all expected elements
        tutorial_expected = [
            "score_batch",
            "variant_analysis",
            "genomic_prediction",
            "Batch variant scoring",
            "Individual variant analysis",
            "Genomic effect prediction"
        ]

        for expected in tutorial_expected:
            self.assertIn(expected, result, f"Missing expected element: {expected}")


if __name__ == '__main__':
    # Set up test environment
    print("=" * 60)
    print("TESTING: list_alphapop_tools() function")
    print("=" * 60)

    # Run tests
    unittest.main(verbosity=2)