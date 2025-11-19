# DNS Proxy Server

This is a simple DNS proxy server written in Python that filters DNS requests based on a list of blocked domains provided in a file.

## How it works

The server listens for DNS requests on `127.0.0.1:53`. When it receives a request, it extracts the domain name. If the domain name is found in the provided list of blocked domains, the request is dropped. Otherwise, the request is forwarded to a public DNS server (Google's 8.8.8.8), and the response is sent back to the client.

## Setup

1.  **Create a domain list file:**
    Create a text file (e.g., `domains.txt`) where each line contains a domain name to be blocked.

    Example `domains.txt`:
    ```
    example.com
    google.com
    ```

2.  **Run the server:**
    Execute the `server.py` script, providing the path to your domain list file as an argument:

    ```bash
    python server.py domains.txt
    ```

    The server will start and listen on `127.0.0.1:53`.

## Usage

To use this DNS proxy, you need to configure your operating system or network settings to use `127.0.0.1` as your primary DNS server.

### Linux

You can temporarily change your DNS server by editing `/etc/resolv.conf`.

```bash
sudo nano /etc/resolv.conf
```

Change the `nameserver` line to:

```
nameserver 127.0.0.1
```

**Note:** This change might be overwritten by NetworkManager or other network configuration tools. For a permanent change, you should configure your network adapter settings.

### macOS

1.  Go to `System Settings` > `Network`.
2.  Select your active network connection (e.g., Wi-Fi or Ethernet).
3.  Click `Details...` (or `Advanced...` on older macOS versions).
4.  Go to the `DNS` tab.
5.  Click the `+` button under "DNS Servers" and add `127.0.0.1`.
6.  Drag `127.0.0.1` to the top of the list.
7.  Click `OK` or `Apply`.

### Windows

1.  Open `Control Panel` > `Network and Sharing Center`.
2.  Click `Change adapter settings`.
3.  Right-click on your active network adapter (e.g., Wi-Fi or Ethernet) and select `Properties`.
4.  Select `Internet Protocol Version 4 (TCP/IPv4)` and click `Properties`.
5.  Select `Use the following DNS server addresses:`
6.  Set `Preferred DNS server:` to `127.0.0.1`.
7.  Click `OK` twice.

## Testing

After configuring your DNS settings and running the server, you can test it by trying to access a blocked domain (e.g., `example.com` if it's in your `domains.txt`) and a non-blocked domain.

You can use `dig` or `nslookup` for testing:

```bash
# Test a blocked domain
dig example.com @127.0.0.1

# Test a non-blocked domain
dig google.com @127.0.0.1
```

When `example.com` is blocked, `dig` should eventually time out or return no answer from `127.0.0.1`. For `google.com` (if not blocked), you should receive a normal DNS response.
