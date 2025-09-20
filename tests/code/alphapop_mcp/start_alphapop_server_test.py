#!/usr/bin/env python3
"""
Test file for start_alphapop_server() function from alphapop_mcp.py

Tests the MCP server startup functionality with proper validation.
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
    from tools.alphapop_mcp import start_alphapop_server
except ImportError as e:
    print(f"Import error: {e}")
    sys.exit(1)


class TestStartAlphapopServer(unittest.TestCase):
    """Test cases for start_alphapop_server function."""

    def test_server_startup_success(self):
        """Test successful server startup with expected output format."""
        result = start_alphapop_server()

        # Verify result is a string
        self.assertIsInstance(result, str)

        # Verify key components are present in output
        self.assertIn("AlphaPOP MCP Server Demo", result)
        self.assertIn("Starting AlphaPOP MCP server on port 8080", result)
        self.assertIn("Available tools: score_batch, variant_analysis, genomic_prediction", result)
        self.assertIn("✓ MCP server started successfully", result)
        self.assertIn("✓ HTTP endpoint: http://localhost:8080", result)

    def test_server_startup_contains_all_tools(self):
        """Test that server startup includes all expected tools."""
        result = start_alphapop_server()

        # Verify all expected tools are mentioned
        expected_tools = ["score_batch", "variant_analysis", "genomic_prediction"]
        for tool in expected_tools:
            self.assertIn(tool, result)

    def test_server_startup_format_structure(self):
        """Test the format structure of server startup output."""
        result = start_alphapop_server()

        # Verify header format
        self.assertIn("=" * 30, result)

        # Verify port specification
        self.assertIn("port 8080", result)

        # Verify success indicators
        self.assertIn("✓", result)

    def test_server_startup_timing(self):
        """Test that server startup includes simulated delay."""
        start_time = time.time()
        result = start_alphapop_server()
        end_time = time.time()

        # Should take at least 0.5 seconds due to sleep in function
        self.assertGreaterEqual(end_time - start_time, 0.4)  # Allow some tolerance

        # Verify result is still valid
        self.assertIsInstance(result, str)
        self.assertIn("MCP server started successfully", result)

    @patch('tools.alphapop_mcp.time.sleep', side_effect=Exception("Mock error"))
    def test_server_startup_error_handling(self, mock_sleep):
        """Test error handling during server startup."""
        result = start_alphapop_server()

        # Should return error message
        self.assertIsInstance(result, str)
        self.assertIn("Error starting AlphaPOP MCP server", result)
        self.assertIn("Mock error", result)

    def test_server_startup_output_consistency(self):
        """Test that multiple calls produce consistent output structure."""
        result1 = start_alphapop_server()
        result2 = start_alphapop_server()

        # Both should be strings with same key components
        self.assertIsInstance(result1, str)
        self.assertIsInstance(result2, str)

        # Key components should be present in both
        key_phrases = [
            "AlphaPOP MCP Server Demo",
            "port 8080",
            "score_batch, variant_analysis, genomic_prediction",
            "MCP server started successfully"
        ]

        for phrase in key_phrases:
            self.assertIn(phrase, result1)
            self.assertIn(phrase, result2)


if __name__ == '__main__':
    # Set up test environment
    print("=" * 60)
    print("TESTING: start_alphapop_server() function")
    print("=" * 60)

    # Run tests
    unittest.main(verbosity=2)