"""
Test file for configure_scoring tool from score_batch.py

This test validates the configure_scoring function which configures AlphaGenome
scoring parameters for batch variant analysis using the exact tutorial configuration.
"""

import sys
import os
import unittest

# Add src to path for imports
sys.path.insert(0, '/Users/speed/Downloads/Paper2Agent/TinyMusician_Agent/src')

# Import the function directly to avoid MCP server initialization
import importlib.util
spec = importlib.util.spec_from_file_location("score_batch",
    "/Users/speed/Downloads/Paper2Agent/TinyMusician_Agent/src/tools/score_batch.py")
score_batch_module = importlib.util.module_from_spec(spec)

# Mock MCP imports to avoid server initialization
import types

def mock_tool_decorator():
    """Mock decorator for @tool() that just returns the function unchanged"""
    def decorator(func):
        return func
    return decorator

class MockServer:
    def __init__(self, name=None):
        self.name = name

    def tool(self):
        return mock_tool_decorator()

mcp_mock = types.ModuleType('mcp')
mcp_mock.server = types.ModuleType('server')
mcp_mock.server.stdio = types.ModuleType('stdio')
mcp_mock.server.stdio.Server = MockServer
mcp_mock.types = types.ModuleType('types')

sys.modules['mcp'] = mcp_mock
sys.modules['mcp.server'] = mcp_mock.server
sys.modules['mcp.server.stdio'] = mcp_mock.server.stdio
sys.modules['mcp.types'] = mcp_mock.types

# Load the module
spec.loader.exec_module(score_batch_module)

# Get the function
configure_scoring = score_batch_module.configure_scoring


class TestConfigureScoring(unittest.TestCase):
    """Test cases for configure_scoring function"""

    def setUp(self):
        """Set up test environment"""
        # Expected configuration from tutorial
        self.expected_organism = 'human'
        self.expected_sequence_length = '1MB'
        self.expected_scorers = [
            'rna_seq', 'cage', 'procap', 'atac', 'dnase',
            'chip_histone', 'chip_tf', 'polyadenylation',
            'splice_sites', 'splice_site_usage', 'splice_junctions'
        ]

    def test_configure_scoring_basic_functionality(self):
        """Test basic functionality of configure_scoring"""
        result = configure_scoring()

        # Should return string
        self.assertIsInstance(result, str)

        # Should not be empty
        self.assertGreater(len(result), 0)

        # Should not contain error
        self.assertNotIn("Error", result)

    def test_configure_scoring_contains_expected_config(self):
        """Test that result contains expected configuration from tutorial"""
        result = configure_scoring()

        # Should contain configuration title
        self.assertIn("Scoring configuration", result)

        # Should contain organism configuration
        self.assertIn("organism: human", result)

        # Should contain sequence length
        self.assertIn("sequence_length: 1MB", result)

        # Should contain scorers section
        self.assertIn("scorers:", result)

    def test_configure_scoring_exact_tutorial_organism(self):
        """Test that organism matches exact tutorial specification"""
        result = configure_scoring()

        # Should specify human organism
        self.assertIn("organism: human", result)

        # Should not contain other organisms as organism values
        self.assertNotIn("organism: mouse", result)
        self.assertNotIn("organism: rat", result)

    def test_configure_scoring_exact_tutorial_sequence_length(self):
        """Test that sequence length matches exact tutorial specification"""
        result = configure_scoring()

        # Should contain 1MB sequence length
        self.assertIn("1MB", result)

    def test_configure_scoring_all_tutorial_scorers(self):
        """Test that all tutorial scorers are present"""
        result = configure_scoring()

        # Test each expected scorer from tutorial
        for scorer in self.expected_scorers:
            self.assertIn(scorer, result)

        # Specific important scorers from tutorial
        critical_scorers = ['rna_seq', 'cage', 'procap', 'atac', 'dnase']
        for scorer in critical_scorers:
            self.assertIn(scorer, result)

    def test_configure_scoring_scientific_accuracy(self):
        """Test that configuration includes scientifically relevant scorers"""
        result = configure_scoring()

        # RNA expression scorers
        self.assertIn("rna_seq", result)

        # Transcription start site scorers
        self.assertIn("cage", result)
        self.assertIn("procap", result)

        # Chromatin accessibility scorers
        self.assertIn("atac", result)
        self.assertIn("dnase", result)

        # Epigenetic modification scorers
        self.assertIn("chip_histone", result)
        self.assertIn("chip_tf", result)

        # RNA processing scorers
        self.assertIn("polyadenylation", result)
        self.assertIn("splice_sites", result)
        self.assertIn("splice_site_usage", result)
        self.assertIn("splice_junctions", result)

    def test_configure_scoring_format_structure(self):
        """Test that output is properly formatted"""
        result = configure_scoring()

        # Should contain proper configuration format
        lines = result.split('\n')
        self.assertGreater(len(lines), 3)  # At least header + 3 config items

        # Should have proper indentation for config items
        config_lines = [line for line in lines if ':' in line and line.strip()]
        self.assertGreater(len(config_lines), 2)

    def test_configure_scoring_consistency(self):
        """Test that function returns consistent results across multiple calls"""
        result1 = configure_scoring()
        result2 = configure_scoring()

        # Results should be identical
        self.assertEqual(result1, result2)

    def test_configure_scoring_completeness(self):
        """Test that configuration is complete for genomic analysis"""
        result = configure_scoring()

        # Should contain all 11 expected scorers from tutorial
        scorer_count = 0
        for scorer in self.expected_scorers:
            if scorer in result:
                scorer_count += 1

        self.assertEqual(scorer_count, 11)

    def test_configure_scoring_error_handling(self):
        """Test error handling capabilities"""
        # Function should not raise exceptions
        try:
            result = configure_scoring()
            # If result contains error, it should be properly formatted
            if "Error" in result:
                self.assertIn("Error configuring scoring:", result)
        except Exception as e:
            self.fail(f"configure_scoring() raised an exception: {e}")


if __name__ == '__main__':
    # Set up logging to capture test output
    import logging
    logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

    print("="*60)
    print("TESTING TOOL 2: configure_scoring")
    print("="*60)

    # Run tests
    unittest.main(verbosity=2, exit=False)

    print("\n" + "="*60)
    print("TOOL 2 TEST COMPLETED")
    print("="*60)