# Requirements and Installation Guide

## System Requirements

### Minimum Requirements
- Python 3.8 or higher
- 2 GB RAM
- 100 MB disk space

### Recommended Requirements
- Python 3.10 or higher
- 4 GB RAM
- 500 MB disk space (for test vectors and examples)

## Installation

### 1. Clone or Download Project

```bash
cd /Users/sumapnair/Technology/IP/
git clone <repository-url> did_key_quantum_safe
cd did_key_quantum_safe
```

### 2. Create Virtual Environment (Recommended)

```bash
python3 -m venv venv
source venv/bin/activate  # On macOS/Linux
# or
venv\Scripts\activate  # On Windows
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Verify Installation

```bash
python -c "import pqcrypto; print('PQCrypto installed successfully')"
python examples/create_quantum_safe_did.py
```

## Dependencies

The project requires the following Python packages:

- **pqcrypto** - Post-quantum cryptography implementations
- **base58** - Base58 encoding for DIDs
- **cryptography** - Classical cryptography (for hybrid mode)
- **pytest** - Testing framework

## Platform Support

### Tested Platforms
-  macOS (Intel and Apple Silicon)
-  Linux (Ubuntu 20.04+, Debian 11+, RHEL 8+)
-  Windows 10/11

### Docker Support
Docker images available for consistent environments across platforms.

## Troubleshooting

### Installation Issues

**Problem**: `pip install pqcrypto` fails
**Solution**: Install build dependencies first:
```bash
# macOS
brew install cmake

# Ubuntu/Debian
sudo apt-get install build-essential cmake

# RHEL/CentOS
sudo yum install gcc cmake
```

**Problem**: Import errors
**Solution**: Verify Python version and reinstall:
```bash
python --version  # Should be 3.8+
pip install --upgrade pip
pip install --force-reinstall pqcrypto
```

## Next Steps

After installation:
1. Read [README.md](../README.md) for overview
2. Review [docs/quantum-threat-analysis.md](quantum-threat-analysis.md)
3. Study [specs/did-key-quantum-spec.md](../specs/did-key-quantum-spec.md)
4. Run examples: `python examples/create_quantum_safe_did.py`
5. Run tests: `pytest tests/ -v`
