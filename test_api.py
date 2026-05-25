#!/usr/bin/env python
"""Test the API analysis endpoint"""

import requests
import json
import time

# Wait for server to be ready
time.sleep(3)

url = "http://127.0.0.1:8000/api/analyze"
data = {
    "idea": "AI-powered pet care automation startup",
    "language": "English"
}

try:
    print("=" * 60)
    print("Testing Startup Planner AI Analysis API")
    print("=" * 60)
    print("\nSending startup idea for analysis...")
    print(f"Idea: {data['idea']}")
    print(f"Language: {data['language']}\n")
    
    response = requests.post(url, json=data, timeout=60)
    
    print(f"HTTP Status Code: {response.status_code}")
    
    if response.status_code == 200:
        result = response.json()
        
        print("\n✅ SUCCESS! API Returned Analysis\n")
        print(f"Analysis ID: {result.get('id')}")
        print(f"Model Used: {result.get('model_used')}")
        print(f"Response Time: {result.get('response_time_ms'):.2f} ms")
        print(f"Language: {result.get('language')}")
        
        analysis = result.get('result', '')
        print("\n" + "=" * 60)
        print("ANALYSIS OUTPUT:")
        print("=" * 60)
        print(analysis)
        print("\n" + "=" * 60)
        
    else:
        print(f"\n❌ Error: {response.status_code}")
        print(json.dumps(response.json(), indent=2))
        
except requests.exceptions.ConnectionError as e:
    print(f"\n❌ Connection Error: Cannot reach server at {url}")
    print("Make sure the server is running on port 8000")
except Exception as e:
    print(f"\n❌ Error: {type(e).__name__}")
    print(str(e))
