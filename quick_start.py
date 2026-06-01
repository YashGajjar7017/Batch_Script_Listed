#!/usr/bin/env python3
"""
Quick Start Example for API Testing Automation
This script shows how to use the APITester class directly in Python
"""

from api_testing_automation import APITester
import sys
import os

def example_1_basic_usage():
    """Example 1: Basic API testing with auto-generated output files"""
    print("=" * 60)
    print("EXAMPLE 1: Basic API Testing")
    print("=" * 60)
    
    # Configuration
    BASE_URL = "http://192.168.4.1"
    USERNAME = "admin"
    PASSWORD = "password"
    JSON_FILE = "../Params_Check/iot_data.json"
    
    # Initialize tester
    tester = APITester(base_url=BASE_URL)
    
    # Step 1: Login
    if not tester.login(USERNAME, PASSWORD):
        print("❌ Login failed")
        return False
    
    # Step 2: Test JSON array
    if not tester.test_json_array(JSON_FILE):
        print("❌ JSON loading failed")
        return False
    
    # Step 3: Print summary
    tester.print_summary()
    
    # Step 4: Export results
    tester.export_to_json()
    tester.export_to_csv()
    
    return True


def example_2_custom_endpoints():
    """Example 2: Using custom endpoints"""
    print("\n" + "=" * 60)
    print("EXAMPLE 2: Custom Endpoints")
    print("=" * 60)
    
    # Configuration with custom endpoints
    BASE_URL = "http://api.example.com"
    LOGIN_ENDPOINT = "/auth/login"
    TEST_ENDPOINT = "/v1/device/test"
    USERNAME = "user"
    PASSWORD = "pass"
    JSON_FILE = "../Params_Check/iot_data.json"
    
    # Initialize with custom endpoints
    tester = APITester(
        base_url=BASE_URL,
        login_endpoint=LOGIN_ENDPOINT,
        test_endpoint=TEST_ENDPOINT
    )
    
    # Login and test
    if not tester.login(USERNAME, PASSWORD):
        print("❌ Login failed")
        return False
    
    if not tester.test_json_array(JSON_FILE):
        print("❌ JSON loading failed")
        return False
    
    # Custom output file paths
    tester.export_to_json("custom_results.json")
    tester.export_to_csv("custom_results.csv")
    
    return True


def example_3_error_handling():
    """Example 3: Error handling and retries"""
    print("\n" + "=" * 60)
    print("EXAMPLE 3: Error Handling")
    print("=" * 60)
    
    BASE_URL = "http://192.168.4.1"
    USERNAME = "admin"
    PASSWORD = "password"
    JSON_FILE = "../Params_Check/iot_data.json"
    
    tester = APITester(base_url=BASE_URL)
    
    try:
        # Try to login
        if not tester.login(USERNAME, PASSWORD):
            print("⚠️ Login failed - check credentials")
            return False
        
        # Try to load and test
        if not tester.test_json_array(JSON_FILE):
            print("⚠️ JSON file issue - check file path and format")
            return False
        
        # Export with custom names
        json_file = tester.export_to_json("api_results.json")
        csv_file = tester.export_to_csv("api_results.csv")
        
        if json_file and csv_file:
            print(f"\n✅ Success! Files created:")
            print(f"   - {json_file}")
            print(f"   - {csv_file}")
            return True
        
    except Exception as e:
        print(f"❌ Unexpected error: {str(e)}")
        return False
    
    return False


if __name__ == "__main__":
    print("\n🚀 API Testing Automation - Quick Start Examples\n")
    
    # Choose example to run
    if len(sys.argv) > 1:
        example_num = sys.argv[1]
        
        if example_num == "1":
            success = example_1_basic_usage()
        elif example_num == "2":
            success = example_2_custom_endpoints()
        elif example_num == "3":
            success = example_3_error_handling()
        else:
            print(f"Unknown example: {example_num}")
            print("Usage: python quick_start.py [1|2|3]")
            sys.exit(1)
    else:
        print("Usage: python quick_start.py [EXAMPLE_NUM]")
        print("\nAvailable Examples:")
        print("  1 - Basic API testing with auto-generated output")
        print("  2 - Using custom endpoints")
        print("  3 - Error handling and custom paths")
        print("\nExample:")
        print("  python quick_start.py 1")
        sys.exit(0)
    
    if success:
        print("\n✅ Example completed successfully!")
        sys.exit(0)
    else:
        print("\n❌ Example failed!")
        sys.exit(1)
