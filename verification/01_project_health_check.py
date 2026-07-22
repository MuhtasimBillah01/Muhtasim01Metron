import os
import urllib.request
import json
import sqlite3

def print_result(step, status, details=""):
    color = "\033[92m" if status == "PASS" else "\033[91m"
    reset = "\033[0m"
    print(f"[{color}{status}{reset}] {step} {('- ' + details) if details else ''}")

def check_frontend():
    print("\n--- Frontend Checks ---")
    frontend_dir = r"F:\Munna\frontend"
    if not os.path.exists(frontend_dir):
        print_result("Frontend directory exists", "FAIL", "Directory not found")
        return False
    print_result("Frontend directory exists", "PASS")
    
    # Check if server is reachable
    try:
        response = urllib.request.urlopen("http://localhost:5173/")
        if response.getcode() == 200:
            print_result("Frontend server running (Port 5173)", "PASS")
        else:
            print_result("Frontend server running (Port 5173)", "FAIL", f"Status {response.getcode()}")
    except Exception as e:
        print_result("Frontend server running (Port 5173)", "FAIL", str(e))

def check_backend():
    print("\n--- Backend Checks ---")
    backend_dir = r"F:\Munna\backend"
    if not os.path.exists(backend_dir):
        print_result("Backend directory exists", "FAIL", "Directory not found")
        return False
    print_result("Backend directory exists", "PASS")

    # Check Database
    db_path = os.path.join(backend_dir, "algotrader.db")
    if os.path.exists(db_path):
        try:
            conn = sqlite3.connect(db_path)
            cursor = conn.cursor()
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
            tables = cursor.fetchall()
            conn.close()
            table_names = [t[0] for t in tables]
            print_result("SQLite Database connected", "PASS", f"Tables found: {table_names}")
        except Exception as e:
            print_result("SQLite Database connected", "FAIL", str(e))
    else:
        print_result("SQLite Database connected", "FAIL", "algotrader.db not found")

    # Check Backend API status
    try:
        req = urllib.request.urlopen("http://localhost:8000/api/status")
        data = json.loads(req.read().decode())
        if data.get("status") == "ok":
            print_result("Backend API (/api/status)", "PASS", data.get("message"))
        else:
            print_result("Backend API (/api/status)", "FAIL", str(data))
    except Exception as e:
        print_result("Backend API (/api/status)", "FAIL", str(e))

    # Check CCXT fallback test
    try:
        req = urllib.request.urlopen("http://localhost:8000/api/market/history?symbol=BTC/USDT&market=crypto&limit=1")
        data = json.loads(req.read().decode())
        if "data" in data and isinstance(data["data"], list):
            print_result("Backend API CCXT Endpoint", "PASS", f"Returned valid JSON list. Elements: {len(data['data'])}")
        else:
            print_result("Backend API CCXT Endpoint", "FAIL", "Invalid data format")
    except Exception as e:
        print_result("Backend API CCXT Endpoint", "FAIL", str(e))

if __name__ == "__main__":
    os.system('color') # Enable ANSI colors in Windows CMD
    print("========================================")
    print("   MetronTraderMunna Full Project Health Check ")
    print("========================================")
    check_frontend()
    check_backend()
    print("\nVerification complete.")
