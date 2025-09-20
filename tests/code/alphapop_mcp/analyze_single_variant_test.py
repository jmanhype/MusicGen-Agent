#!/usr/bin/env python3
"""
Test file for analyze_single_variant() function from alphapop_mcp.py

Tests the individual variant analysis functionality with proper validation.
"""

import sys
import os
import unittest
from unittest.mock import patch, MagicMock
import time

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
    from tools.alphapop_mcp import analyze_single_variant
except ImportError as e:
    print(f"Import error: {e}")
    sys.exit(1)


class TestAnalyzeSingleVariant(unittest.TestCase):
    """Test cases for analyze_single_variant function."""

    def test_variant_analysis_success_with_valid_inputs(self):
        """Test successful variant analysis with valid inputs."""
        variant = "chr1:12345:A>T"
        analysis_type = "pathogenicity"

        result = analyze_single_variant(variant, analysis_type)

        # Verify result is a string
        self.assertIsInstance(result, str)

        # Verify key components are present
        self.assertIn("AlphaPOP Individual Variant Analysis", result)
        self.assertIn(f"Variant: {variant}", result)
        self.assertIn(f"Analysis Type: {analysis_type}", result)

    def test_variant_analysis_process_indicators(self):
        """Test that variant analysis shows processing indicators."""
        result = analyze_single_variant("rs1234", "functional")

        # Verify processing indicators
        self.assertIn("Analyzing variant...", result)
        self.assertIn("✓ Retrieved variant annotation", result)
        self.assertIn("✓ Applied predictive models", result)
        self.assertIn("✓ Generated confidence scores", result)

    def test_variant_analysis_results_content(self):
        """Test that variant analysis includes expected results."""
        result = analyze_single_variant("chr2:67890:C>G", "pathogenicity")

        # Verify analysis results are present
        self.assertIn("Analysis Results:", result)
        self.assertIn("Pathogenicity Score:", result)
        self.assertIn("Functional Impact:", result)
        self.assertIn("Conservation Score:", result)
        self.assertIn("Population Frequency:", result)
        self.assertIn("Clinical Significance:", result)

    def test_variant_analysis_specific_values(self):
        """Test that variant analysis returns specific expected values."""
        result = analyze_single_variant("test_variant", "pathogenicity")

        # Verify specific values from mock implementation
        self.assertIn("Pathogenicity Score: 0.87 (High confidence)", result)
        self.assertIn("Functional Impact: Likely damaging", result)
        self.assertIn("Conservation Score: 0.94", result)
        self.assertIn("Population Frequency: 0.0001", result)
        self.assertIn("Clinical Significance: Pathogenic", result)

    def test_variant_analysis_format_structure(self):
        """Test the format structure of variant analysis output."""
        result = analyze_single_variant("variant123", "functional")

        # Verify header format
        self.assertIn("=" * 37, result)

        # Verify structured sections
        lines = result.split('\n')
        self.assertGreater(len(lines), 10)  # Should have multiple lines

        # Verify checkmarks are present
        self.assertIn("✓", result)

    def test_variant_analysis_timing(self):
        """Test that variant analysis includes simulated delay."""
        start_time = time.time()
        result = analyze_single_variant("chr1:100:A>G", "pathogenicity")
        end_time = time.time()

        # Should take at least 0.2 seconds due to sleep in function
        self.assertGreaterEqual(end_time - start_time, 0.15)  # Allow some tolerance

        # Verify result is still valid
        self.assertIsInstance(result, str)
        self.assertIn("AlphaPOP Individual Variant Analysis", result)

    def test_variant_analysis_invalid_variant_parameter(self):
        """Test error handling for invalid variant parameter."""
        # Test with None
        result = analyze_single_variant(None, "pathogenicity")
        self.assertIn("Error: variant parameter is required and must be a string", result)

        # Test with empty string
        result = analyze_single_variant("", "pathogenicity")
        self.assertIn("Error: variant parameter is required and must be a string", result)

        # Test with non-string type
        result = analyze_single_variant(123, "pathogenicity")
        self.assertIn("Error: variant parameter is required and must be a string", result)

    def test_variant_analysis_invalid_analysis_type_parameter(self):
        """Test error handling for invalid analysis_type parameter."""
        # Test with None
        result = analyze_single_variant("rs123", None)
        self.assertIn("Error: analysis_type parameter is required and must be a string", result)

        # Test with empty string
        result = analyze_single_variant("rs123", "")
        self.assertIn("Error: analysis_type parameter is required and must be a string", result)

        # Test with non-string type
        result = analyze_single_variant("rs123", 456)
        self.assertIn("Error: analysis_type parameter is required and must be a string", result)

    def test_variant_analysis_different_analysis_types(self):
        """Test variant analysis with different analysis types."""
        variant = "chr1:12345:A>T"
        analysis_types = ["pathogenicity", "functional", "splicing", "regulatory"]

        for analysis_type in analysis_types:
            result = analyze_single_variant(variant, analysis_type)
            self.assertIsInstance(result, str)
            self.assertIn(f"Analysis Type: {analysis_type}", result)
            self.assertIn("AlphaPOP Individual Variant Analysis", result)

    def test_variant_analysis_different_variant_formats(self):
        """Test variant analysis with different variant identifier formats."""
        analysis_type = "pathogenicity"
        variants = [
            "chr1:12345:A>T",
            "rs123456789",
            "1:g.12345A>T",
            "NM_000123.4:c.456G>A",
            "BRCA1:p.Arg456Ter"
        ]

        for variant in variants:
            result = analyze_single_variant(variant, analysis_type)
            self.assertIsInstance(result, str)
            self.assertIn(f"Variant: {variant}", result)
            self.assertIn("AlphaPOP Individual Variant Analysis", result)

    @patch('tools.alphapop_mcp.time.sleep', side_effect=Exception("Mock error"))
    def test_variant_analysis_error_handling(self, mock_sleep):
        """Test error handling during variant analysis process."""
        result = analyze_single_variant("rs123", "pathogenicity")

        # Should return error message
        self.assertIsInstance(result, str)
        self.assertIn("Error in variant analysis", result)
        self.assertIn("Mock error", result)

    def test_variant_analysis_output_consistency(self):
        """Test that multiple calls with same parameters produce consistent output."""
        variant = "chr1:12345:A>T"
        analysis_type = "pathogenicity"

        result1 = analyze_single_variant(variant, analysis_type)
        result2 = analyze_single_variant(variant, analysis_type)

        # Both should be strings with same key components
        self.assertIsInstance(result1, str)
        self.assertIsInstance(result2, str)

        # Key components should be identical
        key_phrases = [
            "AlphaPOP Individual Variant Analysis",
            f"Variant: {variant}",
            f"Analysis Type: {analysis_type}",
            "Pathogenicity Score: 0.87"
        ]

        for phrase in key_phrases:
            self.assertIn(phrase, result1)
            self.assertIn(phrase, result2)

    def test_variant_analysis_comprehensive_coverage(self):
        """Test comprehensive coverage of all analysis components."""
        result = analyze_single_variant("comprehensive_test_variant", "complete")

        # Verify all expected sections are present
        expected_sections = [
            "AlphaPOP Individual Variant Analysis",
            "Analyzing variant...",
            "Analysis Results:",
            "Pathogenicity Score:",
            "Functional Impact:",
            "Conservation Score:",
            "Population Frequency:",
            "Clinical Significance:"
        ]

        for section in expected_sections:
            self.assertIn(section, result, f"Missing section: {section}")


if __name__ == '__main__':
    # Set up test environment
    print("=" * 60)
    print("TESTING: analyze_single_variant() function")
    print("=" * 60)

    # Run tests
    unittest.main(verbosity=2)