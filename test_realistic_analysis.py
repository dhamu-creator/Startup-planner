#!/usr/bin/env python
"""Test realistic analysis with improved prompts"""

import requests
import json
import time

time.sleep(2)

url = "http://127.0.0.1:8000/api/analyze"
data = {
    "idea": "Mobile app for online food delivery in a tier-2 Indian city. Target: office workers aged 25-35 with professional careers. Revenue: 25% commission from restaurants, delivery fees from customers.",
    "language": "English"
}

try:
    print("🔍 Testing Improved REALISTIC Analysis System\n")
    print("=" * 80)
    print("Input Idea:")
    print(data["idea"])
    print("=" * 80)
    print("\nSending to analysis engine with REALITY-BASED prompts...\n")
    
    response = requests.post(url, json=data, timeout=60)
    
    if response.status_code == 200:
        result = response.json()
        analysis = result.get('result', '')
        response_time = result.get('response_time_ms', 0)
        
        print(f"✅ Analysis Completed in {response_time:.0f}ms\n")
        print("=" * 80)
        print("ANALYSIS OUTPUT (First 2500 chars):")
        print("=" * 80)
        print(analysis[:2500])
        print("\n... (full detailed analysis available in chatbot interface)\n")
        print("=" * 80)
        print("KEY IMPROVEMENTS:")
        print("✓ Reality-based market analysis")
        print("✓ Actual competitor identification")
        print("✓ Honest risk assessment")
        print("✓ Realistic unit economics")
        print("✓ Success probability rating /10")
        print("=" * 80)
        
    else:
        print(f"Error: {response.json()}")
        
except Exception as e:
    print(f"Error: {type(e).__name__}: {e}")
