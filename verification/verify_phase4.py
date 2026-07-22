import requests
import asyncio
import websockets
import json
import time
import os
import sys

BASE_URL = "http://127.0.0.1:8000"
WS_URL = "ws://127.0.0.1:8000"
MASTER_PIN = "1234" # Should match .env for testing

def test_login():
    print("Testing /api/auth/login...")
    try:
        res = requests.post(f"{BASE_URL}/api/auth/login", json={"pin": MASTER_PIN})
        if res.status_code == 200 and "access_token" in res.json():
            print("[OK] Login Successful.")
            return res.json()["access_token"]
        else:
            print(f"[FAIL] Login Failed. Status: {res.status_code}, Response: {res.text}")
            return None
    except Exception as e:
        print(f"[FAIL] Login Exception: {e}")
        return None

def test_dashboard_status():
    print("\nTesting /api/dashboard/status...")
    try:
        res = requests.get(f"{BASE_URL}/api/dashboard/status")
        if res.status_code == 200:
            data = res.json()
            if "total_balance" in data:
                print("[OK] Dashboard Status Successful.")
                print(f"   Data: {data}")
            else:
                print(f"[FAIL] Unexpected response format: {data}")
        else:
            print(f"[FAIL] Dashboard Status Failed. Status: {res.status_code}")
    except Exception as e:
        print(f"[FAIL] Dashboard Status Exception: {e}")

def test_save_keys(token):
    print("\nTesting /api/keys...")
    headers = {"Authorization": f"Bearer {token}"}
    try:
        res = requests.post(f"{BASE_URL}/api/keys", json={
            "platform": "test_platform",
            "api_key": "test_key",
            "api_secret": "test_secret"
        }, headers=headers)
        if res.status_code == 200:
            print("[OK] Save Keys Successful.")
        else:
            print(f"[FAIL] Save Keys Failed. Status: {res.status_code}, Response: {res.text}")
    except Exception as e:
        print(f"[FAIL] Save Keys Exception: {e}")

async def test_websocket():
    print("\nTesting /api/ws/chart/btcusdt...")
    try:
        async with websockets.connect(f"{WS_URL}/api/ws/chart/btcusdt") as ws:
            print("Connected to WebSocket. Waiting for first message from Binance...")
            message = await asyncio.wait_for(ws.recv(), timeout=10.0)
            data = json.loads(message)
            if "e" in data and data["e"] == "kline":
                print("[OK] WebSocket Stream Successful. Received kline data.")
            else:
                print(f"[WARN] Received unexpected WS data: {data}")
    except asyncio.TimeoutError:
        print("[FAIL] WebSocket Timeout. No data received within 10 seconds.")
    except Exception as e:
        print(f"[FAIL] WebSocket Exception: {e}")

def run_all_tests():
    print("=== STARTING PHASE 4 VERIFICATION ===")
    
    # Assuming backend server is running on 8000
    try:
        requests.get(f"{BASE_URL}/")
    except:
        print("❌ Backend is not reachable at 127.0.0.1:8000. Please start the server first.")
        sys.exit(1)
        
    token = test_login()
    test_dashboard_status()
    if token:
        test_save_keys(token)
    else:
        print("Skipping Save Keys test due to login failure.")
        
    asyncio.run(test_websocket())
    
    print("\n=== VERIFICATION COMPLETE ===")

if __name__ == "__main__":
    run_all_tests()
