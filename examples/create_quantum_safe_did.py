"""
Example: Creating and Using Quantum-Safe DID:key

This example demonstrates how to:
1. Generate a quantum-safe key pair
2. Create a DID:key identifier
3. Sign a message
4. Verify the signature
5. Generate a DID Document
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.did_key_pqc import QuantumSafeDIDKey, PQCAlgorithm, HybridDIDKey
import json


def example_dilithium2():
    """Example using Dilithium2 (most common choice)."""
    print("\n" + "=" * 80)
    print("Example 1: Quantum-Safe DID:key with Dilithium2")
    print("=" * 80 + "\n")

    # Create a quantum-safe DID:key generator
    did_key = QuantumSafeDIDKey(algorithm=PQCAlgorithm.DILITHIUM2)

    # Generate key pair
    print("Step 1: Generating Dilithium2 key pair...")
    public_key, secret_key = did_key.generate_keypair()
    print(f"  ✓ Public key size: {len(public_key)} bytes")
    print(f"  ✓ Secret key size: {len(secret_key)} bytes")

    # Create DID
    print("\nStep 2: Creating DID:key identifier...")
    did = did_key.create_did()
    print(f"  ✓ DID: {did}")
    print(f"  ✓ DID length: {len(did)} characters")

    # Sign a message
    print("\nStep 3: Signing a message...")
    message = b"Hello, quantum-safe world!"
    signature = did_key.sign(message)
    print(f"  ✓ Message: {message.decode()}")
    print(f"  ✓ Signature size: {len(signature)} bytes")
    print(f"  ✓ Signature (first 40 bytes): {signature[:40].hex()}...")

    # Verify signature
    print("\nStep 4: Verifying signature...")
    is_valid = QuantumSafeDIDKey.verify(did, message, signature)
    print(f"  ✓ Signature valid: {is_valid}")

    # Test with wrong message
    print("\nStep 5: Testing with tampered message...")
    wrong_message = b"Hello, quantum-UNSAFE world!"
    is_invalid = QuantumSafeDIDKey.verify(did, wrong_message, signature)
    print(f"  ✓ Signature invalid (as expected): {not is_invalid}")

    # Generate DID Document
    print("\nStep 6: Generating DID Document...")
    did_document = did_key.to_did_document()
    print(f"  ✓ DID Document:")
    print(json.dumps(did_document, indent=2))

    return did, signature


def example_falcon512():
    """Example using Falcon512 (smaller signatures)."""
    print("\n" + "=" * 80)
    print("Example 2: Quantum-Safe DID:key with Falcon-512")
    print("=" * 80 + "\n")

    did_key = QuantumSafeDIDKey(algorithm=PQCAlgorithm.FALCON512)

    print("Step 1: Generating Falcon-512 key pair...")
    public_key, secret_key = did_key.generate_keypair()
    print(f"  ✓ Public key size: {len(public_key)} bytes")
    print(f"  ✓ Secret key size: {len(secret_key)} bytes")

    print("\nStep 2: Creating DID:key identifier...")
    did = did_key.create_did()
    print(f"  ✓ DID: {did[:80]}...")
    print(f"  ✓ DID length: {len(did)} characters")

    print("\nStep 3: Signing a message...")
    message = b"Falcon provides compact signatures!"
    signature = did_key.sign(message)
    print(f"  ✓ Message: {message.decode()}")
    print(f"  ✓ Signature size: {len(signature)} bytes")
    print(f"    (Compare to Dilithium2: 2420 bytes)")

    print("\nStep 4: Verifying signature...")
    is_valid = QuantumSafeDIDKey.verify(did, message, signature)
    print(f"  ✓ Signature valid: {is_valid}")

    return did


def example_hybrid():
    """Example using hybrid Ed25519+Dilithium2."""
    print("\n" + "=" * 80)
    print("Example 3: Hybrid Classical+PQC DID:key (Ed25519+Dilithium2)")
    print("=" * 80 + "\n")

    print("Hybrid mode provides security if EITHER algorithm remains secure.")
    print("Recommended for transition period (2024-2028).\n")

    hybrid_did = HybridDIDKey(pqc_algorithm=PQCAlgorithm.DILITHIUM2)

    print("Step 1: Generating hybrid key pairs...")
    (ed_pub, ed_sec), (pqc_pub, pqc_sec) = hybrid_did.generate_keypair()
    print(f"  ✓ Ed25519 public key: {len(ed_pub)} bytes")
    print(f"  ✓ Dilithium2 public key: {len(pqc_pub)} bytes")
    print(f"  ✓ Total key material: {len(ed_pub) + len(pqc_pub)} bytes")

    print("\nStep 2: Creating hybrid DID:key...")
    did = hybrid_did.create_did()
    print(f"  ✓ DID: {did[:80]}...")
    print(f"  ✓ DID length: {len(did)} characters")

    print("\nStep 3: Signing with both algorithms...")
    message = b"Double-signed for maximum security!"
    ed25519_sig, pqc_sig = hybrid_did.sign(message)
    print(f"  ✓ Ed25519 signature: {len(ed25519_sig)} bytes")
    print(f"  ✓ Dilithium2 signature: {len(pqc_sig)} bytes")
    print(f"  ✓ Total signature size: {len(ed25519_sig) + len(pqc_sig)} bytes")

    print("\n  Security guarantee: If quantum computers break Ed25519,")
    print("  the Dilithium2 signature still provides security.")

    return did


def compare_did_sizes():
    """Compare DID sizes across different algorithms."""
    print("\n" + "=" * 80)
    print("Example 4: DID Size Comparison")
    print("=" * 80 + "\n")

    algorithms = [
        ("Dilithium2", PQCAlgorithm.DILITHIUM2),
        ("Dilithium3", PQCAlgorithm.DILITHIUM3),
        ("Falcon-512", PQCAlgorithm.FALCON512),
    ]

    print(f"{'Algorithm':<20} {'DID Length':<15} {'Public Key Size':<20}")
    print("-" * 80)

    # Classical Ed25519 for comparison
    print(f"{'Ed25519 (classical)':<20} {'~58 chars':<15} {'32 bytes':<20}")
    print()

    for name, algo in algorithms:
        did_key = QuantumSafeDIDKey(algorithm=algo)
        public_key, _ = did_key.generate_keypair()
        did = did_key.create_did()

        print(f"{name:<20} {len(did):<15} {len(public_key)} bytes")

    print("\n" + "-" * 80)
    print("Note: Larger DIDs may cause issues with:")
    print("  - QR codes (data capacity limits)")
    print("  - URLs (length limitations)")
    print("  - Storage systems (field size constraints)")
    print("  - User interfaces (display challenges)")


def performance_demo():
    """Demonstrate performance characteristics."""
    print("\n" + "=" * 80)
    print("Example 5: Performance Characteristics")
    print("=" * 80 + "\n")

    import time

    print("Testing Dilithium2 performance...\n")

    # Key generation
    start = time.time()
    did_key = QuantumSafeDIDKey(algorithm=PQCAlgorithm.DILITHIUM2)
    did_key.generate_keypair()
    keygen_time = (time.time() - start) * 1000
    print(f"  Key generation: {keygen_time:.2f} ms")

    # Signing
    message = b"Performance test message"
    start = time.time()
    signature = did_key.sign(message)
    sign_time = (time.time() - start) * 1000
    print(f"  Signing: {sign_time:.2f} ms")

    # Verification
    did = did_key.create_did()
    start = time.time()
    QuantumSafeDIDKey.verify(did, message, signature)
    verify_time = (time.time() - start) * 1000
    print(f"  Verification: {verify_time:.2f} ms")

    print(f"\n  Total round-trip: {keygen_time + sign_time + verify_time:.2f} ms")

    print("\n  Note: PQC is slower than classical crypto, but still practical")
    print("  for most applications. Consider caching keys when possible.")


def main():
    """Run all examples."""
    try:
        print("\n" + "=" * 80)
        print("Quantum-Safe DID:key Examples")
        print("=" * 80)
        print("\nThese examples demonstrate post-quantum cryptography for")
        print("decentralized identifiers, protecting against quantum computer attacks.")

        # Run examples
        example_dilithium2()
        example_falcon512()
        example_hybrid()
        compare_did_sizes()
        performance_demo()

        print("\n" + "=" * 80)
        print("Examples completed successfully!")
        print("=" * 80 + "\n")

        print("Next steps:")
        print("  1. Review the specs/ directory for detailed specifications")
        print("  2. See docs/ for threat analysis and migration guides")
        print("  3. Run tests: python -m pytest tests/")
        print("  4. Integrate into your application")
        print()

    except ImportError as e:
        print("\n" + "!" * 80)
        print("ERROR: Required libraries not installed")
        print("!" * 80)
        print(f"\n{e}\n")
        print("Install required libraries:")
        print("  pip install pqcrypto cryptography base58")
        print()
    except Exception as e:
        print(f"\nError: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
