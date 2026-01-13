"""
Quantum-Safe DID:Key Implementation

This module provides utilities for creating and managing quantum-safe DID:key identifiers
using post-quantum cryptographic algorithms (Dilithium, Falcon, SPHINCS+).

Requirements:
    pip install pqcrypto base58 cryptography
"""

import hashlib
from typing import Tuple, Optional
from enum import Enum
import base58


class PQCAlgorithm(Enum):
    """Supported post-quantum cryptographic algorithms."""
    DILITHIUM2 = "dilithium2"
    DILITHIUM3 = "dilithium3"
    DILITHIUM5 = "dilithium5"
    FALCON512 = "falcon512"
    FALCON1024 = "falcon1024"
    SPHINCS_128S = "sphincs-sha2-128s-simple"
    SPHINCS_128F = "sphincs-sha2-128f-simple"


class MulticodecPrefix:
    """Multicodec prefixes for PQC algorithms."""
    DILITHIUM2 = bytes([0xd1, 0x02])
    DILITHIUM3 = bytes([0xd1, 0x03])
    DILITHIUM5 = bytes([0xd1, 0x05])
    FALCON512 = bytes([0xfa, 0x51, 0x12])
    FALCON1024 = bytes([0xfa, 0x10, 0x24])
    SPHINCS_128S = bytes([0x51, 0x28, 0x53])
    SPHINCS_128F = bytes([0x51, 0x28, 0x46])
    ED25519_DILITHIUM2 = bytes([0xed, 0x02])
    ED25519_DILITHIUM3 = bytes([0xed, 0x03])

    @staticmethod
    def get_prefix(algorithm: PQCAlgorithm) -> bytes:
        """Get multicodec prefix for algorithm."""
        mapping = {
            PQCAlgorithm.DILITHIUM2: MulticodecPrefix.DILITHIUM2,
            PQCAlgorithm.DILITHIUM3: MulticodecPrefix.DILITHIUM3,
            PQCAlgorithm.DILITHIUM5: MulticodecPrefix.DILITHIUM5,
            PQCAlgorithm.FALCON512: MulticodecPrefix.FALCON512,
            PQCAlgorithm.FALCON1024: MulticodecPrefix.FALCON1024,
            PQCAlgorithm.SPHINCS_128S: MulticodecPrefix.SPHINCS_128S,
            PQCAlgorithm.SPHINCS_128F: MulticodecPrefix.SPHINCS_128F,
        }
        return mapping.get(algorithm, MulticodecPrefix.DILITHIUM2)


class QuantumSafeDIDKey:
    """Create and manage quantum-safe DID:key identifiers."""

    def __init__(self, algorithm: PQCAlgorithm = PQCAlgorithm.DILITHIUM2):
        """
        Initialize quantum-safe DID:key generator.

        Args:
            algorithm: Post-quantum algorithm to use
        """
        self.algorithm = algorithm
        self.public_key: Optional[bytes] = None
        self.secret_key: Optional[bytes] = None
        self.did: Optional[str] = None

    def generate_keypair(self) -> Tuple[bytes, bytes]:
        """
        Generate a quantum-safe key pair.

        Returns:
            Tuple of (public_key, secret_key)
        """
        try:
            if self.algorithm == PQCAlgorithm.DILITHIUM2:
                from pqcrypto.sign.ml_dsa_44 import generate_keypair
            elif self.algorithm == PQCAlgorithm.DILITHIUM3:
                from pqcrypto.sign.ml_dsa_65 import generate_keypair
            elif self.algorithm == PQCAlgorithm.DILITHIUM5:
                from pqcrypto.sign.ml_dsa_87 import generate_keypair
            elif self.algorithm == PQCAlgorithm.FALCON512:
                from pqcrypto.sign.falcon_512 import generate_keypair
            elif self.algorithm == PQCAlgorithm.FALCON1024:
                from pqcrypto.sign.falcon_1024 import generate_keypair
            elif self.algorithm == PQCAlgorithm.SPHINCS_128S:
                from pqcrypto.sign.sphincs_sha2_128s_simple import generate_keypair
            elif self.algorithm == PQCAlgorithm.SPHINCS_128F:
                from pqcrypto.sign.sphincs_sha2_128f_simple import generate_keypair
            else:
                raise ValueError(f"Unsupported algorithm: {self.algorithm}")

            self.public_key, self.secret_key = generate_keypair()
            return self.public_key, self.secret_key

        except ImportError as e:
            raise ImportError(
                f"PQC library not found. Install with: pip install pqcrypto\n{e}"
            )

    def create_did(self, public_key: Optional[bytes] = None) -> str:
        """
        Create a DID:key from a public key.

        Args:
            public_key: Public key bytes (uses self.public_key if None)

        Returns:
            DID string (e.g., did:key:zDL1...)
        """
        if public_key is None:
            if self.public_key is None:
                raise ValueError("No public key available. Generate keypair first.")
            public_key = self.public_key

        # Add multicodec prefix
        prefix = MulticodecPrefix.get_prefix(self.algorithm)
        multicodec_key = prefix + public_key

        # Encode with base58-btc
        encoded = base58.b58encode(multicodec_key).decode('utf-8')

        # Create DID
        self.did = f"did:key:z{encoded}"
        return self.did

    def sign(self, message: bytes) -> bytes:
        """
        Sign a message with the secret key.

        Args:
            message: Message bytes to sign

        Returns:
            Signature bytes
        """
        if self.secret_key is None:
            raise ValueError("No secret key available. Generate keypair first.")

        # Hash the message first (recommended practice)
        message_hash = hashlib.sha512(message).digest()

        try:
            if self.algorithm == PQCAlgorithm.DILITHIUM2:
                from pqcrypto.sign.ml_dsa_44 import sign
            elif self.algorithm == PQCAlgorithm.DILITHIUM3:
                from pqcrypto.sign.ml_dsa_65 import sign
            elif self.algorithm == PQCAlgorithm.DILITHIUM5:
                from pqcrypto.sign.ml_dsa_87 import sign
            elif self.algorithm == PQCAlgorithm.FALCON512:
                from pqcrypto.sign.falcon_512 import sign
            elif self.algorithm == PQCAlgorithm.FALCON1024:
                from pqcrypto.sign.falcon_1024 import sign
            elif self.algorithm == PQCAlgorithm.SPHINCS_128S:
                from pqcrypto.sign.sphincs_sha2_128s_simple import sign
            elif self.algorithm == PQCAlgorithm.SPHINCS_128F:
                from pqcrypto.sign.sphincs_sha2_128f_simple import sign
            else:
                raise ValueError(f"Unsupported algorithm: {self.algorithm}")

            # The sign function returns just the signature
            signature = sign(self.secret_key, message_hash)
            return signature

        except ImportError:
            raise ImportError("PQC library not found. Install with: pip install pqcrypto")

    @staticmethod
    def verify(did: str, message: bytes, signature: bytes) -> bool:
        """
        Verify a signature against a DID:key.

        Args:
            did: DID string (e.g., did:key:zDL1...)
            message: Original message bytes
            signature: Signature bytes

        Returns:
            True if signature is valid, False otherwise
        """
        try:
            # Parse DID
            if not did.startswith('did:key:z'):
                raise ValueError("Invalid DID format")

            encoded_key = did.replace('did:key:z', '')
            multicodec_key = base58.b58decode(encoded_key)

            # Extract multicodec prefix
            if len(multicodec_key) < 2:
                raise ValueError("Invalid multicodec key")

            prefix = multicodec_key[:2]
            public_key = multicodec_key[2:]

            # Determine algorithm from prefix
            algorithm = None
            if prefix == MulticodecPrefix.DILITHIUM2:
                algorithm = PQCAlgorithm.DILITHIUM2
                from pqcrypto.sign.ml_dsa_44 import verify as verify_func
            elif prefix == MulticodecPrefix.DILITHIUM3:
                algorithm = PQCAlgorithm.DILITHIUM3
                from pqcrypto.sign.ml_dsa_65 import verify as verify_func
            elif prefix == MulticodecPrefix.DILITHIUM5:
                algorithm = PQCAlgorithm.DILITHIUM5
                from pqcrypto.sign.ml_dsa_87 import verify as verify_func
            elif prefix == MulticodecPrefix.FALCON512[:2]:
                algorithm = PQCAlgorithm.FALCON512
                from pqcrypto.sign.falcon_512 import verify as verify_func
                public_key = multicodec_key[3:]  # Falcon has 3-byte prefix
            else:
                raise ValueError(f"Unsupported multicodec prefix: {prefix.hex()}")

            # Hash the message
            message_hash = hashlib.sha512(message).digest()

            # Verify signature
            # pqcrypto verify expects: verify(public_key, message, signature)
            result = verify_func(public_key, message_hash, signature)
            return result

        except Exception as e:
            print(f"Verification failed: {e}")
            return False

    def to_did_document(self) -> dict:
        """
        Generate a DID Document from the current DID.

        Returns:
            DID Document as dictionary
        """
        if self.did is None:
            raise ValueError("No DID available. Create DID first.")

        verification_method_id = f"{self.did}#{self.did.split(':')[-1]}"

        # Determine verification key type
        key_type_map = {
            PQCAlgorithm.DILITHIUM2: "Dilithium2VerificationKey2020",
            PQCAlgorithm.DILITHIUM3: "Dilithium3VerificationKey2020",
            PQCAlgorithm.DILITHIUM5: "Dilithium5VerificationKey2020",
            PQCAlgorithm.FALCON512: "Falcon512VerificationKey2020",
            PQCAlgorithm.FALCON1024: "Falcon1024VerificationKey2020",
            PQCAlgorithm.SPHINCS_128S: "SPHINCS128sVerificationKey2020",
            PQCAlgorithm.SPHINCS_128F: "SPHINCS128fVerificationKey2020",
        }

        key_type = key_type_map.get(self.algorithm, "QuantumSafeVerificationKey2020")

        did_document = {
            "@context": [
                "https://www.w3.org/ns/did/v1",
                "https://w3id.org/security/suites/pqc-2020/v1"
            ],
            "id": self.did,
            "verificationMethod": [{
                "id": verification_method_id,
                "type": key_type,
                "controller": self.did,
                "publicKeyMultibase": self.did.replace('did:key:', '')
            }],
            "authentication": [verification_method_id],
            "assertionMethod": [verification_method_id],
            "capabilityDelegation": [verification_method_id],
            "capabilityInvocation": [verification_method_id]
        }

        return did_document

    def get_key_sizes(self) -> dict:
        """
        Get key and signature sizes for the current algorithm.

        Returns:
            Dictionary with size information
        """
        sizes = {
            PQCAlgorithm.DILITHIUM2: {
                "public_key": 1312,
                "secret_key": 2528,
                "signature": 2420
            },
            PQCAlgorithm.DILITHIUM3: {
                "public_key": 1952,
                "secret_key": 4000,
                "signature": 3293
            },
            PQCAlgorithm.DILITHIUM5: {
                "public_key": 2592,
                "secret_key": 4864,
                "signature": 4595
            },
            PQCAlgorithm.FALCON512: {
                "public_key": 897,
                "secret_key": 1281,
                "signature": 666  # average
            },
            PQCAlgorithm.FALCON1024: {
                "public_key": 1793,
                "secret_key": 2305,
                "signature": 1280  # average
            },
            PQCAlgorithm.SPHINCS_128S: {
                "public_key": 32,
                "secret_key": 64,
                "signature": 7856
            },
            PQCAlgorithm.SPHINCS_128F: {
                "public_key": 32,
                "secret_key": 64,
                "signature": 17088
            },
        }

        return sizes.get(self.algorithm, {})


class HybridDIDKey:
    """Create hybrid classical+PQC DID:key identifiers."""

    def __init__(self, pqc_algorithm: PQCAlgorithm = PQCAlgorithm.DILITHIUM2):
        """
        Initialize hybrid DID:key generator.

        Args:
            pqc_algorithm: Post-quantum algorithm to combine with Ed25519
        """
        self.pqc_algorithm = pqc_algorithm
        self.ed25519_public_key: Optional[bytes] = None
        self.ed25519_secret_key: Optional[bytes] = None
        self.pqc_public_key: Optional[bytes] = None
        self.pqc_secret_key: Optional[bytes] = None
        self.did: Optional[str] = None

    def generate_keypair(self) -> Tuple[Tuple[bytes, bytes], Tuple[bytes, bytes]]:
        """
        Generate hybrid key pairs (classical + PQC).

        Returns:
            Tuple of ((ed25519_public, ed25519_secret), (pqc_public, pqc_secret))
        """
        try:
            from cryptography.hazmat.primitives.asymmetric import ed25519

            # Generate Ed25519 key pair
            ed_private = ed25519.Ed25519PrivateKey.generate()
            ed_public = ed_private.public_key()

            self.ed25519_secret_key = ed_private.private_bytes_raw()
            self.ed25519_public_key = ed_public.public_bytes_raw()

            # Generate PQC key pair
            pqc_did = QuantumSafeDIDKey(self.pqc_algorithm)
            self.pqc_public_key, self.pqc_secret_key = pqc_did.generate_keypair()

            return (
                (self.ed25519_public_key, self.ed25519_secret_key),
                (self.pqc_public_key, self.pqc_secret_key)
            )

        except ImportError:
            raise ImportError("Install required libraries: pip install cryptography pqcrypto")

    def create_did(self) -> str:
        """
        Create a hybrid DID:key.

        Returns:
            DID string with hybrid keys
        """
        if self.ed25519_public_key is None or self.pqc_public_key is None:
            raise ValueError("No keys available. Generate keypair first.")

        # Use Ed25519+Dilithium multicodec prefix
        if self.pqc_algorithm == PQCAlgorithm.DILITHIUM2:
            prefix = MulticodecPrefix.ED25519_DILITHIUM2
        elif self.pqc_algorithm == PQCAlgorithm.DILITHIUM3:
            prefix = MulticodecPrefix.ED25519_DILITHIUM3
        else:
            raise ValueError("Hybrid mode only supports Dilithium2 and Dilithium3")

        # Concatenate keys: prefix || ed25519_public || pqc_public
        hybrid_key = prefix + self.ed25519_public_key + self.pqc_public_key

        # Encode with base58-btc
        encoded = base58.b58encode(hybrid_key).decode('utf-8')

        self.did = f"did:key:z{encoded}"
        return self.did

    def sign(self, message: bytes) -> Tuple[bytes, bytes]:
        """
        Sign with both keys.

        Args:
            message: Message to sign

        Returns:
            Tuple of (ed25519_signature, pqc_signature)
        """
        if self.ed25519_secret_key is None or self.pqc_secret_key is None:
            raise ValueError("No secret keys available. Generate keypair first.")

        from cryptography.hazmat.primitives.asymmetric import ed25519

        # Sign with Ed25519
        ed_private = ed25519.Ed25519PrivateKey.from_private_bytes(self.ed25519_secret_key)
        ed25519_sig = ed_private.sign(message)

        # Sign with PQC
        pqc_did = QuantumSafeDIDKey(self.pqc_algorithm)
        pqc_did.secret_key = self.pqc_secret_key
        pqc_sig = pqc_did.sign(message)

        return (ed25519_sig, pqc_sig)


def compare_algorithms():
    """Compare different PQC algorithms for DID:key."""
    print("=" * 80)
    print("Post-Quantum Cryptography Algorithm Comparison for DID:key")
    print("=" * 80)
    print()

    algorithms = [
        PQCAlgorithm.DILITHIUM2,
        PQCAlgorithm.DILITHIUM3,
        PQCAlgorithm.DILITHIUM5,
        PQCAlgorithm.FALCON512,
        PQCAlgorithm.FALCON1024,
        PQCAlgorithm.SPHINCS_128S,
    ]

    print(f"{'Algorithm':<20} {'Public Key':<15} {'Signature':<15} {'Security Level'}")
    print("-" * 80)

    for algo in algorithms:
        did_key = QuantumSafeDIDKey(algo)
        sizes = did_key.get_key_sizes()

        security_map = {
            PQCAlgorithm.DILITHIUM2: "NIST Level 2",
            PQCAlgorithm.DILITHIUM3: "NIST Level 3",
            PQCAlgorithm.DILITHIUM5: "NIST Level 5",
            PQCAlgorithm.FALCON512: "NIST Level 1",
            PQCAlgorithm.FALCON1024: "NIST Level 5",
            PQCAlgorithm.SPHINCS_128S: "NIST Level 1",
        }

        print(f"{algo.value:<20} {sizes['public_key']:>6} bytes    "
              f"{sizes['signature']:>6} bytes    {security_map[algo]}")

    print()
    print("For comparison, Ed25519 (classical):")
    print(f"{'Ed25519':<20} {'32 bytes':<15} {'64 bytes':<15} {'~128-bit (classical)'}")
    print()


if __name__ == "__main__":
    compare_algorithms()
