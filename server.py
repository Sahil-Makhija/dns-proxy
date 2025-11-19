
import socket
import sys
import re

def parse_adguard_rules(lines):
    exact_domains = set()
    regex_domains = []

    for line in lines:
        line = line.strip()
        if not line or line.startswith('!') or line.startswith('#'):
            continue

        # Remove unsupported options
        if '$' in line:
            line = line.split('$', 1)[0]

        if line.startswith('/') and line.endswith('/'):
            try:
                regex_domains.append(re.compile(line[1:-1]))
            except re.error as e:
                print(f"Error compiling regex: {line[1:-1]} - {e}")
        elif line.startswith('||') and line.endswith('^'):
            domain = line[2:-1]
            # Handle cases with wildcards in the domain
            if '*' in domain:
                regex = '(^|\\.)' + domain.replace('.', '\\.').replace('*', '.*') + '$'
            else:
                regex = '(^|\\.)' + re.escape(domain) + '$'
            try:
                regex_domains.append(re.compile(regex))
            except re.error as e:
                print(f"Error compiling regex: {regex} - {e}")
        else:
            # Handle plain domains and other simple rules
            if line.startswith('||'):
                line = line[2:]
            if line.endswith('^'):
                line = line[:-1]
            exact_domains.add(line)
            
    return list(exact_domains), regex_domains

def start_dns_proxy(blocked_domains, blocked_regexes):
    # Create a UDP socket
    proxy_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    proxy_socket.bind(('127.0.0.1', 53))

    print(f"DNS Proxy started on 127.0.0.1:53")

    while True:
        # Receive DNS query from client
        data, addr = proxy_socket.recvfrom(512)

        # Extract domain name from the DNS query
        domain = extract_domain_name(data)

        if domain:
            blocked = False
            # Check if the domain is in the blocked list
            if domain in blocked_domains:
                print(f"Blocking request for domain: {domain} (exact match)")
                blocked = True

            # Check if the domain matches any of the blocked regexes
            if not blocked:
                for regex in blocked_regexes:
                    if regex.search(domain):
                        print(f"Blocking request for domain: {domain} (regex match: {regex.pattern})")
                        blocked = True
                        break
            
            if blocked:
                # Don't respond to the client, effectively dropping the request
                continue

        print(f"Forwarding request for domain: {domain}")

        # Forward the DNS query to a public DNS server
        forward_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        forward_socket.sendto(data, ('8.8.8.8', 53))

        # Receive the DNS response from the public DNS server
        response, _ = forward_socket.recvfrom(512)

        # Send the DNS response back to the client
        proxy_socket.sendto(response, addr)

def extract_domain_name(data):
    # DNS query starts at byte 12
    # The domain name is a sequence of labels, each preceded by a length byte
    # The sequence ends with a null byte
    i = 12
    domain_parts = []
    try:
        while data[i] != 0:
            length = data[i]
            i += 1
            domain_parts.append(data[i:i+length].decode('utf-8'))
            i += length
        return '.'.join(domain_parts)
    except IndexError:
        print("Error: Malformed DNS query, could not extract domain name.")
        return None

if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("Usage: python server.py <domain_file>")
        sys.exit(1)
    
    blocklist_location = sys.argv[1]
    
    lines = []
    try:
        with open(blocklist_location, 'r') as f:
            lines = f.readlines()
    except FileNotFoundError:
        print(f"Error: Domain file '{blocklist_location}' not found.")
        sys.exit(1)

    blocked_domains, blocked_regexes = parse_adguard_rules(lines)
    start_dns_proxy(blocked_domains, blocked_regexes)
