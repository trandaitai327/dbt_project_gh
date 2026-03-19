#!/usr/bin/env python3
"""
Final test after whitelisting - test with actual Power BI credentials
"""
import requests
import time
import sys

def test_azure_ad_auth():
    """Test Azure AD authentication with actual credentials"""
    print("=" * 70)
    print("FINAL TEST: Azure AD Authentication")
    print("=" * 70)
    
    # You can set these via environment variables or use defaults
    import os
    tenant_id = os.getenv("POWER_BI_TENANT_ID", "9f099471-0720-426f-8f6c-52c1778c5d1e")
    client_id = os.getenv("POWER_BI_CLIENT_ID", "5b90edb8-a041-4c65-b72d-f92fbe843c85")
    client_secret = os.getenv("POWER_BI_CLIENT_SECRET", "das8Q~.cPBPSodewUX7DtGjIlmSZbt0cF18.ebrD")
    
    token_url = f"https://login.microsoftonline.com/{tenant_id}/oauth2/v2.0/token"
    
    token_data = {
        "grant_type": "client_credentials",
        "client_id": client_id,
        "client_secret": client_secret,
        "scope": "https://analysis.windows.net/powerbi/api/.default"
    }
    
    print(f"Testing authentication to: {token_url}")
    print(f"Timeout: 30 seconds")
    print("-" * 70)
    
    try:
        start_time = time.time()
        response = requests.post(token_url, data=token_data, timeout=30)
        elapsed = time.time() - start_time
        
        print(f"Response Status: {response.status_code}")
        print(f"Response Time: {elapsed:.2f} seconds")
        
        if response.status_code == 200:
            token_data = response.json()
            access_token = token_data.get("access_token", "")
            print(f"✓ Authentication SUCCESSFUL!")
            print(f"  Token received: {access_token[:50]}...")
            print(f"  Token type: {token_data.get('token_type', 'N/A')}")
            print(f"  Expires in: {token_data.get('expires_in', 'N/A')} seconds")
            return True, access_token
        else:
            print(f"✗ Authentication FAILED")
            print(f"  Response: {response.text[:200]}")
            return False, None
            
    except requests.exceptions.Timeout:
        print(f"✗ TIMEOUT: Connection timed out after 30 seconds")
        return False, None
    except Exception as e:
        print(f"✗ ERROR: {str(e)}")
        return False, None


def test_powerbi_refresh(access_token):
    """Test Power BI dataset refresh"""
    print("\n" + "=" * 70)
    print("FINAL TEST: Power BI Dataset Refresh")
    print("=" * 70)
    
    workspace_id = "974c50a4-a661-4488-a928-50d8c26cfe4e"
    dataset_id = "cd9238f9-deb2-4164-8ac8-10a1fac31d65"
    
    refresh_url = f"https://api.powerbi.com/v1.0/myorg/groups/{workspace_id}/datasets/{dataset_id}/refreshes"
    
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }
    
    refresh_payload = {
        "notifyOption": "MailOnFailure"
    }
    
    print(f"Testing refresh for dataset: {dataset_id}")
    print(f"Timeout: 30 seconds")
    print("-" * 70)
    
    try:
        start_time = time.time()
        response = requests.post(refresh_url, headers=headers, json=refresh_payload, timeout=30)
        elapsed = time.time() - start_time
        
        print(f"Response Status: {response.status_code}")
        print(f"Response Time: {elapsed:.2f} seconds")
        
        if response.status_code in [200, 202]:
            print(f"✓ Power BI refresh triggered SUCCESSFULLY!")
            print(f"  Response: {response.text[:200]}")
            return True
        else:
            print(f"✗ Power BI refresh FAILED")
            print(f"  Response: {response.text[:200]}")
            return False
            
    except requests.exceptions.Timeout:
        print(f"✗ TIMEOUT: Connection timed out after 30 seconds")
        return False
    except Exception as e:
        print(f"✗ ERROR: {str(e)}")
        return False


def main():
    print("\n" + "=" * 70)
    print("FINAL POWER BI CONNECTION TEST (After Whitelisting)")
    print("=" * 70 + "\n")
    
    # Test 1: Azure AD Authentication
    auth_success, access_token = test_azure_ad_auth()
    
    if not auth_success:
        print("\n" + "=" * 70)
        print("SUMMARY: Authentication failed - cannot test Power BI refresh")
        print("=" * 70)
        return 1
    
    # Test 2: Power BI Refresh
    refresh_success = test_powerbi_refresh(access_token)
    
    # Final Summary
    print("\n" + "=" * 70)
    print("FINAL SUMMARY")
    print("=" * 70)
    
    if auth_success and refresh_success:
        print("✓✓✓ ALL TESTS PASSED! ✓✓✓")
        print("\nWhitelisting was successful!")
        print("Power BI integration should now work in Airflow.")
        return 0
    elif auth_success:
        print("✓ Authentication: SUCCESS")
        print("✗ Power BI Refresh: FAILED")
        print("\nAuthentication works, but refresh failed.")
        print("Check Power BI permissions and dataset ID.")
        return 1
    else:
        print("✗ Authentication: FAILED")
        print("\nAuthentication failed. Check credentials.")
        return 1


if __name__ == "__main__":
    sys.exit(main())

