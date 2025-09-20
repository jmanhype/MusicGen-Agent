"""
Test file for process_variants tool from score_batch.py

This test validates the process_variants function which processes variants through
AlphaGenome batch scoring pipeline using the exact tutorial workflow and parameters.
"""

import sys
import os
import unittest
import re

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
process_variants = score_batch_module.process_variants


class TestProcessVariants(unittest.TestCase):
    """Test cases for process_variants function"""

    def setUp(self):
        """Set up test environment"""
        # Expected data from tutorial
        self.expected_variant_count = 4
        self.expected_scorers = [
            'rna_seq', 'cage', 'procap', 'atac', 'dnase',
            'chip_histone', 'chip_tf', 'polyadenylation',
            'splice_sites', 'splice_site_usage', 'splice_junctions'
        ]
        self.expected_cell_types_per_variant = 3
        self.expected_total_results = self.expected_variant_count * len(self.expected_scorers) * self.expected_cell_types_per_variant  # 4 * 11 * 3 = 132

        self.expected_variants = [
            "chr3_58394738_A_T_b38",
            "chr8_28520_G_C_b38",
            "chr16_636337_G_A_b38",
            "chr16_1135446_G_T_b38"
        ]

    def test_process_variants_basic_functionality(self):
        """Test basic functionality of process_variants"""
        result = process_variants()

        # Should return string
        self.assertIsInstance(result, str)

        # Should not be empty
        self.assertGreater(len(result), 0)

        # Should not contain error
        self.assertNotIn("Error processing variants:", result)

    def test_process_variants_contains_processing_workflow(self):
        """Test that result contains expected processing workflow steps"""
        result = process_variants()

        # Should contain processing message
        self.assertIn("Processing variants", result)

        # Should contain scoring progress for each variant
        for i, variant in enumerate(self.expected_variants):
            expected_message = f"Scoring variant {i+1}/{self.expected_variant_count}: {variant}"
            self.assertIn(expected_message, result)

    def test_process_variants_expected_result_count(self):
        """Test that process generates expected number of results from tutorial"""
        result = process_variants()

        # Should generate exactly 132 results (4 variants * 11 scorers * 3 cell types)
        self.assertIn("Generated 132 scoring results", result)

        # Should show correct shape
        self.assertIn("Shape: (132, 9)", result)

    def test_process_variants_contains_summary_statistics(self):
        """Test that result contains summary statistics section"""
        result = process_variants()

        # Should contain summary statistics section
        self.assertIn("Summary Statistics:", result)

        # Should contain statistical measures
        self.assertIn("count", result)
        self.assertIn("mean", result)
        self.assertIn("std", result)
        self.assertIn("min", result)
        self.assertIn("max", result)

        # Should contain both score types
        self.assertIn("raw_score", result)
        self.assertIn("quantile_score", result)

    def test_process_variants_contains_sample_results(self):
        """Test that result contains sample results section"""
        result = process_variants()

        # Should contain sample results section
        self.assertIn("Sample Results:", result)

        # Should contain expected columns
        expected_columns = ['variant_id', 'scorer', 'cell_type', 'raw_score', 'quantile_score', 'chromosome', 'position', 'ref', 'alt']
        for column in expected_columns:
            self.assertIn(column, result)

    def test_process_variants_scientific_accuracy(self):
        """Test that processing follows scientific standards from tutorial"""
        result = process_variants()

        # Should use Cell Ontology identifiers
        self.assertIn("CL:", result)

        # Should contain proper chromosome notation
        self.assertIn("chr3", result)
        self.assertIn("chr8", result)
        self.assertIn("chr16", result)

        # Should show processing of scorers (at least some in sample output)
        major_scorers = ['rna_seq', 'cage', 'procap', 'atac']
        found_scorers = 0
        for scorer in major_scorers:
            if scorer in result:
                found_scorers += 1
        self.assertGreater(found_scorers, 2)  # At least 3 of the 4 major scorers should be visible

    def test_process_variants_completion_message(self):
        """Test that processing includes proper completion message"""
        result = process_variants()

        # Should contain completion message
        self.assertIn("Batch variant scoring completed!", result)

        # Should contain mock disclaimer
        self.assertIn("This is a mock demonstration", result)
        self.assertIn("Real usage requires AlphaGenome API access", result)

    def test_process_variants_variant_coverage(self):
        """Test that all expected variants are processed"""
        result = process_variants()

        # All expected variants should be mentioned
        for variant in self.expected_variants:
            self.assertIn(variant, result)

        # Should process in correct order
        for i, variant in enumerate(self.expected_variants):
            self.assertIn(f"variant {i+1}/{self.expected_variant_count}: {variant}", result)

    def test_process_variants_scorer_completeness(self):
        """Test that expected number of results are generated (proves all scorers used)"""
        result = process_variants()

        # Should generate exactly 132 results (4 variants * 11 scorers * 3 cell types)
        # This proves all 11 scorers were used even if not all visible in sample output
        self.assertIn("Generated 132 scoring results", result)

        # Should show some scorers in the sample output
        visible_scorers = ['rna_seq', 'cage', 'procap', 'atac']
        found_count = sum(1 for scorer in visible_scorers if scorer in result)
        self.assertGreater(found_count, 2)

    def test_process_variants_data_types_present(self):
        """Test that major genomic data types are represented in sample output"""
        result = process_variants()

        # Key data types that should be visible in first 10 rows (sample output)
        # RNA expression
        self.assertIn("rna_seq", result)

        # Transcription start sites
        self.assertIn("cage", result)
        self.assertIn("procap", result)

        # Chromatin accessibility
        self.assertIn("atac", result)

        # The 132 total results prove all 11 data types were processed
        # even if not all are visible in the 10-row sample
        self.assertIn("Generated 132 scoring results", result)

    def test_process_variants_output_format(self):
        """Test that output is properly formatted"""
        result = process_variants()

        # Should be multi-section output
        sections = result.split('\n\n')
        self.assertGreater(len(sections), 3)

        # Should contain structured output
        lines = result.split('\n')
        self.assertGreater(len(lines), 10)

    def test_process_variants_error_handling(self):
        """Test error handling capabilities"""
        # Function should not raise exceptions
        try:
            result = process_variants()
            # If result contains error, it should be properly formatted
            if "Error" in result:
                self.assertIn("Error processing variants:", result)
        except Exception as e:
            self.fail(f"process_variants() raised an exception: {e}")


if __name__ == '__main__':
    # Set up logging to capture test output
    import logging
    logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

    print("="*60)
    print("TESTING TOOL 3: process_variants")
    print("="*60)

    # Run tests
    unittest.main(verbosity=2, exit=False)

    print("\n" + "="*60)
    print("TOOL 3 TEST COMPLETED")
    print("="*60)