import requests
import json
from datetime import datetime

# ================================================
# 🔒 TOKEN AUTHENTICATION FLOW
# ================================================
# 1. Script authenticates via LOGIN endpoint → Gets TOKEN
# 2. TOKEN is automatically added to Headers for all subsequent API calls
# 3. All requests include: headers = {"token": "<your_token>"}
# 4. Token is ALSO included in request body for endpoints that require it
# 5. If you add custom payloads, token will be auto-merged
# ================================================

# ---------------- CONFIG ---------------- #

BASE_URL = "http://192.168.4.1"
LOGIN_URL = f"{BASE_URL}/api/login"

USERNAME = "admin"
PASSWORD = "admin"

TIMEOUT = 10
OUTPUT_FILE = "api_responses_fixed.json"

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
    ]
}

INVERTER_PAYLOAD = {
    "param1": "value1"
}

# Certificate/PEM Payload - FIXED MULTI-LINE STRINGS
CERTIFICATE_PAYLOAD = {
    "certificate": """-----BEGIN CERTIFICATE-----
MIIC+jCCAeKgAwIBAgICAQMwDQYJKoZIhvcNAQELBQAwDzENMAsGA1UEAwwEcm9v
dDAeFw0yNjAzMDMxMDI1MzFaFw0zMzAzMDExMDI1MzFaMEAxLTArBgNVBAMMJDg2
NjA4MjA3NTcwMDAwMSRvbmdyaWRyb29mdG9wJDUwMDA5MzEPMA0GA1UECgwGNTAw
MDkzMIIBIjANBgkqhkiG9w0BAQEFAAOCAQ8AMIIBCgKCAQEAvki/CetKgwTLqkPB
6EjqQE22VxYSz5OGUr7Q+AXTkdUZCyQSsAHPPgK6vbTXMJx4dvoYmT8uC4NxgPtl
64kSm/ds0l+uz8EVvh/ic7oJ0dO6/RQzm5XzxUXtvwlqjD89NiyGiEH6sCdlSmi3
mAB99fo2lT3ElWFcCLKWoWisxLAgsOfTqnOVNjgP8hVtoxeKB09NBxbEimG4wcOA
RIW0AF63Mu3VeUE2hbropqqeYMgsIUu4wwBVkXPxT1Sh+xROW3tygIRtNipTs8Ic
9RCBxeFvwuoC+hix7SVKQzFowcfTqlprlI3LbmU3OepWZYz+KqRf84Hv/TLP+Qnu
4v9qaQIDAQABoy8wLTAJBgNVHRMEAjAAMAsGA1UdDwQEAwIFoDATBgNVHSUEDDAK
BggrBgEFBQcDAjANBgkqhkiG9w0BAQsFAAOCAQEAzw2t0W/xT1mrwU/ANPOm+/NP
bstyDBVNl1PGjCD4AIX6OnQqSCnTSBLCQr4z+ZBoHnbe6lVha/5fYOSo3X7vAt83
rspffOIuTODUEVO+MlkbusbuokiOlBrEUeX088rNFQ7VFLHrGwt7/EC1qi6sEgeo
GxtpBNkiO31t0KMy33WHntY7eDB3bHQ/5bTL975ugZZTcK/HD6T4jV9/ztDm1XHs
1hBWJ9Mp43yADJZnpR23S7GrHBs+++YkydIOJYtMkVLkIguoi4PzwlOwHkUMGTLK
MeQ8McUnrLyf2bV/ieIx7aXgFbTHPmEfSuKs5LYJ+Nx3KXMA+YT/nBZH/rb4PQ==
-----END CERTIFICATE-----""",
    "private_key": """-----BEGIN PRIVATE KEY-----
MIIEvQIBADANBgkqhkiG9w0BAQEFAASCBKcwggSjAgEAAoIBAQC7SP8J60qDBMuu
Q8HoSOpgTbbXFlLPk4ZSvtD4BdOR1RkLJBKwAc8+Arq9tNcwn
Hh2+hiZPy4Lg3GA+2XriRKb92zSX67PwRW+H8JxuhO6/RQzm5
XzxUXtvwlqjD89NiyGiEH6sCdlSmi3mAB99fo2lT3ElWFcCLK
WoWisxLAgsOfTqnOVNjgP8hVtoxeKB09NBxbEimG4wcOARIW0
AF63Mu3VeUE2hbropqqeYMgsIUu4wwBVkXPxT1Sh+xROW3ty gIRtNipTs8Ic9RC
BxeFvwuoC+hix7SVKQzFowcfTqlprlI3LbmU3OepWZYz+KqRf
84Hv/TLP+Qnu4v9qaQIDAQAB
-----END PRIVATE KEY-----"""  # SAMPLE KEY - REPLACE WITH ACTUAL PRIVATE KEY
}

# API LIST - CERT UPLOAD EARLY (after login status, before broker)
API_REQUESTS = [

    # 0. Login Status
    {
        "name": "Login Status (After Login)",
        "method": "GET",
        "url": f"{BASE_URL}/api/auth/status",
        "type": "token_only_get"
    },

    # NEW: Upload Certificate FIRST
    {
        "name": "Upload Certificate",
        "method": "POST",
        "url": f"{BASE_URL}/api/config/certificate",
        "type": "certificate_payload"
    },

    # Now Broker Connect
    {
        "name": "Broker Connect",
        "method": "POST",
        "url": f"{BASE_URL}/api/device/broker/connect",
        "type": "token_only_post"
    },

    {
        "name": "Broker Status",
        "method": "GET",
        "url": f"{BASE_URL}/api/device/broker/status",
        "type": "token_only_get"
    },

    {
        "name": "Set Parameters",
        "method": "POST",
        "url": f"{BASE_URL}/api/config/parameters",
        "type": "custom_payload",
        "payload": CUSTOM_PARAMETERS_PAYLOAD
    },

    {
        "name": "Get Parameters",
        "method": "GET",
        "url": f"{BASE_URL}/api/config/parameters?table=1",
        "type": "token_only_get"
    },

    {
        "name": "Set Inverter Config",
        "method": "POST",
        "url": f"{BASE_URL}/api/config/inverter-communication",
        "type": "token_and_payload",
        "payload": INVERTER_PAYLOAD
    },

    {
        "name": "Get Inverter Config",
        "method": "GET",
        "url": f"{BASE_URL}/api/config/inverter-communication",
        "type": "token_only_get"
    }
]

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

    headers = {
        "Content-Type": "application/json",
        "token": token,
        "Token": token,
        "Authorization": f"Bearer {token}",
        "X-Access-Token": token
    }

    try:
        if req_type == "token_only_get":
            response = requests.get(url, headers=headers, params={"token": token}, timeout=TIMEOUT)

        elif req_type == "token_only_post":
            payload = {"token": token}
            response = requests.post(url, headers=headers, json=payload, timeout=TIMEOUT)

        elif req_type == "custom_payload":
            payload = api["payload"].copy()
            payload["token"] = token
            response = requests.post(url, headers=headers, json=payload, timeout=TIMEOUT)

        elif req_type == "token_and_payload":
            payload = api["payload"].copy()
            payload["token"] = token
            response = requests.post(url, headers=headers, json=payload, timeout=TIMEOUT)

        elif req_type == "certificate_payload":
            payload = api["payload"].copy()
            payload["token"] = token
            response = requests.post(url, headers=headers, json=payload, timeout=TIMEOUT)

        else:
            raise Exception("Unknown API type")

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
    token, login_response = login()

    print("🚀 Running APIs...\n")

    results = []

    results.append({
        "name": "Login",
        "status": 200,
        "response": login_response,
        "timestamp": datetime.now().isoformat()
    })

    for api in API_REQUESTS:
        results.append(make_request(api, token))

    with open(OUTPUT_FILE, "w") as f:
        json.dump(results, f, indent=4)

    print(f"\n📁 Saved → {OUTPUT_FILE}")

if __name__ == "__main__":
    main()
