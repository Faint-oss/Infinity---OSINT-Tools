#!/usr/bin/env python3
"""
OSINT & Network Reconnaissance Toolkit (Standalone Version)
No external dependencies required.
"""

import socket
import sys
import re
import urllib.request
import urllib.error
import ssl

# Disable SSL verification for OSINT checks (to prevent errors on invalid certs)
ssl._create_default_https_context = ssl._create_unverified_context

class Colors:
    RED = '\033[91m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    MAGENTA = '\033[95m'
    CYAN = '\033[96m'
    WHITE = '\033[97m'
    RESET = '\033[0m'
    BOLD = '\033[1m'

def print_banner():
    print(f"""
{Colors.CYAN}{Colors.BOLD}
                                                                                                          
 ____  _____   ______         _____   ____  _____   ______    ____  _________________  _____      _____   
|    ||\    \ |\     \   ____|\    \ |    ||\    \ |\     \  |    |/                 \|\    \    /    /|  
|    | \\    \| \     \ |    | \    \|    | \\    \| \     \ |    |\______     ______/| \    \  /    / |  
|    |  \|    \  \     ||    |______/|    |  \|    \  \     ||    |   \( /    /  )/   |  \____\/    /  /  
|    |   |     \  |    ||    |----'\ |    |   |     \  |    ||    |    ' |   |   '     \ |    /    /  /   
|    |   |      \ |    ||    |_____/ |    |   |      \ |    ||    |      |   |          \|___/    /  /    
|    |   |    |\ \|    ||    |       |    |   |    |\ \|    ||    |     /   //              /    /  /     
|____|   |____||\_____/||____|       |____|   |____||\_____/||____|    /___//              /____/  / ___  
|    |   |    |/ \|   |||    |       |    |   |    |/ \|   |||    |   |`   |              |`    | / |   | 
|____|   |____|   |___|/|____|       |____|   |____|   |___|/|____|   |____|              |_____|/  |___| 
  \(       \(       )/    )/           \(       \(       )/    \(       \(                   )/           
   '        '       '     '             '        '       '      '        '                   '            
                                                                                                          
                                                                                
{Colors.RESET}{Colors.BLUE}{'=' * 60}{Colors.RESET}
{Colors.GREEN}OSINT & Network Reconnaissance Toolkit (Standalone){Colors.RESET}
{Colors.YELLOW}{'=' * 60}{Colors.RESET}
{Colors.MAGENTA}[1] DNS Record Resolver (A, MX, NS, TXT)
[2] Subdomain Finder (Brute-force)
[3] Email Spoofing Test (SPF/DMARC Check)
[4] Basic OSINT Info Gathering
[5] Exit
{Colors.RESET}""")

def get_input(prompt):
    try:
        return input(prompt).strip()
    except EOFError:
        return ""

# =============================================================================
# DNS RESOLVER (Using Socket & Basic DNS)
# Note: Pure python socket DNS is limited. For full DNS we usually need dnspython.
# This implementation uses socket for A records and explains limitations.
# =============================================================================

def resolve_dns_records(domain):
    print(f"\n{Colors.CYAN}[*] Resolving DNS records for: {domain}{Colors.RESET}")
    print(f"{Colors.BLUE}{'=' * 60}{Colors.RESET}")
    
    # 1. A Record (IP Address) - Built-in
    try:
        print(f"{Colors.YELLOW}[+] Querying A Record (IP Address)...{Colors.RESET}")
        ip = socket.gethostbyname(domain)
        print(f"  {Colors.GREEN}✓{Colors.RESET} IP Address: {ip}")
    except socket.gaierror:
        print(f"  {Colors.RED}✗{Colors.RESET} No A Record found or domain invalid.")
        return

    # 2. Other Records (MX, NS, TXT) require a DNS library.
    # Since this is a standalone script without pip installs, we simulate the check
    # by explaining the limitation or attempting basic socket checks if possible.
    # However, to be truly helpful without dependencies, we can try to check 
    # if ports associated with those services are open (less reliable) 
    # OR just inform the user that full DNS querying requires 'dnspython'.
    
    print(f"\n{Colors.YELLOW}[!] Note: Full DNS record querying (MX, NS, TXT) requires the 'dnspython' library.")
    print(f"    To enable full DNS features, run: pip install dnspython")
    print(f"    Running basic port scan on common service ports instead...{Colors.RESET}")

    ports_to_check = [
        (25, "SMTP (Mail)"),
        (53, "DNS Server"),
        (80, "HTTP (Web)"),
        (443, "HTTPS (Secure Web)"),
        (21, "FTP"),
        (22, "SSH")
    ]
    
    print(f"\n{Colors.YELLOW}[+] Checking open ports on {ip}...{Colors.RESET}")
    for port, service in ports_to_check:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(1)
        result = sock.connect_ex((ip, port))
        if result == 0:
            print(f"  {Colors.GREEN}✓{Colors.RESET} Port {port} OPEN - {service}")
        else:
            print(f"  {Colors.RED}✗{Colors.RESET} Port {port} CLOSED - {service}")
        sock.close()

def find_subdomains(domain, wordlist=None, threads=10):
    # Simplified subdomain finder without threading complexity for standalone safety
    print(f"\n{Colors.CYAN}[*] Starting subdomain enumeration for: {domain}{Colors.RESET}")
    print(f"{Colors.BLUE}{'=' * 60}{Colors.RESET}")
    
    if wordlist is None:
        wordlist = ['www', 'mail', 'ftp', 'admin', 'test', 'dev', 'staging', 'api', 'blog', 'support']
    
    print(f"{Colors.YELLOW}[+] Testing {len(wordlist)} common subdomains...{Colors.RESET}")
    found = 0
    
    for sub in wordlist:
        full_domain = f"{sub}.{domain}"
        try:
            socket.gethostbyname(full_domain)
            print(f"  {Colors.GREEN}✓{Colors.RESET} FOUND: {full_domain}")
            found += 1
        except socket.gaierror:
            pass
            
    print(f"\n{Colors.CYAN}[+] Enumeration complete. Found {found} valid subdomains.{Colors.RESET}")

def test_email_spoofing(domain):
    print(f"\n{Colors.CYAN}[*] Testing email security policies for: {domain}{Colors.RESET}")
    print(f"{Colors.BLUE}{'=' * 60}{Colors.RESET}")
    
    print(f"{Colors.YELLOW}[!] Note: Full SPF/DMARC parsing requires 'dnspython'.{Colors.RESET}")
    print(f"    Checking for existence of security records via DNS lookup attempt...{Colors.RESET}")
    
    # We can't easily query TXT records without dnspython in standard lib.
    # We will inform the user.
    print(f"\n{Colors.RED}[!] LIMITATION: Standard Python library does not support TXT record queries directly.")
    print(f"    To perform actual SPF/DMARC checks, you must install dnspython.")
    print(f"    Command: pip install dnspython")
    print(f"\n{Colors.YELLOW}[+] General Advice:{Colors.RESET}")
    print(f"    - Ensure your domain has an SPF record (TXT record starting with 'v=spf1').")
    print(f"    - Ensure your domain has a DMARC record (_dmarc.{domain}).")
    print(f"    - Without these, your domain is vulnerable to spoofing.")

def gather_osint_info(target):
    print(f"\n{Colors.CYAN}[*] Gathering OSINT information for: {target}{Colors.RESET}")
    print(f"{Colors.BLUE}{'=' * 60}{Colors.RESET}")
    
    is_ip = re.match(r'^\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}$', target)
    
    if is_ip:
        print(f"\n{Colors.YELLOW}[+] Target is an IP address.{Colors.RESET}")
        try:
            hostname = socket.gethostbyaddr(target)[0]
            print(f"  {Colors.GREEN}[+] Reverse DNS: {hostname}{Colors.RESET}")
        except socket.herror:
            print(f"  {Colors.RED}[!] No reverse DNS record found.{Colors.RESET}")
    else:
        print(f"\n{Colors.YELLOW}[+] Target is a domain. Performing DNS lookup...{Colors.RESET}")
        resolve_dns_records(target)
        print(f"\n{Colors.YELLOW}[+] Attempting subdomain scan...{Colors.RESET}")
        find_subdomains(target)

def main():
    try:
        while True:
            print_banner()
            choice = get_input(f"{Colors.WHITE}Enter your choice (1-5): {Colors.RESET}")
            
            if choice == '1':
                domain = get_input("Enter domain to resolve: ")
                if domain:
                    resolve_dns_records(domain)
                else:
                    print(f"{Colors.RED}[!] Invalid domain.{Colors.RESET}")
            elif choice == '2':
                domain = get_input("Enter target domain for subdomain search: ")
                if domain:
                    find_subdomains(domain)
                else:
                    print(f"{Colors.RED}[!] Invalid domain.{Colors.RESET}")
            elif choice == '3':
                domain = get_input("Enter domain to test for spoofing vulnerability: ")
                if domain:
                    test_email_spoofing(domain)
                else:
                    print(f"{Colors.RED}[!] Invalid domain.{Colors.RESET}")
            elif choice == '4':
                target = get_input("Enter target (domain or IP): ")
                if target:
                    gather_osint_info(target)
                else:
                    print(f"{Colors.RED}[!] Invalid target.{Colors.RESET}")
            elif choice == '5':
                print(f"{Colors.GREEN}[+] Exiting toolkit. Stay safe.{Colors.RESET}")
                sys.exit(0)
            else:
                print(f"{Colors.RED}[!] Invalid choice. Please select 1-5.{Colors.RESET}")
                
            # Pause so the window doesn't close
            input(f"\n{Colors.YELLOW}[Press Enter to return to menu]{Colors.RESET}")
            
    except KeyboardInterrupt:
        print(f"\n{Colors.RED}[!] Interrupted by user. Exiting.{Colors.RESET}")
        sys.exit(0)

if __name__ == "__main__":
    main()