#!/usr/bin/env python3
"""
Test file for demonstrate_mcp_orchestration() function from alphapop_mcp.py

Tests the complete MCP server orchestration workflow demonstration.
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
    from tools.alphapop_mcp import demonstrate_mcp_orchestration
except ImportError as e:
    print(f"Import error: {e}")
    sys.exit(1)


class TestDemonstrateMcpOrchestration(unittest.TestCase):
    """Test cases for demonstrate_mcp_orchestration function."""

    def test_orchestration_success(self):
        """Test successful MCP orchestration demonstration."""
        result = demonstrate_mcp_orchestration()

        # Verify result is a string
        self.assertIsInstance(result, str)

        # Verify key components are present
        self.assertIn("AlphaPOP MCP Server Demo", result)
        self.assertIn("MCP server orchestration completed!", result)

    def test_orchestration_includes_server_startup(self):
        """Test that orchestration includes server startup output."""
        result = demonstrate_mcp_orchestration()

        # Verify server startup components
        self.assertIn("Starting AlphaPOP MCP server on port 8080", result)
        self.assertIn("Available tools: score_batch, variant_analysis, genomic_prediction", result)
        self.assertIn("✓ MCP server started successfully", result)
        self.assertIn("✓ HTTP endpoint: http://localhost:8080", result)

    def test_orchestration_includes_tools_listing(self):
        """Test that orchestration includes tools listing output."""
        result = demonstrate_mcp_orchestration()

        # Verify tools listing components
        self.assertIn("Available AlphaPOP MCP Tools:", result)
        self.assertIn("• score_batch: Batch variant scoring", result)
        self.assertIn("• variant_analysis: Individual variant analysis", result)
        self.assertIn("• genomic_prediction: Genomic effect prediction", result)

    def test_orchestration_includes_completion_indicators(self):
        """Test that orchestration includes completion indicators."""
        result = demonstrate_mcp_orchestration()

        # Verify completion indicators
        self.assertIn("MCP server orchestration completed!", result)
        self.assertIn("✓ All AlphaPOP tools registered and available", result)
        self.assertIn("✓ MCP interface ready for client connections", result)

    def test_orchestration_workflow_order(self):
        """Test that orchestration follows the correct workflow order."""
        result = demonstrate_mcp_orchestration()

        # Find positions of key sections
        server_start_pos = result.find("Starting AlphaPOP MCP server")
        tools_list_pos = result.find("Available AlphaPOP MCP Tools:")
        completion_pos = result.find("MCP server orchestration completed!")

        # Verify correct order
        self.assertGreater(tools_list_pos, server_start_pos,
                          "Tools listing should come after server startup")
        self.assertGreater(completion_pos, tools_list_pos,
                          "Completion should come after tools listing")

    def test_orchestration_format_structure(self):
        """Test the format structure of orchestration output."""
        result = demonstrate_mcp_orchestration()

        # Verify presence of formatting elements
        self.assertIn("=" * 30, result)  # From server startup
        self.assertIn("=" * 32, result)  # From tools listing

        # Verify structured sections
        lines = result.split('\n')
        self.assertGreater(len(lines), 15)  # Should have many lines

        # Verify checkmarks are present
        checkmark_count = result.count("✓")
        self.assertGreaterEqual(checkmark_count, 4)  # At least 4 checkmarks expected

    def test_orchestration_timing(self):
        """Test that orchestration includes cumulative timing from sub-functions."""
        start_time = time.time()
        result = demonstrate_mcp_orchestration()
        end_time = time.time()

        # Should take at least 0.5 seconds due to server startup sleep
        self.assertGreaterEqual(end_time - start_time, 0.45)  # Allow some tolerance

        # Verify result is still valid
        self.assertIsInstance(result, str)
        self.assertIn("MCP server orchestration completed!", result)

    def test_orchestration_complete_workflow(self):
        """Test that orchestration contains all expected workflow components."""
        result = demonstrate_mcp_orchestration()

        # Verify all major workflow components
        expected_components = [
            # Server startup components
            "AlphaPOP MCP Server Demo",
            "Starting AlphaPOP MCP server on port 8080",
            "Available tools: score_batch, variant_analysis, genomic_prediction",
            "✓ MCP server started successfully",

            # Tools listing components
            "Available AlphaPOP MCP Tools:",
            "• score_batch: Batch variant scoring",
            "{'vcf_file': 'string', 'organism': 'string'}",
            "• variant_analysis: Individual variant analysis",
            "{'variant': 'string', 'analysis_type': 'string'}",
            "• genomic_prediction: Genomic effect prediction",
            "{'sequence': 'string', 'model': 'string'}",

            # Completion components
            "MCP server orchestration completed!",
            "✓ All AlphaPOP tools registered and available",
            "✓ MCP interface ready for client connections"
        ]

        for component in expected_components:
            self.assertIn(component, result, f"Missing component: {component}")

    @patch('tools.alphapop_mcp.start_alphapop_server', side_effect=Exception("Server error"))
    def test_orchestration_error_handling_server_startup(self, mock_start):
        """Test error handling when server startup fails."""
        result = demonstrate_mcp_orchestration()

        # Should return error message
        self.assertIsInstance(result, str)
        self.assertIn("Error in MCP orchestration", result)
        self.assertIn("Server error", result)

    @patch('tools.alphapop_mcp.list_alphapop_tools', side_effect=Exception("Tools error"))
    def test_orchestration_error_handling_tools_listing(self, mock_tools):
        """Test error handling when tools listing fails."""
        result = demonstrate_mcp_orchestration()

        # Should return error message
        self.assertIsInstance(result, str)
        self.assertIn("Error in MCP orchestration", result)
        self.assertIn("Tools error", result)

    def test_orchestration_output_consistency(self):
        """Test that multiple calls produce consistent output structure."""
        result1 = demonstrate_mcp_orchestration()
        result2 = demonstrate_mcp_orchestration()

        # Both should be strings with same key components
        self.assertIsInstance(result1, str)
        self.assertIsInstance(result2, str)

        # Key components should be present in both
        key_phrases = [
            "AlphaPOP MCP Server Demo",
            "MCP server orchestration completed!",
            "✓ All AlphaPOP tools registered and available",
            "Available tools: score_batch, variant_analysis, genomic_prediction"
        ]

        for phrase in key_phrases:
            self.assertIn(phrase, result1)
            self.assertIn(phrase, result2)

    def test_orchestration_integration_with_tutorial(self):
        """Test that orchestration matches tutorial expectations."""
        result = demonstrate_mcp_orchestration()

        # Based on tutorial execution, verify all expected elements
        tutorial_expected = [
            "AlphaPOP MCP Server Demo",
            "Starting AlphaPOP MCP server on port 8080",
            "score_batch",
            "variant_analysis",
            "genomic_prediction",
            "MCP server orchestration completed!"
        ]

        for expected in tutorial_expected:
            self.assertIn(expected, result, f"Missing tutorial element: {expected}")

    def test_orchestration_comprehensive_coverage(self):
        """Test comprehensive coverage of the complete workflow."""
        result = demonstrate_mcp_orchestration()

        # Count different types of indicators
        demo_sections = result.count("=")  # Should have multiple separator lines
        checkmarks = result.count("✓")     # Should have multiple success indicators
        tool_bullets = result.count("•")   # Should have tool list bullets

        # Verify adequate coverage
        self.assertGreaterEqual(demo_sections, 60)  # Multiple separator lines
        self.assertGreaterEqual(checkmarks, 4)      # Multiple success indicators
        self.assertGreaterEqual(tool_bullets, 3)    # Three tools listed

        # Verify complete workflow representation
        self.assertIn("AlphaPOP MCP Server Demo", result)
        self.assertIn("Available AlphaPOP MCP Tools:", result)
        self.assertIn("MCP server orchestration completed!", result)


if __name__ == '__main__':
    # Set up test environment
    print("=" * 60)
    print("TESTING: demonstrate_mcp_orchestration() function")
    print("=" * 60)

    # Run tests
    unittest.main(verbosity=2)