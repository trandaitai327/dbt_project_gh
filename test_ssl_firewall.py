#!/usr/bin/env python3
"""
Detailed SSL and Firewall Detection Test
Checks if firewall/network is inspecting or blocking SSL traffic
"""
import ssl
import socket
import time
import sys
import requests
from urllib.parse import urlparse

def test_ssl_handshake_detailed():
    """Test SSL handshake with detailed timing"""
    print("=" * 70)
    print("TEST 1: Detailed SSL Handshake Test")
    print("=" * 70)
    
    hostname = "login.microsoftonline.com"
    port = 443
    
    print(f"Testing SSL handshake to {hostname}:{port}")
    print("-" * 70)
    
    try:
        # Create socket
        print("Step 1: Creating TCP socket...")
        start_time = time.time()
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(15)
        
        # Connect TCP
        print("Step 2: Establishing TCP connection...")
        tcp_start = time.time()
        sock.connect((hostname, port))
        tcp_time = time.time() - tcp_start
        print(f"  ✓ TCP connection established in {tcp_time:.2f} seconds")
        
        # Create SSL context
        print("Step 3: Creating SSL context...")
        context = ssl.create_default_context()
        context.check_hostname = True
        context.verify_mode = ssl.CERT_REQUIRED
        
        # SSL Handshake
        print("Step 4: Starting SSL handshake...")
        ssl_start = time.time()
        ssock = context.wrap_socket(sock, server_hostname=hostname)
        ssl_time = time.time() - ssl_start
        total_time = time.time() - start_time
        
        print(f"  ✓ SSL handshake completed in {ssl_time:.2f} seconds")
        print(f"  ✓ Total time: {total_time:.2f} seconds")
        print(f"  ✓ Protocol: {ssock.version()}")
        print(f"  ✓ Cipher: {ssock.cipher()[0]}")
        print(f"  ✓ Certificate verified: Yes")
        
        ssock.close()
        return True, ssl_time
        
    except socket.timeout:
        print(f"  ✗ TIMEOUT: SSL handshake timed out after 15 seconds")
        print(f"  ⚠ This indicates firewall/network is blocking or inspecting SSL")
        return False, None
    except ssl.SSLError as e:
        print(f"  ✗ SSL ERROR: {str(e)}")
        print(f"  ⚠ This may indicate SSL inspection or certificate issues")
        return False, None
    except Exception as e:
        print(f"  ✗ ERROR: {str(e)}")
        return False, None


def test_ssl_with_different_ciphers():
    """Test SSL with different cipher suites"""
    print("\n" + "=" * 70)
    print("TEST 2: SSL Cipher Suite Test")
    print("=" * 70)
    
    hostname = "login.microsoftonline.com"
    port = 443
    
    # Test different TLS versions
    tls_versions = [
        (ssl.PROTOCOL_TLSv1_2, "TLSv1.2"),
        (ssl.PROTOCOL_TLS, "TLS (auto)"),
    ]
    
    results = []
    for protocol, name in tls_versions:
        try:
            print(f"\nTesting {name}...")
            start_time = time.time()
            
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(10)
            sock.connect((hostname, port))
            
            context = ssl.SSLContext(protocol)
            context.check_hostname = True
            context.verify_mode = ssl.CERT_REQUIRED
            
            ssock = context.wrap_socket(sock, server_hostname=hostname)
            elapsed = time.time() - start_time
            
            print(f"  ✓ {name} handshake successful in {elapsed:.2f}s")
            print(f"    Cipher: {ssock.cipher()[0]}")
            results.append((name, True, elapsed))
            
            ssock.close()
            
        except Exception as e:
            print(f"  ✗ {name} failed: {str(e)}")
            results.append((name, False, None))
    
    return results


def test_http_vs_https():
    """Compare HTTP vs HTTPS to detect SSL-specific blocking"""
    print("\n" + "=" * 70)
    print("TEST 3: HTTP vs HTTPS Comparison")
    print("=" * 70)
    
    # Test HTTP (should fail but show if it's just SSL issue)
    print("\nTesting HTTP (port 80)...")
    try:
        start_time = time.time()
        response = requests.get("http://login.microsoftonline.com/", timeout=10, allow_redirects=False)
        http_time = time.time() - start_time
        print(f"  ✓ HTTP connection successful in {http_time:.2f}s (Status: {response.status_code})")
        http_works = True
    except Exception as e:
        print(f"  ✗ HTTP connection failed: {str(e)}")
        http_works = False
    
    # Test HTTPS
    print("\nTesting HTTPS (port 443)...")
    try:
        start_time = time.time()
        response = requests.get("https://login.microsoftonline.com/", timeout=10)
        https_time = time.time() - start_time
        print(f"  ✓ HTTPS connection successful in {https_time:.2f}s (Status: {response.status_code})")
        https_works = True
    except requests.exceptions.Timeout:
        print(f"  ✗ HTTPS connection TIMEOUT (SSL handshake issue)")
        https_works = False
        https_time = None
    except Exception as e:
        print(f"  ✗ HTTPS connection failed: {str(e)}")
        https_works = False
        https_time = None
    
    if http_works and not https_works:
        print("\n  ⚠ DIAGNOSIS: HTTP works but HTTPS fails = SSL/TLS is being blocked or inspected")
    elif not http_works and not https_works:
        print("\n  ⚠ DIAGNOSIS: Both HTTP and HTTPS fail = General network blocking")
    elif http_works and https_works:
        print("\n  ✓ DIAGNOSIS: Both HTTP and HTTPS work = No blocking detected")
    
    return http_works, https_works


def test_proxy_detection():
    """Detect if there's a transparent proxy"""
    print("\n" + " " * 70)
    print("TEST 4: Proxy Detection")
    print("=" * 70)
    
    import os
    
    # Check environment variables
    proxy_vars = ['HTTP_PROXY', 'HTTPS_PROXY', 'http_proxy', 'https_proxy']
    found_proxy = False
    
    for var in proxy_vars:
        value = os.getenv(var)
        if value:
            print(f"  Found {var} = {value}")
            found_proxy = True
    
    # Check system proxy settings
    try:
        import urllib.request
        proxy_handler = urllib.request.getproxies()
        if proxy_handler:
            print(f"  System proxies detected: {proxy_handler}")
            found_proxy = True
    except:
        pass
    
    # Test if requests library detects proxy
    try:
        session = requests.Session()
        if session.proxies:
            print(f"  Requests session proxies: {session.proxies}")
            found_proxy = True
    except:
        pass
    
    if not found_proxy:
        print("  No explicit proxy configuration found")
        print("  ⚠ However, transparent proxy may still exist (check firewall logs)")
    
    return found_proxy


def test_dns_vs_ip():
    """Test if DNS resolution is the issue"""
    print("\n" + "=" * 70)
    print("TEST 5: DNS vs Direct IP Test")
    print("=" * 70)
    
    import socket
    
    # Resolve DNS
    print("Resolving DNS...")
    try:
        ip_addresses = socket.gethostbyname_ex("login.microsoftonline.com")
        print(f"  Resolved IPs: {ip_addresses[2]}")
        test_ip = ip_addresses[2][0]
    except Exception as e:
        print(f"  ✗ DNS resolution failed: {e}")
        return False
    
    # Test connection to IP directly
    print(f"\nTesting direct connection to IP {test_ip}...")
    try:
        start_time = time.time()
        response = requests.get(
            f"https://{test_ip}/",
            timeout=10,
            headers={"Host": "login.microsoftonline.com"},
            verify=True
        )
        ip_time = time.time() - start_time
        print(f"  ✓ Direct IP connection successful in {ip_time:.2f}s")
        return True
    except requests.exceptions.SSLError as e:
        print(f"  ✗ SSL Error with direct IP: {e}")
        print(f"  ⚠ This is expected (certificate name mismatch)")
        return False
    except requests.exceptions.Timeout:
        print(f"  ✗ Direct IP connection TIMEOUT")
        print(f"  ⚠ This suggests network/firewall blocking, not DNS issue")
        return False
    except Exception as e:
        print(f"  ✗ Direct IP connection failed: {e}")
        return False


def test_ssl_inspection_detection():
    """Detect signs of SSL inspection"""
    print("\n" + "=" * 70)
    print("TEST 6: SSL Inspection Detection")
    print("=" * 70)
    
    hostname = "login.microsoftonline.com"
    port = 443
    
    try:
        # Get certificate
        context = ssl.create_default_context()
        with socket.create_connection((hostname, port), timeout=10) as sock:
            with context.wrap_socket(sock, server_hostname=hostname) as ssock:
                cert = ssock.getpeercert()
                
                print("Certificate Information:")
                print(f"  Subject: {dict(x[0] for x in cert['subject'])}")
                print(f"  Issuer: {dict(x[0] for x in cert['issuer'])}")
                
                issuer = dict(x[0] for x in cert['issuer'])
                issuer_name = issuer.get('organizationName', '')
                
                # Check for common SSL inspection tools
                ssl_inspection_indicators = [
                    'bluecoat', 'symantec', 'forcepoint', 'palo alto',
                    'fortinet', 'checkpoint', 'cisco', 'zscaler',
                    'sophos', 'barracuda', 'mcafee'
                ]
                
                issuer_lower = issuer_name.lower()
                for indicator in ssl_inspection_indicators:
                    if indicator in issuer_lower:
                        print(f"\n  ⚠⚠⚠ WARNING: SSL Inspection Detected!")
                        print(f"  Certificate issuer '{issuer_name}' suggests SSL inspection/proxy")
                        print(f"  This can cause SSL handshake delays or failures")
                        return True
                
                print(f"\n  ✓ Certificate appears to be from Microsoft (not intercepted)")
                return False
                
    except Exception as e:
        print(f"  ✗ Could not check certificate: {e}")
        return None


def main():
    print("\n" + "=" * 70)
    print("SSL & Firewall Detection Test Suite")
    print("=" * 70 + "\n")
    
    results = {}
    
    # Run all tests
    results['ssl_handshake'] = test_ssl_handshake_detailed()
    results['cipher_test'] = test_ssl_with_different_ciphers()
    results['http_vs_https'] = test_http_vs_https()
    results['proxy'] = test_proxy_detection()
    results['dns_vs_ip'] = test_dns_vs_ip()
    results['ssl_inspection'] = test_ssl_inspection_detection()
    
    # Summary
    print("\n" + "=" * 70)
    print("SUMMARY & DIAGNOSIS")
    print("=" * 70)
    
    ssl_works, ssl_time = results['ssl_handshake']
    http_works, https_works = results['http_vs_https']
    ssl_inspection = results['ssl_inspection']
    
    if not ssl_works:
        print("\n❌ SSL Handshake FAILED")
        print("\nPossible causes:")
        print("  1. Firewall blocking SSL/TLS traffic")
        print("  2. SSL inspection causing handshake delays")
        print("  3. Network latency issues")
        print("  4. Corporate proxy requiring configuration")
        
        if ssl_inspection:
            print("\n⚠ SSL INSPECTION DETECTED!")
            print("  Your network is likely using SSL inspection/proxy.")
            print("  Solutions:")
            print("    - Configure requests to use corporate proxy")
            print("    - Whitelist Microsoft domains in firewall")
            print("    - Increase timeout significantly (5-10 minutes)")
        
        if http_works and not https_works:
            print("\n⚠ HTTP works but HTTPS fails = SSL-specific blocking")
        
    else:
        print(f"\n✓ SSL Handshake SUCCESSFUL (took {ssl_time:.2f}s)")
        if ssl_time > 5:
            print(f"⚠ Warning: SSL handshake is slow ({ssl_time:.2f}s)")
            print("  This may still cause timeouts in production")
    
    print("\n" + "=" * 70)
    
    return 0 if ssl_works else 1


if __name__ == "__main__":
    sys.exit(main())

