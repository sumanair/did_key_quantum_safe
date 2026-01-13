"""
Example: Generate Falcon-512 DID (Compact Signatures)

Falcon provides smaller signatures than Dilithium, making it ideal for
bandwidth-constrained environments or applications where signature size
is a critical bottleneck.
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.did_key_pqc import QuantumSafeDIDKey, PQCAlgorithm

# Create Falcon-512 DID generator
print("Generating Falcon-512 key pair...")
did_key = QuantumSafeDIDKey(algorithm=PQCAlgorithm.FALCON512)
public_key, secret_key = did_key.generate_keypair()
print(f"✓ Public key size: {len(public_key)} bytes")
print(f"✓ Secret key size: {len(secret_key)} bytes")

# Create DID
print("\nCreating DID:key identifier...")
did = did_key.create_did()
print(f"✓ DID: {did[:80]}...")
print(f"✓ DID length: {len(did)} characters")

# Sign a message
print("\nSigning a message...")
message = b"Compact signature test"
signature = did_key.sign(message)
print(f"✓ Message: {message.decode()}")
print(f"✓ Falcon signature size: {len(signature)} bytes")
print(f"  (Compare to Dilithium2: ~2420 bytes)")

# Verify signature
print("\nVerifying signature...")
is_valid = QuantumSafeDIDKey.verify(did, message, signature)
print(f"✓ Signature valid: {is_valid}")

print("\n Falcon-512 example completed successfully!")
print("\nUse Falcon-512 when:")
print("  - Signature size is critical")
print("  - Bandwidth is limited (IoT, satellite)")
print("  - Keys are generated infrequently")
