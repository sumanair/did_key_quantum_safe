# Getting Started Guide

This project uses `did:key` as a simple, self-contained example so you can generate, sign, and verify locally without a network or registry. The same patterns apply to other DID methods (e.g., did:web, did:ion, did:peer) by publishing PQC verification methods and proofs in their DID Documents.

## Installation

### Prerequisites

- Python 3.8 or higher
- pip (Python package manager)
- 2GB RAM, 100MB disk space

### Step 1: Clone the Repository

```bash
git clone https://github.com/sumanair/did_key_quantum_safe.git
cd did_key_quantum_safe
```

### Step 2: Create Virtual Environment

```bash
# Create virtual environment
python3 -m venv venv

# Activate it
source venv/bin/activate  # On macOS/Linux
# or
venv\Scripts\activate     # On Windows
```

### Step 3: Install Dependencies

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

This installs:
- `pqcrypto` - Post-quantum cryptography
- `base58` - Base58 encoding for DIDs
- `cryptography` - Classical crypto (hybrid mode)
- `pytest` - Testing framework

### Step 4: Verify Installation

```bash
python -c "import pqcrypto; print(' Installation successful!')"
```

## Quick Start: Your First Quantum-Safe DID

### Example 1: Generate a Dilithium2 DID (Recommended)

```python
from src.did_key_pqc import QuantumSafeDIDKey, PQCAlgorithm

# Create DID generator
did_key = QuantumSafeDIDKey(algorithm=PQCAlgorithm.DILITHIUM2)

# Generate key pair
public_key, secret_key = did_key.generate_keypair()

# Create DID
did = did_key.create_did()
print(f"Your DID: {did}")

# Sign a message
message = b"Hello, quantum-safe world!"
signature = did_key.sign(message)

# Verify it
is_valid = QuantumSafeDIDKey.verify(did, message, signature)
print(f"Signature valid: {is_valid}")  # True
```

Or run it directly:
```bash
python examples/dilithium2_example.py
```

### Example 2: Try Different Algorithms

```bash
# Falcon (smaller signatures)
python examples/falcon512_example.py

# SPHINCS+ (hash-based)
python examples/sphincs_example.py

# Hybrid (Ed25519 + Dilithium2)
python examples/hybrid_example.py
```

### Example 3: Comprehensive Demo

```bash
python examples/create_quantum_safe_did.py
```

Shows all algorithms, performance, and DID Document generation.

## Running Tests

```bash
# All tests
pytest tests/ -v

# Specific file
pytest tests/test_did_key_pqc.py -v

# With coverage report
pytest tests/ --cov=src
```

## Next Steps

- **Learn about quantum threats**: [../docs/quantum-threat-analysis.md](quantum-threat-analysis.md)
- **Compare algorithms**: [../docs/algorithm-comparison.md](algorithm-comparison.md)
- **Plan migration**: [../docs/migration-guide.md](migration-guide.md)
- **Technical details**: [../specs/did-key-quantum-spec.md](../specs/did-key-quantum-spec.md)

## Troubleshooting

### ImportError: No module named 'pqcrypto'

Install dependencies again:
```bash
pip install --force-reinstall pqcrypto
```

### Python version too old

Check your Python version:
```bash
python --version  # Should be 3.8+
```

### Virtual environment not working

Create a fresh environment:
```bash
rm -rf venv
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```
