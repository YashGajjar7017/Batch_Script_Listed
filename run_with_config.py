#!/usr/bin/env python3
"""
API Testing Runner with Configuration File Support
Load configuration from JSON file and execute API testing
"""

import json
import sys
import argparse
from pathlib import Path
from api_testing_automation import APITester

def load_config(config_file: str) -> dict:
    """Load configuration from JSON file"""
    try:
        with open(config_file, 'r', encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        print(f"❌ Config file not found: {config_file}")
        sys.exit(1)
    except json.JSONDecodeError as e:
        print(f"❌ Invalid JSON in config file: {str(e)}")
        sys.exit(1)

def run_api_testing(config: dict, output_prefix: str = None):
    """Execute API testing based on configuration"""
    
    # Extract configuration
    api_config = config.get("api_config", {})
    auth_config = config.get("authentication", {})
    input_config = config.get("input", {})
    output_config = config.get("output", {})
    
    # Validate required fields
    required_fields = [
        ("base_url", api_config),
        ("username", auth_config),
        ("password", auth_config),
        ("json_file", input_config)
    ]
    
    for field, config_section in required_fields:
        if not config_section.get(field):
            print(f"❌ Missing required field: {field}")
            sys.exit(1)
    
    # Get values
    base_url = api_config.get("base_url")
    login_endpoint = api_config.get("login_endpoint", "/api/login")
    test_endpoint = api_config.get("test_endpoint", "/api/test")
    username = auth_config.get("username")
    password = auth_config.get("password")
    json_file = input_config.get("json_file")
    json_output = output_config.get("json_file")
    csv_output = output_config.get("csv_file")
    
    # Apply output prefix if provided
    if output_prefix:
        if json_output:
            json_output = f"{output_prefix}_{json_output}"
        if csv_output:
            csv_output = f"{output_prefix}_{csv_output}"
    
    print("\n" + "=" * 70)
    print("🚀 API TESTING AUTOMATION - CONFIGURATION BASED")
    print("=" * 70)
    print(f"\n📋 Configuration Details:")
    print(f"   API URL: {base_url}")
    print(f"   Login Endpoint: {login_endpoint}")
    print(f"   Test Endpoint: {test_endpoint}")
    print(f"   Input JSON: {json_file}")
    if json_output:
        print(f"   Output JSON: {json_output}")
    if csv_output:
        print(f"   Output CSV: {csv_output}")
    print()
    
    # Initialize tester
    tester = APITester(
        base_url=base_url,
        login_endpoint=login_endpoint,
        test_endpoint=test_endpoint
    )
    
    # Step 1: Login
    print("Step 1: Authentication")
    print("-" * 70)
    if not tester.login(username, password):
        print("\n❌ Authentication failed!")
        sys.exit(1)
    
    # Step 2: Test JSON array
    print("\nStep 2: Loading and Testing JSON Array")
    print("-" * 70)
    if not tester.test_json_array(json_file):
        print("\n❌ JSON testing failed!")
        sys.exit(1)
    
    # Step 3: Print summary
    print("\nStep 3: Summary")
    print("-" * 70)
    tester.print_summary()
    
    # Step 4: Export results
    print("\nStep 4: Exporting Results")
    print("-" * 70)
    json_path = tester.export_to_json(json_output)
    csv_path = tester.export_to_csv(csv_output)
    
    print("\n" + "=" * 70)
    print("✅ API TESTING COMPLETED SUCCESSFULLY!")
    print("=" * 70)
    
    return {
        "success": True,
        "json_file": json_path,
        "csv_file": csv_path,
        "total_tests": len(tester.results),
        "successful": sum(1 for r in tester.results if r["success"]),
        "failed": sum(1 for r in tester.results if not r["success"])
    }

def main():
    parser = argparse.ArgumentParser(
        description="API Testing Automation with Configuration File",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python run_with_config.py config.json
  python run_with_config.py -c config.json -p prod
  python run_with_config.py --config config_template.json --prefix test_run
        """
    )
    
    parser.add_argument(
        "config",
        nargs="?",
        default="config_template.json",
        help="Configuration JSON file (default: config_template.json)"
    )
    parser.add_argument(
        "-c", "--config",
        dest="config_file",
        help="Configuration JSON file"
    )
    parser.add_argument(
        "-p", "--prefix",
        help="Prefix for output files (e.g., 'prod' -> 'prod_api_test_results.json')"
    )
    
    args = parser.parse_args()
    
    # Get config file path
    config_file = args.config_file or args.config
    
    # Load and run
    config = load_config(config_file)
    result = run_api_testing(config, args.prefix)
    
    print(f"\n📊 Test Results Summary:")
    print(f"   Total: {result['total_tests']}")
    print(f"   ✓ Successful: {result['successful']}")
    print(f"   ✗ Failed: {result['failed']}")
    print(f"\n📁 Output Files:")
    print(f"   - {result['json_file']}")
    print(f"   - {result['csv_file']}")

if __name__ == "__main__":
    main()
