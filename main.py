import sys
import socket

# to run this program just python main.py <ip address>

def is_valid_ipv4(ip: str) -> bool:
    parts = ip.split(".")
    if len(parts) != 4:
        return False
    for p in parts:
        if not p.isdigit():
            return False
        n = int(p)
        if n < 0 or n > 255:
            return False
    return True

def port_scanner(target: str, lower_limit: int, upper_limit: int) -> None:
    try:
        socket.setdefaulttimeout(1)

        for port in range(lower_limit, upper_limit + 1):
            sckt = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            result = sckt.connect_ex((target, port))

            if result == 0:
                print(f"Port {port} is open")
            else:
                print(f"Port {port} is closed")

            sckt.close()

    except KeyboardInterrupt:
        print("\nExiting scanner....")
        sys.exit()

    except socket.gaierror:
        print("Hostname could not be resolved")
        sys.exit()

    except socket.error:
        print("Socket error. Could not reach the server")
        sys.exit()

    except Exception as e:
        print(f"Unexpected error occurred: {e}")

def main():
    if len(sys.argv) != 2:
        print("Usage: python scanner.py <ipv4_address>")
        sys.exit(1)

    target = sys.argv[1]

    if not is_valid_ipv4(target):
        print("Invalid IP address")
        sys.exit(1)

    port_scanner(target, lower_limit=1, upper_limit=1024)

if __name__ == "__main__":
    main()
