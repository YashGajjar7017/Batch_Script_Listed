"""
Quick Setup: POST Custom Parameters & Verify with GET
This script demonstrates the exact workflow you need:
1. POST custom parameters to the server
2. GET and verify the parameters were set correctly
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from FetchDataWithParams import IoTDataFetcher
import json


def main():
    """Main execution: Set parameters and verify"""
    
    # Initialize the fetcher
    # It will automatically find links.json, certificate.pem from parent directory
    fetcher = IoTDataFetcher(
        username='admin',
        password='admin',
        verify_ssl=True  # Enable SSL certificate verification
    )
    
    print("\n" + "="*80)
    print("IoT PARAMETER SETTER & VERIFIER")
    print("="*80)
    
    # Step 1: Show available endpoints
    print("\nAvailable endpoints:")
    endpoints = fetcher.get_available_endpoints()
    if not endpoints:
        print("✗ No endpoints found! Check if links.json exists and is readable.")
        return
    
    for i, endpoint in enumerate(endpoints, 1):
        print(f"  {i}. {endpoint}")
    
    # Step 2: Define custom parameters to set
    print("\n" + "="*80)
    print("Setting Custom Parameters...")
    print("="*80)
    
    custom_parameters = {
        "vdinterval": 5,
        "table": 1,
        "parameters": [
            {
                "tagName": "IS-1-0---ASN_31",
                "requestID": 1,
                "dataType": 1,
                "reg": 70,
                "mf": 1.00,
                "vd": 5,
                "Alarm": "false",
                "High": 0,
                "Low": 0
            }
        ]
    }
    
    print("\nParameter Structure:")
    print(json.dumps(custom_parameters, indent=2))
    
    # Step 3: POST and Verify
    print("\n" + "="*80)
    print("Executing: POST Parameters → GET Verification")
    print("="*80)
    
    results = fetcher.set_and_verify_parameters(
        post_endpoint='Set Parameters',
        get_endpoint='Get Parameters',
        parameters=custom_parameters
    )
    
    # Step 4: Display results
    print("\n" + "="*80)
    print("RESULTS")
    print("="*80)
    
    if results.get('post_response'):
        print("\n✓ POST Response (Parameter Set):")
        print(json.dumps(results['post_response'], indent=2))
    else:
        print("\n✗ POST Request Failed")
    
    if results.get('get_response'):
        print("\n✓ GET Response (Verification):")
        print(json.dumps(results['get_response'], indent=2))
    else:
        print("\n✗ GET Request Failed")
    
    # Step 5: Export results
    print("\n" + "="*80)
    print("Exporting Results...")
    print("="*80)
    
    output_file = fetcher.export_results(
        results,
        fmt='json',
        output_dir='.'
    )
    
    print(f"✓ Results saved to: {output_file}")
    print("\n" + "="*80)
    print("Done!")
    print("="*80)


if __name__ == '__main__':
    try:
        main()
    except Exception as e:
        print(f"\n✗ Error: {e}")
        import traceback
        traceback.print_exc()
