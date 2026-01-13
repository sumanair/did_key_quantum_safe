"""
Example: Generate Dilithium2 DID (Recommended)

This is the recommended algorithm for most use cases - good balance of
security, performance, and size.
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.did_key_pqc import QuantumSafeDIDKey, PQCAlgorithm

# Create Dilithium2 DID generator
did_key = QuantumSafeDIDKey(algorithm=PQCAlgorithm.DILITHIUM2)

# Generate key pair
print("Generating Dilithium2 key pair...")
public_key, secret_key = did_key.generate_keypair()
print(f"✓ Public key size: {len(public_key)} bytes")
print(f"✓ Secret key size: {len(secret_key)} bytes")

# Create DID
print("\nCreating DID:key identifier...")
did = did_key.create_did()
print(f"✓ DID: {did}")
print(f"✓ DID length: {len(did)} characters")

# Sign a message
print("\nSigning a message...")
message = b"Hello, quantum-safe world!"
signature = did_key.sign(message)
print(f"✓ Message: {message.decode()}")
print(f"✓ Signature size: {len(signature)} bytes")

# Verify signature
print("\nVerifying signature...")
is_valid = QuantumSafeDIDKey.verify(did, message, signature)
print(f"✓ Signature valid: {is_valid}")

# Test tampering detection
print("\nTesting tampering detection...")
tampered_message = b"Hello, quantum-UNSAFE world!"
is_invalid = QuantumSafeDIDKey.verify(did, tampered_message, signature)
print(f"✓ Tampered message rejected: {not is_invalid}")

print("\n Dilithium2 example completed successfully!")
