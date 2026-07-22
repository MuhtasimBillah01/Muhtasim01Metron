import requests
import json

BASE_URL = 'http://localhost:8000'

def test_api_keys_status():
    print('Testing /api/keys/status...')
    try:
        r = requests.get(f'{BASE_URL}/api/keys/status')
        if r.status_code == 200:
            print(f'SUCCESS: {r.json()}')
        else:
            print(f'FAILED: Status {r.status_code}, {r.text}')
    except Exception as e:
        print(f'ERROR: {e}')

def test_dashboard_status():
    print('\nTesting /api/dashboard/status...')
    try:
        r = requests.get(f'{BASE_URL}/api/dashboard/status')
        if r.status_code == 200:
            data = r.json()
            print('SUCCESS:')
            print(json.dumps(data, indent=2))
        else:
            print(f'FAILED: Status {r.status_code}, {r.text}')
    except Exception as e:
        print(f'ERROR: {e}')

if __name__ == '__main__':
    print('=== Verification Script for Phase 4 ===')
    test_api_keys_status()
    test_dashboard_status()
    print('=== Verification Complete ===')
