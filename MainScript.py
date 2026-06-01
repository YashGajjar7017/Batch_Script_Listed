import requests
import json
from datetime import datetime
import os

# Load API links and certificate first
with open("links.json", "r") as f:
    API_REQUESTS = json.load(f)

with open("certificate.pem", "r") as f:
    cert_content = f.read().strip()

CERTIFICATE_PAYLOAD = {
    "certificate": cert_content
}

# ---------------- CONFIG ---------------- #


BASE_URL = "http://192.168.4.1"
LOGIN_URL = f"{BASE_URL}/api/login"

USERNAME = "admin"
PASSWORD = "admin"

TIMEOUT = 10
OUTPUT_FILE = "api_responses.json"

# ---------------- CUSTOM PAYLOAD ---------------- #

CUSTOM_PARAMETERS_PAYLOAD = {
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
        # 👉 add full list here
    ]
}

INVERTER_PAYLOAD = {
    "protocol": "Modbus-RTU",
    "baudrate": 9600,
    "dataBits": 8,
    "parity": "None",
    "stopBits": 1,
    "slaveID": 1,
    "regBase": 0,
    "timeout": 1000,
    "retryCount": 3
    # 👉 Standard Modbus inverter comm config (adjust per device)
}

# Certificate loaded from certificate.pem
# 👉 Replace with actual PEM certificate content

# ---------------- API LIST ---------------- #

API_REQUESTS = [

    # 0. Login Status Check → GET → confirm login successful
    {
        "name": "Login Status (After Login)",
        "method": "GET",
        "url": f"{BASE_URL}/api/auth/status",
        "type": "token_only_get"
    },

    # 1. Broker connect → POST → token required
    {
        "name": "Broker Connect",
        "method": "POST",
        "url": f"{BASE_URL}/api/device/broker/connect",
        "type": "token_only_post"
    },

    # 2. Broker status → GET → token required
    {
        "name": "Broker Status",
        "method": "GET",
        "url": f"{BASE_URL}/api/device/broker/status",
        "type": "token_only_get"
    },

    # 3. Config parameters → POST → custom payload (NO token)
    {
        "name": "Set Parameters",
        "method": "POST",
        "url": f"{BASE_URL}/api/config/parameters",
        "type": "custom_payload",
        "payload": CUSTOM_PARAMETERS_PAYLOAD
    },

    # 4. Get parameters → GET → token required
    {
        "name": "Get Parameters",
        "method": "GET",
        "url": f"{BASE_URL}/api/config/parameters?table=1",
        "type": "token_only_get"
    },

    # 4.5 Get inverter config baseline → GET → token
    {
        "name": "Get Inverter Config (Baseline)",
        "method": "GET",
        "url": f"{BASE_URL}/api/config/inverter-communication",
        "type": "token_only_get"
    },

    # 5. Inverter communication → POST → token + payload (OLD PLACEHOLDER - for comparison)
    {
        "name": "Set Inverter Config (OLD PLACEHOLDER)",
        "method": "POST",
        "url": f"{BASE_URL}/api/config/inverter-communication",
        "type": "token_and_payload",
        "payload": {"param1": "value1"}  # This caused 400
    },

    # 5.5 Real inverter config → POST → fixed payload
    {
        "name": "Set Real Inverter Config",
        "method": "POST",
        "url": f"{BASE_URL}/api/config/inverter-communication",
        "type": "token_and_payload",
        "payload": INVERTER_PAYLOAD
    },

    # 6. Inverter communication → GET → token
    {
        "name": "Get Inverter Config",
        "method": "GET",
        "url": f"{BASE_URL}/api/config/inverter-communication",
        "type": "token_only_get"
    },

    # 7. Upload Certificate → POST → certificate payload
    {
        "name": "Upload Certificate",
        "method": "POST",
        "url": f"{BASE_URL}/api/config/certificate",
        "type": "certificate_payload",
        "payload": CERTIFICATE_PAYLOAD
    }
]

# ---------------------------------------- #

def login():
    payload = {
        "username": USERNAME,
        "password": PASSWORD
    }

    print("🔐 Logging in...")
    response = requests.post(LOGIN_URL, json=payload, timeout=TIMEOUT)
    response.raise_for_status()

    data = response.json()
    token = data.get("Data", {}).get("token")

    if not token:
        raise Exception("❌ Token not found")

    print(f"✅ Login success | Token: {token}")
    print(f"📋 Full Login Response: {json.dumps(data, indent=2)}\n")
    return token, data


def make_request(api, token):
    method = api["method"]
    url = api["url"]
    req_type = api["type"]

    # ✅ Headers with multiple token formats (API accepts any of these)
    headers = {
        "Content-Type": "application/json",
        "token": token,
        "Token": token,
        "Authorization": f"Bearer {token}",
        "X-Access-Token": token
    }

    # Prepare payload based on type
    payload = {}
    if "payload" in api:
        payload = api["payload"].copy()
    if req_type != "custom_payload":
        payload["token"] = token

    # Log REQUEST details for debugging
    print(f"📤 REQUEST: {method} {url}")
    print(f"   Headers: {dict(list(headers.items())[:2])}...")  # Truncate
    if payload:
        print(f"   Payload: {json.dumps(payload, indent=2)}")

    try:
        # ---------------- TYPE HANDLING ---------------- #

        if req_type == "token_only_get":
            response = requests.get(
                url,
                headers=headers,
                params={"token": token},
                timeout=TIMEOUT
            )

        elif req_type == "token_only_post":
            response = requests.post(
                url,
                headers=headers,
                json=payload,
                timeout=TIMEOUT
            )

        elif req_type == "custom_payload":
            # Custom payload - add token to it
            payload = api["payload"].copy()
            payload["token"] = token
            
            response = requests.post(
                url,
                headers=headers,
                json=payload,
                timeout=TIMEOUT
            )

        elif req_type == "token_and_payload":
            # Token + payload combined
            payload = api["payload"].copy()
            payload["token"] = token

            response = requests.post(
                url,
                headers=headers,
                json=payload,
                timeout=TIMEOUT
            )

        elif req_type == "certificate_payload":
            # Certificate/PEM payload
            payload = api["payload"].copy()
            payload["token"] = token
            
            response = requests.post(
                url,
                headers=headers,
                json=payload,
                timeout=TIMEOUT
            )

        else:
            raise Exception("Unknown API type")

        # ---------------- RESPONSE ---------------- #

        print(f"🔍 {api['name']} → {response.status_code}")

        try:
            data = response.json()
        except:
            data = response.text

        print(f"📋 Response: {json.dumps(data, indent=2) if isinstance(data, dict) else data}\n")

        return {
            "name": api["name"],
            "status": response.status_code,
            "response": data,
            "timestamp": datetime.now().isoformat()
        }

    except Exception as e:
        print(f"❌ {api['name']} failed → {e}")

        return {
            "name": api["name"],
            "error": str(e),
            "timestamp": datetime.now().isoformat()
        }


def main():
    # ✅ STEP 1: Login & Get Token
    token, login_response = login()

    print("🚀 Running APIs...\n")

    results = []

    # Add login response to results
    results.append({
        "name": "Login",
        "status": 200,
        "response": login_response,
        "timestamp": datetime.now().isoformat()
    })

    # ✅ STEP 2: Run all API requests with the token
    # Token is automatically included in headers & body for each request
    for api in API_REQUESTS:
        results.append(make_request(api, token))

    # ✅ STEP 3: Save results to file
    with open(OUTPUT_FILE, "w") as f:
        json.dump(results, f, indent=4)

    print(f"\n📁 Saved → {OUTPUT_FILE}")
    print("\n💡 HOW TO ADD MORE ENDPOINTS:")
    print("   1. Add new entry to API_REQUESTS list")
    print("   2. Set type to: token_only_get, token_only_post, custom_payload, token_and_payload, or certificate_payload")
    print("   3. Token will be auto-added to headers & payload body")
    print("   4. For custom bodies: set 'payload' field with your data")


if __name__ == "__main__":
    main()




    1. in output i want to get the .josn or the xecl format that will show the result only & for debug 