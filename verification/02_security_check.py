import urllib.request
import urllib.error
import json
import sqlite3
import os

def print_result(step, status, details=""):
    color = "\033[92m" if status == "PASS" else "\033[91m"
    reset = "\033[0m"
    print(f"[{color}{status}{reset}] {step} {('- ' + details) if details else ''}")

print("========================================")
print("   MetronTraderMunna Security Test ")
print("========================================")

# 1. Test IP Restriction (Mock by sending request)
try:
    req = urllib.request.urlopen("http://localhost:8000/api/status")
    print_result("Localhost IP Check", "PASS", "Connected from localhost successfully")
except Exception as e:
    print_result("Localhost IP Check", "FAIL", str(e))

# 2. Test Master PIN Auth
try:
    data = json.dumps({"pin": "1234"}).encode('utf-8')
    req = urllib.request.Request("http://localhost:8000/api/auth/login", data=data, headers={'Content-Type': 'application/json'})
    res = urllib.request.urlopen(req)
    response_data = json.loads(res.read().decode())
    if "access_token" in response_data:
        print_result("Master PIN Auth (JWT)", "PASS", "Token generated successfully")
    else:
        print_result("Master PIN Auth (JWT)", "FAIL", "No token found")
except Exception as e:
    print_result("Master PIN Auth (JWT)", "FAIL", str(e))

# 3. Test Encryption of API Keys
try:
    payload = json.dumps({
        "platform": "binance_test",
        "api_key": "my_secret_api_key_123",
        "api_secret": "my_super_secret_456"
    }).encode('utf-8')
    req = urllib.request.Request("http://localhost:8000/api/keys", data=payload, headers={'Content-Type': 'application/json'})
    res = urllib.request.urlopen(req)
    
    # Check Database Directly
    conn = sqlite3.connect(r"F:\Munna\backend\algotrader.db")
    cursor = conn.cursor()
    cursor.execute("SELECT api_key, api_secret FROM api_keys WHERE platform='binance_test'")
    row = cursor.fetchone()
    conn.close()

    if row:
        db_key, db_secret = row
        if "my_secret_api_key" not in db_key and "gAAAAA" in db_key:
            print_result("API Key Encryption in DB", "PASS", f"Encrypted Data Found: {db_key[:20]}...")
        else:
            print_result("API Key Encryption in DB", "FAIL", "Data was not encrypted!")
    else:
        print_result("API Key Encryption in DB", "FAIL", "Row not found in DB")
except Exception as e:
    print_result("API Key Encryption in DB", "FAIL", str(e))

print("\nVerification complete.")
