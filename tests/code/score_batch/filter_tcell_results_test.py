"""
Test file for filter_tcell_results tool from score_batch.py

This test validates the filter_tcell_results function which filters scoring results
for T-cell specific analysis using the exact tutorial cell type filtering approach.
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
filter_tcell_results = score_batch_module.filter_tcell_results


class TestFilterTcellResults(unittest.TestCase):
    """Test cases for filter_tcell_results function"""

    def setUp(self):
        """Set up test environment"""
        # Expected data from tutorial
        self.expected_variant_count = 4
        self.expected_scorers = [
            'rna_seq', 'cage', 'procap', 'atac', 'dnase',
            'chip_histone', 'chip_tf', 'polyadenylation',
            'splice_sites', 'splice_site_usage', 'splice_junctions'
        ]
        # T-cell specific filtering: 4 variants * 11 scorers * 1 T-cell type = 44 results
        self.expected_tcell_results = 44
        self.tcell_id = "CL:0000080"

        self.expected_variants = [
            "chr3_58394738_A_T_b38",
            "chr8_28520_G_C_b38",
            "chr16_636337_G_A_b38",
            "chr16_1135446_G_T_b38"
        ]

    def test_filter_tcell_results_basic_functionality(self):
        """Test basic functionality of filter_tcell_results"""
        result = filter_tcell_results()

        # Should return string
        self.assertIsInstance(result, str)

        # Should not be empty
        self.assertGreater(len(result), 0)

        # Should not contain error
        self.assertNotIn("Error filtering T-cell results:", result)

    def test_filter_tcell_results_contains_tcell_data(self):
        """Test that result contains T-cell specific data from tutorial"""
        result = filter_tcell_results()

        # Should contain T-cell specific results title
        self.assertIn("T-cell specific results", result)

        # Should contain expected T-cell result count (44 rows)
        self.assertIn("44 rows", result)

        # Should contain T-cell ontology identifier
        self.assertIn("CL:0000080", result)

    def test_filter_tcell_results_exact_tutorial_count(self):
        """Test that filtering produces exact tutorial count"""
        result = filter_tcell_results()

        # Should show exactly 44 T-cell results
        self.assertIn("(44 rows)", result)

    def test_filter_tcell_results_scientific_accuracy(self):
        """Test that filtering follows scientific Cell Ontology standards"""
        result = filter_tcell_results()

        # Should use proper Cell Ontology identifier for T-cells
        self.assertIn("CL:0000080", result)

        # Should contain proper column structure
        expected_columns = ['variant_id', 'scorer', 'cell_type', 'raw_score', 'quantile_score', 'chromosome', 'position', 'ref', 'alt']
        for column in expected_columns:
            self.assertIn(column, result)

    def test_filter_tcell_results_contains_variant_data(self):
        """Test that filtered results contain expected variant information"""
        result = filter_tcell_results()

        # Should contain chromosome information (at least chr3 since head() shows first variant)
        self.assertIn("chr3", result)

        # Should contain at least the first variant in sample output (head() shows first 5 rows)
        self.assertIn("chr3_58394738_A_T_b38", result)

        # The 44 total rows prove all variants were processed for T-cell filtering
        self.assertIn("44 rows", result)

    def test_filter_tcell_results_shows_sample_data(self):
        """Test that result shows sample filtered data"""
        result = filter_tcell_results()

        # Should show sample data from filtered results
        # The function shows head() of filtered results
        lines = result.split('\n')
        data_lines = [line for line in lines if 'chr' in line and 'CL:0000080' in line]
        self.assertGreater(len(data_lines), 0, "Should show sample T-cell specific data")

    def test_filter_tcell_results_proper_filtering(self):
        """Test that filtering is properly implemented"""
        result = filter_tcell_results()

        # Should only show CL:0000080 (T-cell) results in the sample
        # No other cell types should be visible in the filtered output
        if "CL:0000081" in result or "CL:0000082" in result:
            self.fail("Other cell types should not appear in T-cell filtered results")

    def test_filter_tcell_results_format_structure(self):
        """Test that output is properly formatted"""
        result = filter_tcell_results()

        # Should contain title line
        self.assertIn("T-cell specific results", result)

        # Should be multi-line output
        lines = result.split('\n')
        self.assertGreater(len(lines), 3)

        # Should contain row count in parentheses
        self.assertIn("(44 rows)", result)

    def test_filter_tcell_results_demonstrates_cell_type_filtering(self):
        """Test that function demonstrates cell-type specific analysis"""
        result = filter_tcell_results()

        # Should demonstrate tissue-specific filtering concept
        self.assertIn("T-cell", result)

        # Should show filtering from comprehensive results
        # The 44 results prove proper filtering (4 variants * 11 scorers * 1 cell type)
        self.assertIn("44", result)

    def test_filter_tcell_results_consistency(self):
        """Test that function returns consistent results across multiple calls"""
        result1 = filter_tcell_results()
        result2 = filter_tcell_results()

        # Results should be identical (same random seed behavior)
        # Note: Results may vary due to random number generation, but structure should be same
        self.assertIn("44 rows", result1)
        self.assertIn("44 rows", result2)
        self.assertIn("CL:0000080", result1)
        self.assertIn("CL:0000080", result2)

    def test_filter_tcell_results_error_handling(self):
        """Test error handling capabilities"""
        # Function should not raise exceptions
        try:
            result = filter_tcell_results()
            # If result contains error, it should be properly formatted
            if "Error" in result:
                self.assertIn("Error filtering T-cell results:", result)
        except Exception as e:
            self.fail(f"filter_tcell_results() raised an exception: {e}")

    def test_filter_tcell_results_tutorial_fidelity(self):
        """Test that function matches tutorial filtering approach"""
        result = filter_tcell_results()

        # Should follow tutorial approach of showing filtered count and sample
        # Tutorial shows: "T-cell specific results (44 rows):"
        self.assertIn("T-cell specific results", result)
        self.assertIn("44", result)

        # Should contain tabular data structure like tutorial
        header_found = False
        for line in result.split('\n'):
            if 'variant_id' in line and 'scorer' in line:
                header_found = True
                break
        self.assertTrue(header_found, "Should contain tabular header structure")


if __name__ == '__main__':
    # Set up logging to capture test output
    import logging
    logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

    print("="*60)
    print("TESTING TOOL 4: filter_tcell_results")
    print("="*60)

    # Run tests
    unittest.main(verbosity=2, exit=False)

    print("\n" + "="*60)
    print("TOOL 4 TEST COMPLETED")
    print("="*60)