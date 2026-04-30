#!/usr/bin/env python3

import argparse
import time
import subprocess
import requests
import socket
import random
import string


# ======================
# PAYLOAD GENERATOR
# ======================
def generate_payload(mode, size, custom_data):
    if mode == "random":
        return ''.join(random.choices(string.ascii_letters + string.digits, k=size)).encode()

    elif mode == "fixed":
        return ("A" * size).encode()

    elif mode == "sqli":
        return "username=1=1&password=test".encode()

    elif mode == "custom":
        return custom_data.encode()

    return b"test"


# ======================
# STATUS HELPER
# ======================
def print_status(success):
    if success:
        print("✅ ACCEPT")
    else:
        print("❌ DROP / TIMEOUT")


# ======================
# ICMP
# ======================
def icmp(target, count, interval):
    for i in range(count):
        print(f"[ICMP] {target} ({i+1}/{count})", end=" ")

        result = subprocess.run(
            ["ping", "-c", "1", target],
            stdout=subprocess.DEVNULL
        )

        print_status(result.returncode == 0)
        time.sleep(interval)


# ======================
# HTTP GET
# ======================
def http_get(target, count, interval):
    url = f"http://{target}"

    for i in range(count):
        print(f"[HTTP-GET] {url} ({i+1}/{count})", end=" ")

        try:
            r = requests.get(url, timeout=3)
            print_status(r.status_code < 400)
        except:
            print("❌ TIMEOUT / BLOCKED")

        time.sleep(interval)


# ======================
# HTTP POST
# ======================
def http_post(target, count, interval, payload):
    url = f"http://{target}/login.php"

    for i in range(count):
        print(f"[HTTP-POST] {url} ({i+1}/{count})", end=" ")

        try:
            r = requests.post(url, data=payload, timeout=3)
            print_status(r.status_code < 400)
        except:
            print("❌ TIMEOUT / BLOCKED")

        time.sleep(interval)


# ======================
# TCP
# ======================
def tcp_send(target, port, count, interval, payload, recv=False):
    for i in range(count):
        print(f"[TCP] {target}:{port} ({i+1}/{count})", end=" ")

        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            s.settimeout(3)
            s.connect((target, port))
            s.sendall(payload)

            if recv:
                try:
                    s.recv(1024)
                except:
                    pass

            s.close()
            print("✅ ACCEPT")

        except socket.timeout:
            print("❌ TIMEOUT")

        except Exception:
            print("❌ BLOCKED / REFUSED")

        time.sleep(interval)


# ======================
# UDP
# ======================
def udp_send(target, port, count, interval, payload):
    for i in range(count):
        print(f"[UDP] {target}:{port} ({i+1}/{count})", end=" ")

        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            s.settimeout(2)

            s.sendto(payload, (target, port))

            # coba terima response (optional)
            try:
                s.recvfrom(1024)
                print("✅ RESPONSE")
            except socket.timeout:
                print("⚠️ SENT (no response)")

            s.close()

        except Exception:
            print("❌ ERROR")

        time.sleep(interval)


# ======================
# MAIN
# ======================
def main():
    parser = argparse.ArgumentParser(description="Traffic Generator with Status")

    parser.add_argument("--type", required=True,
                        choices=["icmp", "http-get", "http-post", "tcp", "udp"])

    parser.add_argument("--target", required=True)
    parser.add_argument("--port", type=int, default=80)
    parser.add_argument("--count", type=int, default=5)
    parser.add_argument("--interval", type=float, default=1)

    parser.add_argument("--payload", default="random",
                        choices=["random", "fixed", "sqli", "custom"])

    parser.add_argument("--size", type=int, default=32)
    parser.add_argument("--data", default="test123")
    parser.add_argument("--recv", action="store_true")

    args = parser.parse_args()

    payload = generate_payload(args.payload, args.size, args.data)

    if args.type == "icmp":
        icmp(args.target, args.count, args.interval)

    elif args.type == "http-get":
        http_get(args.target, args.count, args.interval)

    elif args.type == "http-post":
        http_post(args.target, args.count, args.interval, payload)

    elif args.type == "tcp":
        tcp_send(args.target, args.port, args.count, args.interval, payload, args.recv)

    elif args.type == "udp":
        udp_send(args.target, args.port, args.count, args.interval, payload)


if __name__ == "__main__":
    main()