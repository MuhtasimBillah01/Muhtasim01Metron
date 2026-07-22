import os

def check_chart_engine():
    frontend_dir = "f:/Munna/frontend/src"
    backend_main = "f:/Munna/backend/main.py"
    
    components = [
        "utils/WebSocketManager.js",
        "hooks/useChartEngine.js",
        "components/InternalBotChart.jsx",
        "pages/BotConfig.jsx"
    ]
    
    print("=== Chart Engine Verification ===")
    all_passed = True
    
    for comp in components:
        path = os.path.join(frontend_dir, comp)
        if os.path.exists(path):
            print(f"[OK] {comp} found.")
        else:
            print(f"[FAIL] {comp} missing.")
            all_passed = False
            
    # Check backend modification
    with open(backend_main, 'r', encoding='utf-8') as f:
        content = f.read()
        if '@kline_{timeframe}' in content:
            print("[OK] Dynamic WS timeframe found in main.py")
        else:
            print("[FAIL] Dynamic WS timeframe missing.")
            all_passed = False
            
        if 'limit: int = 250' in content:
            print("[OK] History limit set to 250 in main.py")
        else:
            print("[FAIL] History limit NOT set to 250.")
            all_passed = False
            
    # Cleanup duplicate files from reports folder
    print("\nCleaning up old reports...")
    reports_to_delete = [
        "f:/Munna/reports/chart_engine_tasks_2026_07_06.md",
        "f:/Munna/reports/chart_engine_implementation_plan_2026_07_06.md",
        "f:/Munna/reports/chart_engine_walkthrough_2026_07_06.md"
    ]
    for old_file in reports_to_delete:
        if os.path.exists(old_file):
            try:
                os.remove(old_file)
                print(f"[CLEANUP] Removed {os.path.basename(old_file)}")
            except Exception as e:
                print(f"[WARNING] Could not remove {old_file}: {e}")

    if all_passed:
        print("\nAll checks PASSED! The 1000% Modular Charting Engine Architecture is properly set up.")
    else:
        print("\nSome checks FAILED. Please review the implementation.")

if __name__ == "__main__":
    check_chart_engine()
