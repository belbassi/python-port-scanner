.PHONY: help run scan test lint clean

PYTHON ?= python3
TARGET ?= 127.0.0.1
PORTS ?= 1-1024

help:
	@echo "Available targets:"
	@echo "  make run TARGET=example.com PORTS=22,80,443"
	@echo "  make scan TARGET=127.0.0.1 PORTS=1-1024"
	@echo "  make test"
	@echo "  make lint"
	@echo "  make clean"

run:
	$(PYTHON) port_scanner.py $(TARGET) -p $(PORTS)

scan:
	$(PYTHON) port_scanner.py $(TARGET) -p $(PORTS) --open-only

test:
	$(PYTHON) -m unittest discover -s tests -p "test_*.py" -v

lint:
	$(PYTHON) -m py_compile port_scanner.py tests/test_port_scanner.py

clean:
	find . -type d -name "__pycache__" -prune -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete
