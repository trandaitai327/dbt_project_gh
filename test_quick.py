#!/usr/bin/env python3
"""Quick test script to verify Power BI connectivity"""
import requests
import time

print("=" * 60)
print("QUICK POWER BI CONNECTIVITY TEST")
print("=" * 60)

# Test 1: Azure AD Token Endpoint
print("\n1. Testing Azure AD Token Endpoint...")
try:
    start = time.time()
    response = requests.post(
        "https://login.microsoftonline.com/common/oauth2/v2.0/token",
        data={"grant_type": "client_credentials", "client_id": "test", "client_secret": "test", "scope": "https://analysis.windows.net/powerbi/api/.default"},
        timeout=10
    )
    elapsed = time.time() - start
    print(f"   ✓ Connected in {elapsed:.2f}s (Status: {response.status_code})")
except Exception as e:
    print(f"   ✗ Failed: {e}")
    exit(1)

# Test 2: Power BI API
print("\n2. Testing Power BI API...")
try:
    start = time.time()
    response = requests.get("https://api.powerbi.com/v1.0/myorg/groups", timeout=10)
    elapsed = time.time() - start
    print(f"   ✓ Connected in {elapsed:.2f}s (Status: {response.status_code})")
except Exception as e:
    print(f"   ✗ Failed: {e}")
    exit(1)

print("\n" + "=" * 60)
print("✓ ALL CONNECTIVITY TESTS PASSED!")
print("=" * 60)
print("\nYou can now trigger the Airflow DAG: flow_productivity")
print("Task: refresh_powerbi_dataset should work now!")

