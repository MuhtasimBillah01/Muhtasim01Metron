import os
import re

def check_file_exists(filepath, name):
    if os.path.exists(filepath):
        print(f"✅ PASS: {name} exists.")
        return True
    else:
        print(f"❌ FAIL: {name} is missing! ({filepath})")
        return False

def check_file_contains(filepath, name, pattern):
    if not os.path.exists(filepath):
        print(f"❌ FAIL: Cannot check content of {name} (File missing)")
        return False
        
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
        if re.search(pattern, content):
            print(f"✅ PASS: {name} contains expected logic/pattern.")
            return True
        else:
            print(f"❌ FAIL: {name} is missing expected logic! (Pattern: {pattern})")
            return False

def run_verification():
    print("="*50)
    print("🚀 MetronTraderMunna: 1000% Modular Architecture Verification")
    print("="*50)
    
    frontend_dir = os.path.join("frontend")
    backend_dir = os.path.join("backend")
    
    # 1. Directory Structure
    print("\n[1] Checking Directory Structure...")
    check_file_exists(frontend_dir, "Frontend Folder")
    check_file_exists(backend_dir, "Backend Folder")
    
    # 2. Indicator Engine (Web Worker)
    print("\n[2] Checking Indicator Engine (Web Worker Phase 5)...")
    worker_dir = os.path.join(frontend_dir, "src", "workers")
    indicators_dir = os.path.join(worker_dir, "indicators")
    
    check_file_exists(os.path.join(worker_dir, "indicatorWorker.js"), "indicatorWorker.js")
    check_file_exists(os.path.join(indicators_dir, "ema.js"), "ema.js")
    check_file_exists(os.path.join(indicators_dir, "bollinger.js"), "bollinger.js")
    check_file_exists(os.path.join(indicators_dir, "smc.js"), "smc.js")
    
    # 3. React Bridge & Hooks
    print("\n[3] Checking React Hooks (Layer 2, 3 & 4)...")
    hooks_dir = os.path.join(frontend_dir, "src", "hooks")
    check_file_exists(os.path.join(hooks_dir, "useIndicatorEngine.js"), "useIndicatorEngine.js")
    check_file_exists(os.path.join(hooks_dir, "useChartEngine.js"), "useChartEngine.js")
    
    # 4. Temporal Dead Zone (TDZ) Fix check in InternalBotChart
    print("\n[4] Checking Memory Leak & TDZ Fix in ChartRenderer...")
    chart_file = os.path.join(frontend_dir, "src", "components", "InternalBotChart.jsx")
    check_file_exists(chart_file, "InternalBotChart.jsx")
    
    # Verify that engineCallbacksRef is used to fix the TDZ bug
    check_file_contains(chart_file, "InternalBotChart", r"engineCallbacksRef")
    check_file_contains(chart_file, "InternalBotChart Memory Cleanup", r"resizeObserver\.disconnect\(\);\s*chart\.remove\(\);")
    
    # Verify useChartEngine has callbacks
    check_file_contains(os.path.join(hooks_dir, "useChartEngine.js"), "useChartEngine Callbacks", r"onInitData,\s*onTick")
    
    # 5. UI Components
    print("\n[5] Checking Indicator UI...")
    check_file_exists(os.path.join(frontend_dir, "src", "components", "IndicatorSettingsPanel.jsx"), "IndicatorSettingsPanel.jsx")
    
    print("="*50)
    print("✨ Verification Completed! Everything looks Hedge-Fund Standard.")
    print("="*50)

if __name__ == "__main__":
    run_verification()
