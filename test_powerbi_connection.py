#!/usr/bin/env python3
"""
Test script to check connectivity to Azure AD and Power BI APIs
"""
import requests
import time
import sys

def test_azure_ad_connection():
    """Test connection to Azure AD login endpoint"""
    print("=" * 60)
    print("TEST 1: Testing Azure AD Connection")
    print("=" * 60)
    
    # Test basic HTTPS connection
    test_url = "https://login.microsoftonline.com/"
    
    print(f"Testing connection to: {test_url}")
    print(f"Timeout: 10 seconds")
    
    try:
        start_time = time.time()
        response = requests.get(test_url, timeout=10)
        elapsed = time.time() - start_time
        
        print(f"✓ Connection successful!")
        print(f"  Status Code: {response.status_code}")
        print(f"  Response Time: {elapsed:.2f} seconds")
        return True
        
    except requests.exceptions.Timeout:
        print(f"✗ TIMEOUT: Connection timed out after 10 seconds")
        print(f"  This indicates SSL handshake is being blocked or delayed")
        return False
        
    except requests.exceptions.ConnectionError as e:
        print(f"✗ CONNECTION ERROR: {str(e)}")
        return False
        
    except Exception as e:
        print(f"✗ ERROR: {str(e)}")
        return False


def test_azure_ad_token_endpoint():
    """Test connection to Azure AD token endpoint"""
    print("\n" + "=" * 60)
    print("TEST 2: Testing Azure AD Token Endpoint")
    print("=" * 60)
    
    # Use a dummy tenant ID for testing (just to check connectivity)
    test_tenant_id = "common"  # Microsoft's common endpoint
    token_url = f"https://login.microsoftonline.com/{test_tenant_id}/oauth2/v2.0/token"
    
    print(f"Testing connection to: {token_url}")
    print(f"Timeout: 10 seconds")
    
    # Try with invalid credentials (we just want to test connectivity)
    token_data = {
        "grant_type": "client_credentials",
        "client_id": "test-client-id",
        "client_secret": "test-secret",
        "scope": "https://analysis.windows.net/powerbi/api/.default"
    }
    
    try:
        start_time = time.time()
        response = requests.post(token_url, data=token_data, timeout=10)
        elapsed = time.time() - start_time
        
        print(f"✓ Connection successful!")
        print(f"  Status Code: {response.status_code}")
        print(f"  Response Time: {elapsed:.2f} seconds")
        
        # Even if auth fails, connection worked
        if response.status_code == 400:
            print(f"  Note: 400 is expected (invalid credentials), but connection worked!")
        
        return True
        
    except requests.exceptions.Timeout:
        print(f"✗ TIMEOUT: Connection timed out after 10 seconds")
        print(f"  This is the same issue affecting your Airflow task!")
        return False
        
    except requests.exceptions.ConnectionError as e:
        print(f"✗ CONNECTION ERROR: {str(e)}")
        return False
        
    except Exception as e:
        print(f"✗ ERROR: {str(e)}")
        return False


def test_powerbi_api():
    """Test connection to Power BI API"""
    print("\n" + "=" * 60)
    print("TEST 3: Testing Power BI API Connection")
    print("=" * 60)
    
    test_url = "https://api.powerbi.com/v1.0/myorg/groups"
    
    print(f"Testing connection to: {test_url}")
    print(f"Timeout: 10 seconds")
    
    try:
        start_time = time.time()
        # Without auth, should get 401, but connection should work
        response = requests.get(test_url, timeout=10)
        elapsed = time.time() - start_time
        
        print(f"✓ Connection successful!")
        print(f"  Status Code: {response.status_code}")
        print(f"  Response Time: {elapsed:.2f} seconds")
        
        if response.status_code == 401:
            print(f"  Note: 401 is expected (no auth), but connection worked!")
        
        return True
        
    except requests.exceptions.Timeout:
        print(f"✗ TIMEOUT: Connection timed out after 10 seconds")
        return False
        
    except requests.exceptions.ConnectionError as e:
        print(f"✗ CONNECTION ERROR: {str(e)}")
        return False
        
    except Exception as e:
        print(f"✗ ERROR: {str(e)}")
        return False


def check_proxy_settings():
    """Check if proxy settings are configured"""
    print("\n" + "=" * 60)
    print("TEST 4: Checking Proxy Settings")
    print("=" * 60)
    
    import os
    
    proxy_vars = ['HTTP_PROXY', 'HTTPS_PROXY', 'http_proxy', 'https_proxy', 'NO_PROXY', 'no_proxy']
    found_proxy = False
    
    for var in proxy_vars:
        value = os.getenv(var)
        if value:
            print(f"  {var} = {value}")
            found_proxy = True
    
    if not found_proxy:
        print("  No proxy environment variables found")
    
    return found_proxy


def main():
    print("\n" + "=" * 60)
    print("Power BI Connection Diagnostic Test")
    print("=" * 60 + "\n")
    
    results = []
    
    # Check proxy
    has_proxy = check_proxy_settings()
    
    # Run tests
    results.append(("Azure AD Basic", test_azure_ad_connection()))
    results.append(("Azure AD Token Endpoint", test_azure_ad_token_endpoint()))
    results.append(("Power BI API", test_powerbi_api()))
    
    # Summary
    print("\n" + "=" * 60)
    print("SUMMARY")
    print("=" * 60)
    
    for test_name, result in results:
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"  {status}: {test_name}")
    
    all_passed = all(result for _, result in results)
    
    if not all_passed:
        print("\n⚠ ISSUES DETECTED:")
        print("  - SSL/TLS handshake is timing out")
        print("  - This is likely due to:")
        print("    1. Firewall/Proxy inspecting SSL traffic")
        print("    2. Network latency issues")
        print("    3. SSL certificate validation problems")
        print("\n  RECOMMENDATIONS:")
        if has_proxy:
            print("    - Configure requests library to use proxy")
        else:
            print("    - Check if corporate proxy is required")
        print("    - Increase timeout in Airflow task")
        print("    - Contact network admin to whitelist Microsoft domains")
    
    return 0 if all_passed else 1


if __name__ == "__main__":
    sys.exit(main())

