import sys
import socket
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime

MAX_THREADS = 100
TIMEOUT = 1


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


def get_port_name(port: int) -> str:
    try:
        return socket.getservbyport(port)
    except OSError:
        return "unknown"


def scan_port(target: str, port: int) -> tuple[int, str, str]:
    sckt = None

    try:
        sckt = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sckt.settimeout(TIMEOUT)

        result = sckt.connect_ex((target, port))

        if result == 0:
            banner = "No banner"
            try:
                sckt.settimeout(0.5)
                data = sckt.recv(1024)
                if data:
                    banner = data.decode(errors="ignore").strip()
                    if not banner:
                        banner = "Empty banner"
            except Exception:
                banner = "No banner"

            return port, "OPEN", banner

        return port, "CLOSED", ""

    except Exception as exc:
        return port, "ERROR", str(exc)

    finally:
        if sckt:
            sckt.close()


def port_scanner(target: str, lower_limit: int, upper_limit: int) -> tuple[list, list, list]:
    print(f"\nScanning {target} from port {lower_limit} to {upper_limit}...\n")

    open_ports = []
    closed_ports = []
    error_ports = []

    with ThreadPoolExecutor(max_workers=MAX_THREADS) as executor:
        futures = [
            executor.submit(scan_port, target, port)
            for port in range(lower_limit, upper_limit + 1)
        ]

        for future in as_completed(futures):
            port, status, detail = future.result()

            if status == "OPEN":
                service_name = get_port_name(port)
                line = f"Port {port:<5} | OPEN   | Service: {service_name:<10} | Banner: {detail}"
                print(line)
                open_ports.append((port, line))

            elif status == "CLOSED":
                service_name = get_port_name(port)
                line = f"Port {port:<5} | CLOSED | Service: {service_name}"
                print(line)
                closed_ports.append((port, line))

            else:
                line = f"Port {port:<5} | ERROR  | {detail}"
                print(line)
                error_ports.append((port, line))

    open_ports.sort(key=lambda item: item[0])
    closed_ports.sort(key=lambda item: item[0])
    error_ports.sort(key=lambda item: item[0])

    return open_ports, closed_ports, error_ports


def save_results(target: str, open_ports: list, closed_ports: list, error_ports: list) -> None:
    now = datetime.now()
    date_str = now.strftime("%Y-%m-%d")
    time_str = now.strftime("%H:%M:%S")

    filename = f"scan_{target}_{date_str}.txt"

    with open(filename, "a", encoding="utf-8") as f:
        f.write("=" * 80 + "\n")
        f.write(f"SCAN TARGET : {target}\n")
        f.write(f"SCAN DATE   : {date_str}\n")
        f.write(f"SCAN TIME   : {time_str}\n")
        f.write("=" * 80 + "\n\n")

        f.write(f"SUMMARY\n")
        f.write(f"  Open ports   : {len(open_ports)}\n")
        f.write(f"  Closed ports : {len(closed_ports)}\n")
        f.write(f"  Error ports  : {len(error_ports)}\n\n")

        f.write("-" * 80 + "\n")
        f.write("OPEN PORTS\n")
        f.write("-" * 80 + "\n")
        if open_ports:
            for _, line in open_ports:
                f.write(line + "\n")
        else:
            f.write("No open ports found.\n")
        f.write("\n")

        f.write("-" * 80 + "\n")
        f.write("CLOSED PORTS\n")
        f.write("-" * 80 + "\n")
        if closed_ports:
            for _, line in closed_ports:
                f.write(line + "\n")
        else:
            f.write("No closed ports found.\n")
        f.write("\n")

        f.write("-" * 80 + "\n")
        f.write("ERROR PORTS\n")
        f.write("-" * 80 + "\n")
        if error_ports:
            for _, line in error_ports:
                f.write(line + "\n")
        else:
            f.write("No error ports found.\n")
        f.write("\n\n")

    print(f"\nResults saved to {filename}")


def main() -> None:
    if len(sys.argv) != 2:
        print("Usage: python scanner.py <ipv4_address>")
        sys.exit(1)

    target = sys.argv[1]

    if not is_valid_ipv4(target):
        print("Invalid IP address")
        sys.exit(1)

    try:
        open_ports, closed_ports, error_ports = port_scanner(
            target=target,
            lower_limit=1,
            upper_limit=1024
        )
        save_results(target, open_ports, closed_ports, error_ports)

    except KeyboardInterrupt:
        print("\nExiting scanner...")
        sys.exit()

    except socket.gaierror:
        print("Hostname could not be resolved")
        sys.exit()

    except socket.error:
        print("Socket error. Could not reach the server")
        sys.exit()

    except Exception as exc:
        print(f"Unexpected error occurred: {exc}")
        sys.exit(1)


if __name__ == "__main__":
    main()