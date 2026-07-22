import requests
import sys

BASE_URL = "http://127.0.0.1:8000"
MASTER_PIN = "1234"

def test_login():
    res = requests.post(f"{BASE_URL}/api/auth/login", json={"pin": MASTER_PIN})
    if res.status_code == 200:
        return res.json()["access_token"]
    print("[FAIL] Login failed.")
    return None

def test_data_subscription(token):
    print("\nTesting /api/data/subscribe for Crypto (Binance)...")
    headers = {"Authorization": f"Bearer {token}"}
    
    # Test Crypto
    payload_crypto = {
        "market": "crypto",
        "symbol": "BTCUSDT",
        "timeframe": "1h"
    }
    res_crypto = requests.post(f"{BASE_URL}/api/data/subscribe", json=payload_crypto, headers=headers)
    if res_crypto.status_code == 200:
        print("[OK] Crypto subscription returned success.")
        print(f"     Message: {res_crypto.json().get('message')}")
    else:
        print(f"[FAIL] Crypto subscription failed: {res_crypto.status_code} - {res_crypto.text}")

    print("\nTesting /api/data/subscribe for Forex (Oanda/MT5 Fallback)...")
    payload_forex = {
        "market": "forex",
        "symbol": "EURUSD",
        "timeframe": "1h"
    }
    res_forex = requests.post(f"{BASE_URL}/api/data/subscribe", json=payload_forex, headers=headers)
    if res_forex.status_code == 200:
        print("[OK] Forex subscription returned success.")
        print(f"     Message: {res_forex.json().get('message')}")
    else:
        print(f"[FAIL] Forex subscription failed: {res_forex.status_code} - {res_forex.text}")

def run_tests():
    print("=== STARTING PHASE 5 VERIFICATION ===")
    try:
        requests.get(f"{BASE_URL}/")
    except:
        print("❌ Backend is not reachable at 127.0.0.1:8000. Start server first.")
        sys.exit(1)
        
    token = test_login()
    if token:
        test_data_subscription(token)
    
    print("\n=== VERIFICATION COMPLETE ===")

if __name__ == "__main__":
    run_tests()
