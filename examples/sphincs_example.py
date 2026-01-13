"""
Example: Generate SPHINCS+ DID (Conservative Hash-Based)

SPHINCS+ provides hash-based security, which is the most conservative and
well-understood approach. Ideal for root keys and long-term archival.
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.did_key_pqc import QuantumSafeDIDKey, PQCAlgorithm

# Create SPHINCS+ DID generator
print("Generating SPHINCS+-128s key pair...")
did_key = QuantumSafeDIDKey(algorithm=PQCAlgorithm.SPHINCS_128S)
public_key, secret_key = did_key.generate_keypair()
print(f"✓ Public key size: {len(public_key)} bytes")
print(f"✓ Secret key size: {len(secret_key)} bytes")

# Create DID
print("\nCreating DID:key identifier...")
did = did_key.create_did()
print(f"✓ DID: {did}")
print(f"✓ DID length: {len(did)} characters")
print(f"  (Note: SPHINCS+ has tiny public keys like Ed25519!)")

# Sign a message
print("\nSigning a message...")
message = b"Hash-based signature for long-term archival"
signature = did_key.sign(message)
print(f"✓ Message: {message.decode()}")
print(f"✓ SPHINCS+ signature size: {len(signature)} bytes")
print(f"  (Very large, but conservative security)")

# Verify signature
print("\nVerifying signature...")
is_valid = QuantumSafeDIDKey.verify(did, message, signature)
print(f"✓ Signature valid: {is_valid}")

print("\n SPHINCS+ example completed successfully!")
print("\nUse SPHINCS+ for:")
print("  - Root CA certificates")
print("  - Firmware signing")
print("  - Long-term archival (decades)")
print("  - Conservative security requirements")
print("\nAvoid SPHINCS+ for:")
print("  - Real-time systems (slow signing)")
print("  - Bandwidth-limited networks")
print("  - Frequent signing operations")
