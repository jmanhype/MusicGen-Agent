"""
Test file for load_vcf_variants tool from score_batch.py

This test validates the load_vcf_variants function which loads example VCF variant data
for batch scoring demonstration using the exact tutorial data and parameters.
"""

import sys
import os
import unittest
from io import StringIO
import pandas as pd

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
load_vcf_variants = score_batch_module.load_vcf_variants


class TestLoadVcfVariants(unittest.TestCase):
    """Test cases for load_vcf_variants function"""

    def setUp(self):
        """Set up test environment"""
        # Expected VCF data from tutorial
        self.expected_vcf_data = """variant_id	CHROM	POS	REF	ALT
chr3_58394738_A_T_b38	chr3	58394738	A	T
chr8_28520_G_C_b38	chr8	28520	G	C
chr16_636337_G_A_b38	chr16	636337	G	A
chr16_1135446_G_T_b38	chr16	1135446	G	T"""

        # Parse expected data
        self.expected_df = pd.read_csv(StringIO(self.expected_vcf_data), sep='\t')
        self.expected_variant_count = 4

    def test_load_vcf_variants_basic_functionality(self):
        """Test basic functionality of load_vcf_variants"""
        result = load_vcf_variants()

        # Should return string
        self.assertIsInstance(result, str)

        # Should not be empty
        self.assertGreater(len(result), 0)

        # Should not contain error
        self.assertNotIn("Error", result)

    def test_load_vcf_variants_contains_expected_data(self):
        """Test that result contains expected VCF data from tutorial"""
        result = load_vcf_variants()

        # Should contain variant count message
        self.assertIn("Loaded 4 variants", result)

        # Should contain all expected variant IDs
        for _, row in self.expected_df.iterrows():
            variant_id = row['variant_id']
            self.assertIn(variant_id, result)

        # Should contain chromosome information
        self.assertIn("chr3", result)
        self.assertIn("chr8", result)
        self.assertIn("chr16", result)

    def test_load_vcf_variants_exact_tutorial_structure(self):
        """Test that the function matches exact tutorial data structure"""
        result = load_vcf_variants()

        # Expected variant data from tutorial
        expected_variants = [
            "chr3_58394738_A_T_b38",
            "chr8_28520_G_C_b38",
            "chr16_636337_G_A_b38",
            "chr16_1135446_G_T_b38"
        ]

        for variant in expected_variants:
            self.assertIn(variant, result)

        # Should contain column headers
        self.assertIn("variant_id", result)
        self.assertIn("CHROM", result)
        self.assertIn("POS", result)
        self.assertIn("REF", result)
        self.assertIn("ALT", result)

    def test_load_vcf_variants_scientific_format(self):
        """Test that output follows scientific VCF format standards"""
        result = load_vcf_variants()

        # Should contain b38 genome build references
        self.assertIn("b38", result)

        # Should contain proper chromosome notation
        self.assertIn("chr3\t", result.replace(" ", "\t"))
        self.assertIn("chr8\t", result.replace(" ", "\t"))
        self.assertIn("chr16\t", result.replace(" ", "\t"))

        # Should contain position information
        self.assertIn("58394738", result)
        self.assertIn("28520", result)
        self.assertIn("636337", result)
        self.assertIn("1135446", result)

    def test_load_vcf_variants_output_format(self):
        """Test that output is properly formatted as per tutorial"""
        result = load_vcf_variants()

        # Should start with count message
        self.assertTrue(result.startswith("Loaded"))

        # Should contain the variant count
        self.assertIn("4", result)

        # Should be multi-line output
        lines = result.split('\n')
        self.assertGreater(len(lines), 1)

    def test_load_vcf_variants_consistency(self):
        """Test that function returns consistent results across multiple calls"""
        result1 = load_vcf_variants()
        result2 = load_vcf_variants()

        # Results should be identical
        self.assertEqual(result1, result2)

    def test_load_vcf_variants_error_handling(self):
        """Test error handling capabilities"""
        # Function should not raise exceptions
        try:
            result = load_vcf_variants()
            # If result contains error, it should be properly formatted
            if "Error" in result:
                self.assertIn("Error loading VCF variants:", result)
        except Exception as e:
            self.fail(f"load_vcf_variants() raised an exception: {e}")


if __name__ == '__main__':
    # Set up logging to capture test output
    import logging
    logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

    print("="*60)
    print("TESTING TOOL 1: load_vcf_variants")
    print("="*60)

    # Run tests
    unittest.main(verbosity=2, exit=False)

    print("\n" + "="*60)
    print("TOOL 1 TEST COMPLETED")
    print("="*60)