"""
IoT Data Fetcher with Parameter Passing & Token Authentication
Supports SSL certificate verification and multiple API endpoints
"""

import pandas as pd
import json
import requests
import ssl
import os
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, Optional
import urllib3

# Suppress SSL warnings if needed (optional)
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)


class IoTDataFetcher:
    """Fetch data from IoT server with token authentication and SSL support"""
    
    def __init__(
        self,
        params_file: str = 'links.json',
        cert_file: Optional[str] = 'certificate.pem',
        base_url: str = "http://192.168.4.1",
        username: str = "admin",
        password: str = "admin",
        timeout: int = 10,
        verify_ssl: bool = True
    ):
        """
        Initialize the IoT Data Fetcher
        
        Args:
            params_file: Path to API endpoints JSON
            cert_file: Path to SSL certificate (optional)
            base_url: Base URL of IoT server
            username: Login username
            password: Login password
            timeout: Request timeout in seconds
            verify_ssl: Whether to verify SSL certificates
        """
        self.params_file = self._find_file(params_file)
        self.cert_file = self._find_file(cert_file) if cert_file else None
        self.base_url = base_url
        self.username = username
        self.password = password
        self.timeout = timeout
        self.verify_ssl = verify_ssl if self.cert_file and os.path.exists(self.cert_file) else False
        
        # Load configuration
        self.api_links = self.load_params()
        self.token = None
        self.session = requests.Session()
        
        # Configure SSL if certificate exists
        if self.verify_ssl and self.cert_file and os.path.exists(self.cert_file):
            self.session.verify = self.cert_file
        else:
            self.session.verify = False
    
    def _find_file(self, filename: str) -> Optional[str]:
        """
        Find file in current directory, parent directory, or as absolute path
        
        Args:
            filename: Name or path of file to find
            
        Returns:
            Full path to file or None if not found
        """
        if not filename:
            return None
        
        # If it's an absolute path
        if os.path.isabs(filename) and os.path.exists(filename):
            return filename
        
        # Check current directory
        if os.path.exists(filename):
            return os.path.abspath(filename)
        
        # Check parent directory
        parent_file = os.path.join('..', filename)
        if os.path.exists(parent_file):
            return os.path.abspath(parent_file)
        
        # Check two levels up
        parent_parent_file = os.path.join('..', '..', filename)
        if os.path.exists(parent_parent_file):
            return os.path.abspath(parent_parent_file)
        
        # Return the filename as-is, will fail with proper error message
        return filename
    
    def load_params(self) -> list:
        """Load API endpoints from JSON configuration"""
        try:
            with open(self.params_file, 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            print(f"✗ Error: {self.params_file} not found")
            print(f"  Looking in: {os.path.abspath(self.params_file)}")
            print(f"  Current directory: {os.getcwd()}")
            return []
        except json.JSONDecodeError:
            print(f"✗ Error: Invalid JSON in {self.params_file}")
            return []
    
    def login(self) -> bool:
        """Authenticate and get token from server"""
        try:
            login_url = f"{self.base_url}/api/login"
            payload = {
                "username": self.username,
                "password": self.password
            }
            
            print(f"[LOGIN] Connecting to {login_url}")
            response = self.session.post(
                login_url,
                json=payload,
                timeout=self.timeout
            )
            response.raise_for_status()
            
            data = response.json()
            self.token = data.get("Data", {}).get("token") or data.get("token")
            
            if not self.token:
                print("Error: No token received from login response")
                print(f"Response: {data}")
                return False
            
            print(f"✓ Login successful - Token: {self.token[:20]}...")
            return True
            
        except requests.exceptions.RequestException as e:
            print(f"✗ Login failed: {e}")
            return False
    
    def _get_headers(self) -> Dict[str, str]:
        """Get headers with token authentication"""
        return {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.token}"
        }
    
    def fetch_data(
        self,
        endpoint_name: str,
        params: Optional[Dict[str, Any]] = None
    ) -> Optional[Dict[str, Any]]:
        """
        Fetch data from specific endpoint with parameters
        
        Args:
            endpoint_name: Name of the endpoint from links.json
            params: Optional parameters to pass (query params for GET, body for POST)
            
        Returns:
            Response data or None if failed
        """
        # Ensure we have a token
        if not self.token:
            if not self.login():
                return None
        
        # Find endpoint configuration
        endpoint = None
        for api in self.api_links:
            if api.get('name') == endpoint_name:
                endpoint = api
                break
        
        if not endpoint:
            print(f"Error: Endpoint '{endpoint_name}' not found in {self.params_file}")
            print(f"Available endpoints: {[api.get('name') for api in self.api_links]}")
            return None
        
        try:
            url = endpoint.get('url')
            method = endpoint.get('method', 'GET').upper()
            headers = self._get_headers()
            
            print(f"\n[REQUEST] {method} {url}")
            if params:
                print(f"[PARAMS] {json.dumps(params, indent=2)}")
            
            if method == 'GET':
                response = self.session.get(
                    url,
                    headers=headers,
                    params=params,
                    timeout=self.timeout
                )
            elif method == 'POST':
                response = self.session.post(
                    url,
                    headers=headers,
                    json=params if params else {},
                    timeout=self.timeout
                )
            else:
                print(f"Unsupported HTTP method: {method}")
                return None
            
            response.raise_for_status()
            data = response.json()
            
            print(f"✓ Response status: {response.status_code}")
            return data
            
        except requests.exceptions.RequestException as e:
            print(f"✗ Request failed: {e}")
            return None
        except json.JSONDecodeError:
            print(f"✗ Invalid JSON response")
            return None
    
    def fetch_multiple_endpoints(
        self,
        endpoint_list: list
    ) -> Dict[str, Any]:
        """
        Fetch data from multiple endpoints
        
        Args:
            endpoint_list: List of dicts with 'name' and optional 'params'
                          Example: [
                              {'name': 'Get Parameters'},
                              {'name': 'Set Parameters', 'params': {'key': 'value'}}
                          ]
        
        Returns:
            Dictionary with endpoint names as keys and fetched data as values
        """
        results = {}
        
        for item in endpoint_list:
            endpoint_name = item.get('name')
            params = item.get('params')
            
            print(f"\n--- Fetching: {endpoint_name} ---")
            data = self.fetch_data(endpoint_name, params)
            results[endpoint_name] = data
        
        return results
    
    def set_and_verify_parameters(
        self,
        post_endpoint: str,
        get_endpoint: str,
        parameters: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Set parameters via POST request and verify via GET request
        
        Args:
            post_endpoint: Name of POST endpoint for setting parameters
            get_endpoint: Name of GET endpoint for verifying parameters
            parameters: Dictionary with parameter structure:
                       {
                           'vdinterval': 5,
                           'table': 1,
                           'parameters': [
                               {
                                   'tagName': 'IS-1-0---ASN_31',
                                   'requestID': 1,
                                   'dataType': 1,
                                   'reg': 70,
                                   'mf': 1.00,
                                   'vd': 5,
                                   'Alarm': 'false',
                                   'High': 0,
                                   'Low': 0
                               }
                           ]
                       }
        
        Returns:
            Dictionary with POST response and verification GET response
        """
        results = {}
        
        # Step 1: POST request to set parameters
        print("\n" + "="*70)
        print(f"STEP 1: Setting Parameters via {post_endpoint}")
        print("="*70)
        
        post_response = self.fetch_data(post_endpoint, params=parameters)
        results['post_response'] = post_response
        
        if not post_response:
            print("⚠ POST request failed, skipping verification")
            return results
        
        print("✓ Parameters posted successfully")
        
        # Step 2: GET request to verify parameters were set
        print("\n" + "="*70)
        print(f"STEP 2: Verifying Parameters via {get_endpoint}")
        print("="*70)
        
        get_response = self.fetch_data(get_endpoint)
        results['get_response'] = get_response
        
        print("✓ Parameters verified")
        
        return results
    
    def export_results(
        self,
        results: Dict[str, Any],
        fmt: str = 'json',
        output_dir: str = '.'
    ) -> str:
        """
        Export results to file
        
        Args:
            results: Dictionary of results to export
            fmt: Format - 'json' or 'excel'
            output_dir: Output directory path
            
        Returns:
            Path to exported file
        """
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        
        if fmt == 'json':
            file_path = output_path / f'iot_fetched_data_{timestamp}.json'
            with open(file_path, 'w') as f:
                json.dump(results, f, indent=2, default=str)
            print(f"\n✓ Results exported to: {file_path}")
            
        elif fmt == 'excel':
            file_path = output_path / f'iot_fetched_data_{timestamp}.xlsx'
            with pd.ExcelWriter(file_path) as writer:
                for sheet_name, data in results.items():
                    if isinstance(data, dict):
                        df = pd.DataFrame([data])
                    elif isinstance(data, list):
                        df = pd.DataFrame(data)
                    else:
                        df = pd.DataFrame({'data': [str(data)]})
                    
                    # Sanitize sheet name (max 31 chars, no special chars)
                    sheet = sheet_name[:31].replace('/', '_').replace('\\', '_')
                    df.to_excel(writer, sheet_name=sheet, index=False)
            
            print(f"\n✓ Results exported to: {file_path}")
        
        return str(file_path)
    
    def get_available_endpoints(self) -> list:
        """Get list of all available endpoints"""
        return [api.get('name') for api in self.api_links]


# ============================================================================
# USAGE EXAMPLES
# ============================================================================

if __name__ == '__main__':
    # Initialize fetcher
    fetcher = IoTDataFetcher(
        params_file='links.json',
        cert_file='certificate.pem',
        verify_ssl=True
    )
    
    # Show available endpoints
    print("Available endpoints:")
    for endpoint in fetcher.get_available_endpoints():
        print(f"  - {endpoint}")
    
    # Example 1: Fetch single endpoint
    print("\n" + "="*60)
    print("EXAMPLE 1: Fetch single endpoint")
    print("="*60)
    result = fetcher.fetch_data('Get Parameters')
    if result:
        print(f"Data: {json.dumps(result, indent=2)}")
    
    # Example 2: Fetch with custom parameters
    print("\n" + "="*60)
    print("EXAMPLE 2: Fetch with parameters")
    print("="*60)
    custom_params = {'table': 1}
    result = fetcher.fetch_data('Get Parameters', params=custom_params)
    
    # Example 3: Fetch multiple endpoints
    print("\n" + "="*60)
    print("EXAMPLE 3: Fetch multiple endpoints")
    print("="*60)
    endpoints_to_fetch = [
        {'name': 'Get Parameters'},
        {'name': 'Broker Status'},
        {'name': 'Login Status (After Login)'}
    ]
    
    results = fetcher.fetch_multiple_endpoints(endpoints_to_fetch)
    
    # Export results
    fetcher.export_results(results, fmt='json')
    
    # Optional: Also export to Excel
    # fetcher.export_results(results, fmt='excel')
    
    print("\n" + "="*60)
    print("Done!")
    print("="*60)
