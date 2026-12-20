#!/usr/bin/env python3
"""Simple multithreaded TCP port scanner."""

from __future__ import annotations

import argparse
import socket
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass
from typing import Iterable


@dataclass(frozen=True)
class ScanResult:
    port: int
    is_open: bool
    service: str = ""


def parse_ports(spec: str) -> list[int]:
    """Parse port specification like: 22,80,443,8000-8010"""
    ports: set[int] = set()
    for part in spec.split(","):
        part = part.strip()
        if not part:
            continue
        if "-" in part:
            start_s, end_s = part.split("-", 1)
            start = int(start_s)
            end = int(end_s)
            if start > end:
                start, end = end, start
            for p in range(start, end + 1):
                ports.add(p)
        else:
            ports.add(int(part))

    out = sorted(p for p in ports if 1 <= p <= 65535)
    if not out:
        raise ValueError("No valid ports provided")
    return out


def resolve_target(target: str) -> str:
    try:
        return socket.gethostbyname(target)
    except socket.gaierror as exc:
        raise ValueError(f"Could not resolve target '{target}': {exc}") from exc


def guess_service(port: int) -> str:
    try:
        return socket.getservbyport(port, "tcp")
    except OSError:
        return ""


def scan_port(ip: str, port: int, timeout: float) -> ScanResult:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.settimeout(timeout)
        try:
            result = sock.connect_ex((ip, port))
        except (socket.timeout, OSError):
            return ScanResult(port=port, is_open=False)
    if result == 0:
        return ScanResult(port=port, is_open=True, service=guess_service(port))
    return ScanResult(port=port, is_open=False)


def scan_ports(
    ip: str,
    ports: Iterable[int],
    timeout: float,
    workers: int,
) -> list[ScanResult]:
    results: list[ScanResult] = []
    port_list = list(ports)
    max_workers = max(1, min(workers, len(port_list)))
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        futures = {executor.submit(scan_port, ip, port, timeout): port for port in port_list}
        for future in as_completed(futures):
            results.append(future.result())
    results.sort(key=lambda r: r.port)
    return results


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Simple TCP port scanner (for hosts you own or are authorized to test)."
    )
    parser.add_argument("target", help="Target hostname or IP address")
    parser.add_argument(
        "-p",
        "--ports",
        default="1-1024",
        help="Ports to scan (e.g. 22,80,443 or 1-1024). Default: 1-1024",
    )
    parser.add_argument(
        "-t",
        "--timeout",
        type=float,
        default=0.5,
        help="Connection timeout in seconds (default: 0.5)",
    )
    parser.add_argument(
        "-w",
        "--workers",
        type=int,
        default=100,
        help="Number of concurrent workers (default: 100)",
    )
    parser.add_argument(
        "--open-only",
        action="store_true",
        help="Show only open ports",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.timeout <= 0:
        parser.error("--timeout must be greater than 0")
    if args.workers <= 0:
        parser.error("--workers must be greater than 0")

    try:
        ports = parse_ports(args.ports)
        ip = resolve_target(args.target)
    except ValueError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2

    print(f"Scanning {args.target} ({ip})")
    print(f"Ports: {len(ports)} | Timeout: {args.timeout}s | Workers: {args.workers}")
    print("-" * 50)

    try:
        results = scan_ports(ip, ports, timeout=args.timeout, workers=args.workers)
    except KeyboardInterrupt:
        print("\nScan interrupted by user.", file=sys.stderr)
        return 130

    open_results = [r for r in results if r.is_open]
    if args.open_only:
        display = open_results
    else:
        display = results

    for r in display:
        if r.is_open:
            service = f" ({r.service})" if r.service else ""
            print(f"[OPEN] {r.port}/tcp{service}")
        else:
            print(f"[CLOSED] {r.port}/tcp")

    print("-" * 50)
    print(f"Open ports: {len(open_results)}/{len(results)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
