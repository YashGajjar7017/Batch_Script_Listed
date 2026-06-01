#!/usr/bin/env python3
"""
Automated API Testing Script
- Logs in via /api/login to get authentication token
- Tests custom API endpoint with JSON payload from iot_data.json
- Sends each parameter one by one
- Collects response status and exports results to both CSV and JSON formats
"""

import requests
import json
import csv
from pathlib import Path
from datetime import datetime
from typing import Dict, Any, List, Optional
import argparse
import sys
import os

def load_config(config_path="config.json"):
    """Load configuration from JSON file, create from template if missing. Fall back to hard-coded."""
    template_path = "config_template.json"
    
    try:
        if os.path.exists(config_path):
            with open(config_path, 'r', encoding='utf-8') as f:
                config = json.load(f)
            print(f"✓ Loaded config from {config_path}")
            return config
        
        print(f"⚠ No {config_path} found. Checking template...")
        if os.path.exists(template_path):
            import shutil
            shutil.copy2(template_path, config_path)
            with open(config_path, 'r', encoding='utf-8') as f:
                config = json.load(f)
            print(f"✓ Created {config_path} from template.")
            return config
        else:
            print(f"⚠ No {template_path}. Using hard-coded defaults.")
            return {
                "api_config": {"base_url": "http://192.168.4.1", "login_endpoint": "/api/login", "test_endpoint": "/api/test"},
                "authentication": {"username": "admin", "password": "password"},
                "input": {"json_file": "iot_data.json"}
            }
    except Exception as e:
        print(f"✗ Config error: {e}. Using hard-coded defaults.")
        return {
            "api_config": {"base_url": "http://192.168.4.1", "login_endpoint": "/api/login", "test_endpoint": "/api/test"},
            "authentication": {"username": "admin", "password": "password"},
            "input": {"json_file": "iot_data.json"}
        }

class APITester:
    def __init__(self, base_url: str, login_endpoint: str = "/api/login", test_endpoint: str = "/api/test"):
        """Initialize API Tester with base URL and endpoints"""
        self.base_url = base_url
        self.login_endpoint = login_endpoint
        self.test_endpoint = test_endpoint
        self.token = None
        self.headers = {"Content-Type": "application/json"}
        self.results = []
        
    def login(self, username: str, password: str) -> bool:
        """
        Authenticate and get token from /api/login endpoint
        
        Args:
            username: Login username
            password: Login password
            
        Returns:
            bool: True if login successful, False otherwise
        """
        try:
            login_url = f"{self.base_url}{self.login_endpoint}"
            login_payload = {
                "username": username,
                "password": password
            }
            
            print(f"🔐 Attempting login at: {login_url}")
            response = requests.post(login_url, json=login_payload, headers=self.headers, timeout=10)
            
            if response.status_code == 200:
                response_data = response.json()
                # Token could be at different locations depending on API design
                self.token = response_data.get("token") or response_data.get("access_token") or response_data.get("data", {}).get("token")
                
                if self.token:
                    print(f"✓ Login successful. Token obtained: {self.token[:20]}...")
                    self.headers["Authorization"] = f"Bearer {self.token}"
                    return True
                else:
                    print(f"✗ Login failed: No token in response")
                    print(f"Response: {response_data}")
                    return False
            else:
                print(f"✗ Login failed with status {response.status_code}: {response.text}")
                return False
                
        except Exception as e:
            print(f"✗ Login error: {str(e)}")
            return False
    
    def test_api_with_payload(self, payload: Dict[str, Any], index: int = 0) -> Dict[str, Any]:
        """
        Send a single payload to the test API endpoint and collect response
        
        Args:
            payload: JSON payload to send
            index: Index for tracking purposes
            
        Returns:
            dict: Result containing request/response data and status
        """
        try:
            test_url = f"{self.base_url}{self.test_endpoint}"
            
            print(f"\n📤 Testing payload {index + 1}...")
            print(f"   URL: {test_url}")
            print(f"   Payload: {json.dumps(payload, indent=2)[:100]}...")
            
            response = requests.post(
                test_url,
                json=payload,
                headers=self.headers,
                timeout=15
            )
            
            result = {
                "index": index + 1,
                "uuid_name": payload.get("UUID Name", "N/A"),
                "request_id": payload.get("requestID", "N/A"),
                "status_code": response.status_code,
                "status_text": response.reason,
                "success": response.status_code in [200, 201, 202, 204],
                "response_time_ms": response.elapsed.total_seconds() * 1000,
                "response_body": response.text[:500],  # First 500 chars
                "timestamp": datetime.now().isoformat(),
                "error": None
            }
            
            # Try to parse JSON response
            try:
                response_json = response.json()
                result["response_json"] = json.dumps(response_json)[:500]
            except:
                pass
            
            if result["success"]:
                print(f"   ✓ Status: {result['status_code']} - SUCCESS")
            else:
                print(f"   ✗ Status: {result['status_code']} - FAILED")
                
            self.results.append(result)
            return result
            
        except requests.Timeout:
            result = {
                "index": index + 1,
                "uuid_name": payload.get("UUID Name", "N/A"),
                "request_id": payload.get("requestID", "N/A"),
                "status_code": 0,
                "status_text": "Timeout",
                "success": False,
                "response_time_ms": 15000,
                "response_body": "Request timeout after 15 seconds",
                "timestamp": datetime.now().isoformat(),
                "error": "Timeout"
            }
            print(f"   ✗ Timeout: Request took too long")
            self.results.append(result)
            return result
            
        except Exception as e:
            result = {
                "index": index + 1,
                "uuid_name": payload.get("UUID Name", "N/A"),
                "request_id": payload.get("requestID", "N/A"),
                "status_code": 0,
                "status_text": "Error",
                "success": False,
                "response_time_ms": 0,
                "response_body": "",
                "timestamp": datetime.now().isoformat(),
                "error": str(e)
            }
            print(f"   ✗ Error: {str(e)}")
            self.results.append(result)
            return result
    
    def test_json_array(self, json_file: str) -> bool:
        """
        Load JSON array from file and test each item sequentially
        
        Args:
            json_file: Path to JSON file containing array of payloads
            
        Returns:
            bool: True if all tests completed, False on critical error
        """
        try:
            print(f"\n📂 Loading JSON file: {json_file}")
            
            with open(json_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            if not isinstance(data, list):
                print(f"✗ JSON file must contain an array/list, got {type(data)}")
                return False
            
            print(f"✓ Loaded {len(data)} items from JSON array")
            print(f"\n{'='*60}")
            print(f"🚀 Starting API testing for {len(data)} payloads...")
            print(f"{'='*60}")
            
            for index, payload in enumerate(data):
                self.test_api_with_payload(payload, index)
            
            print(f"\n{'='*60}")
            print(f"✓ Testing completed for all {len(data)} payloads")
            print(f"{'='*60}")
            return True
            
        except FileNotFoundError:
            print(f"✗ JSON file not found: {json_file}")
            return False
        except json.JSONDecodeError as e:
            print(f"✗ Invalid JSON file: {str(e)}")
            return False
        except Exception as e:
            print(f"✗ Error reading JSON file: {str(e)}")
            return False
    
    def export_to_json(self, output_file: Optional[str] = None) -> str:
        """
        Export all results to JSON file
        
        Args:
            output_file: Output file path (auto-generated if not provided)
            
        Returns:
            str: Path to exported file
        """
        if not self.results:
            print("✗ No results to export")
            return None
        
        if not output_file:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_file = f"api_test_results_{timestamp}.json"
        
        Path(output_file).parent.mkdir(parents=True, exist_ok=True)
        
        export_data = {
            "test_summary": {
                "total_tests": len(self.results),
                "successful": sum(1 for r in self.results if r["success"]),
                "failed": sum(1 for r in self.results if not r["success"]),
                "success_rate": f"{(sum(1 for r in self.results if r['success']) / len(self.results) * 100):.2f}%",
                "timestamp": datetime.now().isoformat()
            },
            "results": self.results
        }
        
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(export_data, f, indent=2, ensure_ascii=False)
        
        print(f"\n✓ Results exported to JSON: {output_file}")
        return output_file
    
    def export_to_csv(self, output_file: Optional[str] = None) -> str:
        """
        Export all results to CSV file
        
        Args:
            output_file: Output file path (auto-generated if not provided)
            
        Returns:
            str: Path to exported file
        """
        if not self.results:
            print("✗ No results to export")
            return None
        
        if not output_file:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_file = f"api_test_results_{timestamp}.csv"
        
        Path(output_file).parent.mkdir(parents=True, exist_ok=True)
        
        # Define CSV columns
        fieldnames = [
            "index",
            "uuid_name",
            "request_id",
            "status_code",
            "status_text",
            "success",
            "response_time_ms",
            "error",
            "timestamp"
        ]
        
        with open(output_file, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            
            for result in self.results:
                row = {
                    "index": result["index"],
                    "uuid_name": result["uuid_name"],
                    "request_id": result["request_id"],
                    "status_code": result["status_code"],
                    "status_text": result["status_text"],
                    "success": result["success"],
                    "response_time_ms": f"{result['response_time_ms']:.2f}",
                    "error": result.get("error", ""),
                    "timestamp": result["timestamp"]
                }
                writer.writerow(row)
        
        print(f"✓ Results exported to CSV: {output_file}")
        return output_file
    
    def print_summary(self):
        """Print summary statistics of all tests"""
        if not self.results:
            print("No results to summarize")
            return
        
        successful = sum(1 for r in self.results if r["success"])
        failed = len(self.results) - successful
        avg_response_time = sum(r["response_time_ms"] for r in self.results) / len(self.results)
        
        print(f"\n{'='*60}")
        print(f"📊 TEST SUMMARY")
        print(f"{'='*60}")
        print(f"Total Tests: {len(self.results)}")
        print(f"✓ Successful: {successful}")
        print(f"✗ Failed: {failed}")
        print(f"Success Rate: {(successful/len(self.results)*100):.2f}%")
        print(f"Average Response Time: {avg_response_time:.2f}ms")
        print(f"{'='*60}\n")


def main():
    # Load config defaults
    config = load_config()
    
    parser = argparse.ArgumentParser(
        description="Automated API Testing with Authentication (Config defaults available)",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Zero-args mode: Uses config.json defaults!
  python api_testing_automation.py

CLI override examples:
  python api_testing_automation.py -u http://192.168.4.1 -j iot_data.json -un admin -pw password
  python api_testing_automation.py --url http://api.example.com --json-file data.json --username user --password pass
  python api_testing_automation.py --config my_config.json
        """
    )
    
    parser.add_argument(
        "-u", "--url",
        default=config["api_config"]["base_url"],
        help=f"Base URL (default: {config['api_config']['base_url']})"
    )
    parser.add_argument(
        "-j", "--json-file",
        default=config["input"]["json_file"],
        help=f"JSON file (default: {config['input']['json_file']})"
    )
    parser.add_argument(
        "-un", "--username",
        default=config["authentication"]["username"],
        help=f"Username (default: {config['authentication']['username']})"
    )
    parser.add_argument(
        "-pw", "--password",
        default=config["authentication"]["password"],
        help="Password (default: from config)"
    )
    parser.add_argument(
        "-le", "--login-endpoint",
        default=config["api_config"].get("login_endpoint", "/api/login"),
        help="Login endpoint"
    )
    parser.add_argument(
        "-te", "--test-endpoint",
        default=config["api_config"].get("test_endpoint", "/api/test"),
        help="Test endpoint"
    )
    parser.add_argument(
        "-oj", "--output-json",
        help="Output JSON path"
    )
    parser.add_argument(
        "-oc", "--output-csv",
        help="Output CSV path"
    )
    parser.add_argument(
        "--config",
        default="config.json",
        help="Config file path (default: config.json)"
    )
    
    args = parser.parse_args()
    
    if len(sys.argv) == 1:
        print(f"ℹ️ Using defaults from {args.config}:")
        print(f"   URL: {args.url}")
        print(f"   JSON: {args.json_file}")
        print(f"   User: {args.username}")
        print(f"   Login: {args.login_endpoint}")
        print()
    
    # Initialize API Tester
    tester = APITester(
        base_url=args.url,
        login_endpoint=args.login_endpoint,
        test_endpoint=args.test_endpoint
    )
    
    # Step 1: Login
    if not tester.login(args.username, args.password):
        print("\n✗ Authentication failed. Exiting.")
        sys.exit(1)
    
    # Step 2: Load and test JSON array
    if not tester.test_json_array(args.json_file):
        print("\n✗ Failed to load/test JSON array. Exiting.")
        sys.exit(1)
    
    # Step 3: Print summary
    tester.print_summary()
    
    # Step 4: Export results
    tester.export_to_json(args.output_json)
    tester.export_to_csv(args.output_csv)
    
    print("\n✓ API testing automation completed successfully!")


if __name__ == "__main__":
    main()
