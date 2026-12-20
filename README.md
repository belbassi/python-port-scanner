# Python Port Scanner

A simple multithreaded TCP port scanner written from scratch in Python.

> **Use responsibly:** Only scan hosts you own or have explicit permission to test.

## Features

- TCP connect scanning
- Port ranges and lists (e.g. `22,80,443,8000-8010`)
- Multithreaded scanning for faster results
- Configurable timeout and worker count
- `--open-only` mode to show only open ports
- Basic unit tests
- Makefile for common commands

## Requirements

- Python 3.10+ (standard library only)

## Usage

Run directly with Python:

```bash
python3 port_scanner.py scanme.nmap.org -p 22,80,443
```

Scan a range:

```bash
python3 port_scanner.py 127.0.0.1 -p 1-1024
```

Show only open ports:

```bash
python3 port_scanner.py 127.0.0.1 -p 1-1024 --open-only
```

Adjust timeout and workers:

```bash
python3 port_scanner.py 192.168.1.10 -p 1-65535 -t 0.3 -w 300 --open-only
```

## Makefile

Common commands:

```bash
make help
make run TARGET=127.0.0.1 PORTS=22,80,443
make scan TARGET=127.0.0.1 PORTS=1-1024
make test
make lint
```

## Project Structure

```text
.
├── Makefile
├── README.md
├── port_scanner.py
└── tests
    └── test_port_scanner.py
```

## Notes

- This scanner performs TCP connect scans (`connect_ex`), which are simple and portable but not stealthy.
- Service names are guessed from the local system's port/service database when available.
- Results can be affected by firewalls, filtering, and network latency.

## License

MIT
