import pandas as pd
import json
import requests
from datetime import datetime
import os
from pathlib import Path
import paho.mqtt.client as mqtt
import ssl
import time

class IoTDataHandler:
    def __init__(self, params_file='links.json', cert_file='certificate.pem', csv_path='iot_data.csv'):
        self.params_file = params_file
        self.cert_file = cert_file
        self.csv_path = csv_path
        self.base_url = "http://192.168.4.1"
        self.timeout = 10
        
        # Load params
        self.api_links = self.load_params()
        self.cert_content = self.load_cert()
        self.token = None

    def load_params(self):
        """Load API links from JSON"""
        with open(self.params_file, 'r') as f:
            return json.load(f)

    def load_cert(self):
        """Load certificate"""
        if os.path.exists(self.cert_file):
            with open(self.cert_file, 'r') as f:
                return f.read().strip()
        return None

    def login(self):
        """Login to IoT server and get token"""
        login_url = f"{self.base_url}/api/login"
        payload = {"username": "admin", "password": "admin"}
        response = requests.post(login_url, json=payload, timeout=self.timeout)
        response.raise_for_status()
        data = response.json()
        self.token = data.get("Data", {}).get("token")
        if not self.token:
            raise Exception("Login failed: no token")
        print("Login successful")
        return self.token

    def read_csv(self):
        """Read CSV data into DataFrame"""
        if not os.path.exists(self.csv_path):
            raise FileNotFoundError(f"{self.csv_path} not found")
        df = pd.read_csv(self.csv_path)
        print(f"CSV loaded: {len(df)} rows")
        print(df.head())
        return df

    def get_server_data(self):
        """Fetch data from IoT HTTP server (parameters, broker status)"""
        if not self.token:
            self.login()
        
        results = {}
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.token}"
        }
        
        # Get Parameters
        param_api = next((api for api in self.api_links if api.get('name') == 'Get Parameters'), None)
        if param_api:
            resp = requests.get(param_api['url'], headers=headers, timeout=self.timeout)
            results['parameters'] = resp.json()
        
        # Broker Status
        broker_api = next((api for api in self.api_links if api.get('name') == 'Broker Status'), None)
        if broker_api:
            resp = requests.get(broker_api['url'], headers=headers, timeout=self.timeout)
            results['broker_status'] = resp.json()
        
        print("Server data fetched")
        return results

    def get_mqtt_data(self, duration=30):
        """Fetch recent MQTT data (simple log tail for demo)"""
        log_file = 'mqtt_log.txt'
        if os.path.exists(log_file):
            with open(log_file, 'r') as f:
                lines = f.readlines()[-100:]  # Last 100 lines
            data = [{'timestamp': datetime.now().isoformat(), 'raw': line.strip()} for line in lines]
            df = pd.DataFrame(data)
            print("MQTT log data loaded")
            return df
        return pd.DataFrame()

    def export_results(self, csv_df, server_data, mqtt_df=None, fmt='json', output_dir='.'):
        """Export combined results: JSON or Excel"""
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        results = {
            'csv_summary': csv_df.describe().to_dict(),
            'server_data': server_data,
            'mqtt_data': mqtt_df.to_dict('records') if mqtt_df is not None else [],
            'timestamp': timestamp
        }
        
        if fmt == 'json':
            out_file = Path(output_dir) / f'iot_results_{timestamp}.json'
            with open(out_file, 'w') as f:
                json.dump(results, f, indent=2, default=str)
        elif fmt == 'excel':
            with pd.ExcelWriter(Path(output_dir) / f'iot_results_{timestamp}.xlsx') as writer:
                pd.DataFrame([results['csv_summary']]).to_excel(writer, sheet_name='CSV_Summary')
                pd.json_normalize(results['server_data']).to_excel(writer, sheet_name='Server')
                if results['mqtt_data']:
                    pd.DataFrame(results['mqtt_data']).to_excel(writer, sheet_name='MQTT')
        
        print(f"Results exported: iot_results_{timestamp}.{fmt}")
        return results

    def process_all(self, fmt='json'):
        """Full pipeline: read CSV, get server data, export"""
        csv_df = self.read_csv()
        server_data = self.get_server_data()
        mqtt_df = self.get_mqtt_data()
        results = self.export_results(csv_df, server_data, mqtt_df, fmt)
        return results

# Usage
if __name__ == '__main__':
    handler = IoTDataHandler()
    results = handler.process_all('json')
    print("Debug: Keys in results", list(results.keys()))

