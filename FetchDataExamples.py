"""
Quick Usage Examples for IoT Data Fetcher
Run different scenarios to fetch data with parameters and token auth
"""

from FetchDataWithParams import IoTDataFetcher
import json
import pandas as pd


def example_1_simple_fetch():
    """Example 1: Simple single endpoint fetch"""
    print("\n" + "="*70)
    print("EXAMPLE 1: Simple Endpoint Fetch")
    print("="*70)
    
    fetcher = IoTDataFetcher()
    result = fetcher.fetch_data('Get Parameters')
    
    if result:
        print(json.dumps(result, indent=2))
        fetcher.export_results({'Get Parameters': result}, fmt='json')


def example_2_fetch_with_params():
    """Example 2: Fetch endpoint with custom parameters"""
    print("\n" + "="*70)
    print("EXAMPLE 2: Fetch with Parameters")
    print("="*70)
    
    fetcher = IoTDataFetcher()
    
    # Pass parameters to the endpoint
    custom_params = {
        'table': 1,
        'filter': 'active'  # Example custom param
    }
    
    result = fetcher.fetch_data('Get Parameters', params=custom_params)
    if result:
        print(json.dumps(result, indent=2))


def example_3_batch_fetch():
    """Example 3: Fetch multiple endpoints at once"""
    print("\n" + "="*70)
    print("EXAMPLE 3: Batch Fetch Multiple Endpoints")
    print("="*70)
    
    fetcher = IoTDataFetcher()
    
    endpoints = [
        {'name': 'Login Status (After Login)'},
        {'name': 'Broker Status'},
        {'name': 'Get Parameters'},
        {'name': 'Get Inverter Config (Baseline)'}
    ]
    
    results = fetcher.fetch_multiple_endpoints(endpoints)
    
    # Export all results
    output_file = fetcher.export_results(results, fmt='json', output_dir='.')
    print(f"\nResults saved to: {output_file}")


def example_4_post_with_payload():
    """Example 4: POST request with payload (parameter setting)"""
    print("\n" + "="*70)
    print("EXAMPLE 4: POST with Payload")
    print("="*70)
    
    fetcher = IoTDataFetcher()
    
    # Prepare payload data
    payload = {
        'param1': 'value1',
        'param2': 'value2',
        'timestamp': '2026-04-14T12:00:00'
    }
    
    # Send POST request with parameters
    result = fetcher.fetch_data('Set Parameters', params=payload)
    
    if result:
        print("POST Response:")
        print(json.dumps(result, indent=2))


def example_4b_post_and_verify():
    """Example 4B: POST parameters and verify with GET"""
    print("\n" + "="*70)
    print("EXAMPLE 4B: POST Parameters then Verify with GET")
    print("="*70)
    
    fetcher = IoTDataFetcher()
    
    # Custom parameter structure as per your requirements
    parameters = {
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
    
    # Use the combined POST and verify method
    results = fetcher.set_and_verify_parameters(
        post_endpoint='Set Parameters',
        get_endpoint='Get Parameters',
        parameters=parameters
    )
    
    print("\nResults:")
    print(json.dumps(results, indent=2))
    
    # Export results
    fetcher.export_results(results, fmt='json', output_dir='.')


def example_5_with_ssl():
    """Example 5: Fetch with SSL certificate verification"""
    print("\n" + "="*70)
    print("EXAMPLE 5: Fetch with SSL Certificate")
    print("="*70)
    
    # Initialize with SSL certificate verification
    fetcher = IoTDataFetcher(
        cert_file='certificate.pem',
        verify_ssl=True,  # Enable SSL verification
        base_url="http://192.168.4.1/api/config/parameters"
    )
    
    result = fetcher.fetch_data('Get Parameters')
    if result:
        print("Fetched with SSL verification:")
        print(json.dumps(result, indent=2))


def example_6_custom_timeout():
    """Example 6: Fetch with custom timeout and credentials"""
    print("\n" + "="*70)
    print("EXAMPLE 6: Custom Timeout & Credentials")
    print("="*70)
    
    fetcher = IoTDataFetcher(
        username='admin',
        password='admin',
        timeout=30,  # 30 second timeout
        cert_file='certificate.pem',
        verify_ssl=True
    )
    
    result = fetcher.fetch_data('Get Parameters')
    if result:
        print(json.dumps(result, indent=2))


def example_7_list_endpoints():
    """Example 7: List all available endpoints"""
    print("\n" + "="*70)
    print("EXAMPLE 7: List Available Endpoints")
    print("="*70)
    
    fetcher = IoTDataFetcher()
    endpoints = fetcher.get_available_endpoints()
    
    print(f"\nFound {len(endpoints)} endpoints:\n")
    for i, endpoint in enumerate(endpoints, 1):
        print(f"  {i}. {endpoint}")


def example_8_csv_driven_fetch():
    """Example 8: Read all values from .csv file"""
    print("\n" + "="*70)
    print("EXAMPLE 8: CSV-Driven Parameter Fetch")
    print("="*70)
    
    csv_path = 'iot_data.csv'
    fetcher = IoTDataFetcher()
    
    try:
        df = pd.read_csv(csv_path)
        print(f"Loaded {len(df)} rows from {csv_path}")
        print(df.head())
        
        results = {}
        for idx, row in df.iterrows():
            endpoint = row['endpoint_name']
            params_str = row.get('params_json', '')
            payload_str = row.get('payload_json', '')
            
            params = {}
            if params_str:
                params.update(json.loads(params_str))
            if payload_str:
                params.update(json.loads(payload_str))
            
            print(f"\nFetching {endpoint}...")
            result = fetcher.fetch_data(endpoint, params=params)
            results[endpoint] = result
        
        # Export results
        output_file = fetcher.export_results(results, fmt='json')
        print(f"\nAll CSV-driven results saved to: {output_file}")
        
    except FileNotFoundError:
        print(f"CSV file {csv_path} not found!")
    except json.JSONDecodeError as e:
        print(f"JSON parse error in CSV: {e}")
    except Exception as e:
        print(f"Error: {e}")


# ============================================================================
# MAIN - Choose which example to run
# ============================================================================

if __name__ == '__main__':
    import sys
    
    examples = {
        '1': ('Simple Fetch', example_1_simple_fetch),
        '2': ('Fetch with Parameters', example_2_fetch_with_params),
        '3': ('Batch Fetch', example_3_batch_fetch),
        '4': ('POST with Payload', example_4_post_with_payload),
        '4b': ('POST and Verify GET', example_4b_post_and_verify),
        '5': ('SSL Certificate', example_5_with_ssl),
        '6': ('Custom Timeout', example_6_custom_timeout),
        '7': ('List Endpoints', example_7_list_endpoints),
        '8': ('CSV-Driven Fetch', example_8_csv_driven_fetch),
    }
    
    print("\n" + "="*70)
    print("IoT DATA FETCHER - USAGE EXAMPLES")
    print("="*70)
    print("\nChoose an example to run:")
    for key, (desc, _) in examples.items():
        print(f"  {key}. {desc}")
    print("  0. Run all examples")
    
    choice = input("\nEnter choice (0-8, 4b): ").strip()
    
    if choice == '0':
        # Run all examples
        for _, (_, func) in examples.items():
            try:
                func()
            except Exception as e:
                print(f"Error running example: {e}")
    elif choice in examples:
        examples[choice][1]()
    else:
        print("Invalid choice")
