"""
Example: Generate Hybrid DID (Ed25519 + Dilithium2)

Hybrid mode combines classical and post-quantum algorithms for defense-in-depth.
Recommended for the transition period (2024-2028) to maintain security if either
algorithm is compromised.
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.did_key_pqc import HybridDIDKey, PQCAlgorithm

print("Hybrid Mode: Ed25519 + Dilithium2")
print("=" * 60)
print("Security if EITHER algorithm remains secure\n")

# Create hybrid DID generator
print("Generating hybrid key pairs...")
hybrid = HybridDIDKey(pqc_algorithm=PQCAlgorithm.DILITHIUM2)
(ed_pub, ed_sec), (pqc_pub, pqc_sec) = hybrid.generate_keypair()
print(f"✓ Ed25519 public key: {len(ed_pub)} bytes")
print(f"✓ Dilithium2 public key: {len(pqc_pub)} bytes")
print(f"✓ Total key material: {len(ed_pub) + len(pqc_pub)} bytes")

# Create hybrid DID
print("\nCreating hybrid DID:key...")
did = hybrid.create_did()
print(f"✓ DID: {did[:80]}...")
print(f"✓ DID length: {len(did)} characters")

# Sign with both algorithms
print("\nSigning with both algorithms...")
message = b"Double-signed for maximum security during transition!"
ed_sig, pqc_sig = hybrid.sign(message)
print(f"✓ Ed25519 signature: {len(ed_sig)} bytes")
print(f"✓ Dilithium2 signature: {len(pqc_sig)} bytes")
print(f"✓ Total signature size: {len(ed_sig) + len(pqc_sig)} bytes")

print("\n" + "=" * 60)
print("Security Guarantee:")
print("=" * 60)
print("✓ If Ed25519 is broken: Dilithium2 still provides security")
print("✓ If Dilithium2 is broken: Ed25519 still provides security")
print("✓ Both must be broken to compromise the signature\n")

print(" Hybrid example completed successfully!")
print("\nRecommended for:")
print("  - Transition period (2024-2028)")
print("  - Defense-in-depth security")
print("  - Gradual ecosystem migration")
print("  - High-security environments")
